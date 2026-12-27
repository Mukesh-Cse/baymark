import os
import secrets
import threading
import time
from collections import defaultdict, deque

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import delete
from sqlalchemy.orm import Session

from .db import Token, audit, now, session
from .model import sha

PREVIEW = os.getenv("BAYMARK_PREVIEW") == "1"
SECURE = os.getenv("SECURE_COOKIE", "1") == "1"
hasher = PasswordHasher()
passwords = {}


def configure():
    if PREVIEW:
        if (
            os.getenv("DATABASE_URL")
            or os.getenv("ADMIN_PASSWORD")
            or os.getenv("OPERATOR_PASSWORD")
        ):
            raise RuntimeError(
                "Preview requires a dedicated local database and no deployment credentials"
            )
        return
    for role in ["admin", "operator"]:
        p = os.getenv(role.upper() + "_PASSWORD", "")
        if len(p) < 16 or os.getenv("ADMIN_PASSWORD") == os.getenv("OPERATOR_PASSWORD"):
            raise RuntimeError("Configure distinct admin and operator passwords of 16+ characters")
        passwords[role] = hasher.hash(p)


class Credentials(BaseModel):
    role: str = Field(max_length=16)
    password: str = Field(max_length=256)


class Limiter:
    def __init__(self):
        self.buckets = defaultdict(deque)
        self.lock = threading.Lock()

    def allow(self, key, limit):
        with self.lock:
            current = time.monotonic()
            if len(self.buckets) > 4096:
                self.buckets = defaultdict(
                    deque, {k: v for k, v in self.buckets.items() if v and v[-1] > current - 60}
                )
            q = self.buckets[key]
            while q and q[0] <= current - 60:
                q.popleft()
            if len(q) >= limit:
                return False
            q.append(current)
            return True


limiter = Limiter()


def digest(req):
    return sha(req.cookies.get("baymark_session", "").encode())


def role(req: Request, db: Session = Depends(session)):
    t = db.get(Token, digest(req))
    if t and t.expires > now() and (t.role in passwords or (PREVIEW and t.role == "operator")):
        return t.role
    raise HTTPException(401, "Sign in to continue.")


def admin(who: str = Depends(role)):
    if who != "admin":
        raise HTTPException(403, "Administrator access required.")
    return who


def issue(db, response, who):
    token = secrets.token_urlsafe(32)
    db.execute(delete(Token).where(Token.expires <= now()))
    db.add(Token(digest=sha(token.encode()), role=who, expires=now() + 28800))
    audit(db, who, "Signed in")
    db.commit()
    response.set_cookie(
        "baymark_session", token, max_age=28800, secure=SECURE, samesite="strict", httponly=True
    )
    return dict(role=who, preview=PREVIEW)


def login(credentials: Credentials, response: Response, db: Session = Depends(session)):
    name = credentials.role
    if not PREVIEW:
        try:
            if (
                hasher.verify(passwords.get(name, passwords["operator"]), credentials.password)
                and name in passwords
            ):
                return issue(db, response, name)
        except VerifyMismatchError:
            pass
    audit(db, "anonymous", "Sign-in rejected")
    db.commit()
    raise HTTPException(401, "Invalid credentials.")
