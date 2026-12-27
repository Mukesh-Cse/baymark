import json
import logging
import secrets
import threading
import time
from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy import delete, func, select, text
from sqlalchemy.orm import Session, defer
from starlette.concurrency import run_in_threadpool

from . import access, allocation, contracts, model
from .access import PREVIEW, admin, role
from .db import Active, Base, Batch, Event, Token, audit, engine, now, session

log = logging.getLogger("uvicorn.error")
MAX_BYTES = 2 * 1024 * 1024
compute = threading.BoundedSemaphore(2)
counters = {"requests": 0, "errors": 0, "inferences": 0}


def summary(b):
    return dict(
        id=b.id, created=b.created, source=b.source, digest=b.digest, model=b.model, size=b.size
    )


def ingest(db, raw, source, actor):
    if not compute.acquire(blocking=False):
        raise HTTPException(503, "Busy. Try again shortly.")
    try:
        try:
            x, y = model.parse_csv(raw)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        version = db.get(Active, 1).version
        snap = model.snapshot(version, x, y)
        batch = Batch(
            source=source, digest=model.sha(raw), model=version, size=len(x), snapshot=snap
        )
        db.add(batch)
        db.flush()
        audit(db, actor, "Batch scored", f"{batch.id[:8]} · {len(x)} cases · {version}")
        db.commit()
        counters["inferences"] += len(x)
        return summary(batch)
    finally:
        compute.release()


@asynccontextmanager
async def lifespan(app):
    access.configure()
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        if not db.get(Active, 1):
            db.add(Active(id=1, version=model.DEFAULT))
            model.load(model.DEFAULT)
            ingest(db, (model.ROOT / "demo.csv").read_bytes(), "Public replay", "system")
        model.load(db.get(Active, 1).version)
    yield
    engine.dispose()


app = FastAPI(
    title="Baymark APS",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url="/api/openapi.json",
)


@app.middleware("http")
async def guard(req: Request, call_next):
    start = time.perf_counter()
    path = req.url.path
    rid = secrets.token_hex(8)
    kind = (
        "login"
        if path in ["/api/login", "/api/preview"]
        else "write"
        if req.method != "GET"
        else "read"
    )
    counters["requests"] += 1
    try:
        if not access.limiter.allow(
            ((req.client.host if req.client else "local"), kind),
            {"read": 240, "write": 30, "login": 10}[kind],
        ):
            res = JSONResponse(
                {"detail": "Rate limit reached. Retry in a minute."},
                429,
                headers={"Retry-After": "60"},
            )
        elif req.method not in ["GET", "HEAD"] and req.headers.get("x-baymark") != "1":
            res = JSONResponse({"detail": "Missing required request header."}, 403)
        elif int(req.headers.get("content-length", "0")) > (
            MAX_BYTES if path == "/api/batches" else 8192
        ):
            res = JSONResponse({"detail": "Request too large."}, 413)
        else:
            res = await call_next(req)
    except Exception as exc:
        log.error(json.dumps({"id": rid, "exception": type(exc).__name__}))
        res = JSONResponse({"detail": "Internal error. Reference " + rid}, 500)
    if res.status_code >= 400:
        counters["errors"] += 1
    for key, value in {
        "X-Request-ID": rid,
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Referrer-Policy": "no-referrer",
    }.items():
        res.headers[key] = value
    log.info(
        json.dumps(
            {
                "id": rid,
                "method": req.method,
                "route": getattr(req.scope.get("route"), "path", "other"),
                "status": res.status_code,
                "ms": round(1000 * (time.perf_counter() - start), 1),
            }
        )
    )
    return res


@app.exception_handler(RequestValidationError)
async def bad_request(_, exc):
    return JSONResponse({"detail": "Request failed schema validation."}, 422)


DB = Annotated[Session, Depends(session)]
Who = Annotated[str, Depends(role)]
Admin = Annotated[str, Depends(admin)]


@app.get("/api/health/live")
def live():
    return {"status": "ok"}


@app.get("/api/health/ready")
def ready(db: DB):
    try:
        db.execute(text("SELECT 1"))
        version = db.get(Active, 1).version
        model.load(version)
        return {"status": "ready"}
    except Exception:
        raise HTTPException(503, "Unavailable") from None


app.post("/api/login", response_model=contracts.Identity)(access.login)


@app.get("/api/session", response_model=contracts.Identity)
def me(request: Request, db: DB):
    try:
        who = role(request, db)
    except HTTPException:
        who = None
    return dict(role=who, preview=PREVIEW)


@app.post("/api/preview", response_model=contracts.Identity)
def preview(response: Response, db: DB):
    if not PREVIEW:
        raise HTTPException(404, "Disabled")
    return access.issue(db, response, "operator")


@app.post("/api/logout")
def logout(request: Request, response: Response, db: DB, who: Who):
    db.execute(delete(Token).where(Token.digest == access.digest(request)))
    audit(db, who, "Signed out")
    db.commit()
    response.delete_cookie("baymark_session")
    return dict(ok=True)


@app.get("/api/batches", response_model=list[contracts.Summary])
def batches(db: DB, who: Who):
    return [
        summary(b)
        for b in db.scalars(
            select(Batch)
            .options(defer(Batch.snapshot))
            .order_by(Batch.created.desc(), Batch.id.desc())
            .limit(100)
        )
    ]


@app.get("/api/sample")
def sample(who: Who):
    return FileResponse(model.ROOT / "demo.csv", media_type="text/csv", filename="aps-sample.csv")


@app.post("/api/example", response_model=contracts.Summary, status_code=201)
def example(db: DB, who: Who):
    return ingest(db, (model.ROOT / "demo.csv").read_bytes(), "Public replay", who)


@app.post(
    "/api/batches",
    response_model=contracts.Summary,
    status_code=201,
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {"text/csv": {"schema": {"type": "string", "format": "binary"}}},
        }
    },
)
async def upload(request: Request, db: DB, who: Who):
    if request.headers.get("content-type", "").split(";")[0] != "text/csv":
        raise HTTPException(415, "Expected text/csv.")
    data = bytearray()
    async for b in request.stream():
        if len(data) + len(b) > MAX_BYTES:
            raise HTTPException(413, "Limit is 2 MiB.")
        data.extend(b)
    return await run_in_threadpool(ingest, db, bytes(data), "CSV import", who)


@app.get("/api/batches/{batch_id}/plan", response_model=contracts.Plan)
def plan(
    batch_id: str,
    db: DB,
    who: Who,
    slots: int = Query(8, ge=1, le=500),
    policy: Literal["risk", "robust"] = "risk",
):
    b = db.get(Batch, batch_id)
    if not b:
        raise HTTPException(404, "Batch not found.")
    if not compute.acquire(blocking=False):
        raise HTTPException(503, "Solver busy. Retry shortly.")
    try:
        if slots > b.size:
            raise HTTPException(422, "Slots exceed batch size.")
        return dict(
            batch=summary(b),
            scenarios=model.SCENARIOS,
            **allocation.plan(b.snapshot, slots, policy),
        )
    finally:
        compute.release()


@app.get("/api/models", response_model=contracts.Registry)
def models(db: DB, who: Who):
    result = []
    for path in sorted(model.ROOT.glob("aps-*"), reverse=True):
        m = model.manifest(path.name)
        result.append(
            {k: v for k, v in m.items() if k not in ["fields", "cal", "missing", "canary"]}
        )
    return dict(active=db.get(Active, 1).version, versions=result)


@app.post("/api/models/{version}/activate")
def activate(version: str, db: DB, who: Admin):
    try:
        model.load.cache_clear()
        model.load(version)
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        raise HTTPException(422, "Invalid or missing model.") from exc
    db.get(Active, 1).version = version
    audit(db, who, "Model activated", version)
    db.commit()
    return dict(active=version)


@app.get("/api/audit", response_model=list[contracts.Entry])
def events(db: DB, who: Who):
    return list(db.scalars(select(Event).order_by(Event.id.desc()).limit(100)))


@app.post("/api/retention")
def purge(db: DB, who: Admin, days: int = Query(30, ge=1, le=3650)):
    count = db.execute(delete(Batch).where(Batch.created < now() - days * 86400)).rowcount
    db.execute(delete(Event).where(Event.created < now() - max(days, 90) * 86400))
    db.execute(delete(Token).where(Token.expires <= now()))
    audit(db, who, "Retention applied", f"{count} batches removed · {days} days")
    db.commit()
    return dict(removed=count)


@app.get("/api/metrics")
def metrics(db: DB, who: Admin):
    return {
        **counters,
        "batches": db.scalar(select(func.count()).select_from(Batch)),
        "active": db.get(Active, 1).version,
    }
