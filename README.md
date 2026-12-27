# Baymark

**A retrospective inspection planner for heavy-vehicle service engineering.** Import anonymous Scania APS benchmark cases, choose a fixed number of specialist reviews, compare risk-first and minimax-regret queues under simulated telemetry loss, and export a versioned decision record.

[Full report](REPORT.html) · [Engineering specification](docs/03-specification.md) · [Installation and operations](docs/05-operations.md) · [Evaluation](docs/04-evaluation.md) · [API](artifacts/openapi.json) · [Data notices](docs/data-notice.md)

![Inspection planner](artifacts/planner.png)

## Start a fresh installation

Use a Linux x86-64 Docker host with Compose v2.24.4+, BuildKit, OpenSSL and network access to the package registries and UCI. See the [runbook](docs/05-operations.md) for private CA, Python, cloud and recovery instructions.

```bash
./ops/init.sh
docker compose up --build --wait --wait-timeout 180 -d
```

Open [the local planner](http://127.0.0.1:3100). Sign in as Operator with OPERATOR_PASSWORD from the generated private .env. Set eight slots and select **Compare plans**. Toggle **Robust** and open **Changed**. Try **Import batch → Download sample CSV** and upload that file. Review saved batches and export a plan. Administrator access uses ADMIN_PASSWORD from the same file. The localhost-only default uses HTTP. Require HTTPS and SECURE_COOKIE=1 on a network.

## Verified finding

The default calibrated model achieved 0.913 average precision on the 16,000 public test cases, compared with 0.866 for logistic regression. With six slots per group of 200, risk ranking selected 319 of 375 APS cases, logistic ranking 312 and robust selection 317. The robust objective reduced modelled worst-case regret by 30.5% but did not outperform simple risk ranking on confirmed cases. Keep risk first as the reference and use robust selection to investigate sensitivity. No field or financial benefit is established.

**Boundary.** The negative class is other failures. This is a deployable research MVP for historical replay, without roadworthiness clearance, live service decisions, physical fault localisation or time-to-failure estimates. The data are historical and anonymous. The product needs partner access, validated feature mappings, safety review, licence review and stronger identity controls before an operational pilot.

## Repository

| Path | Purpose |
|---|---|
| api/baymark | FastAPI routes, sessions, contracts, SQL storage, training, JSON forest inference and assignment |
| api/evaluate.py and api/tests | Matched-capacity study and unit, integration, ML and security checks |
| web/src and web/tests | React TypeScript planner, SVG tractor, workflows and Playwright acceptance test |
| compose.yaml, api/Dockerfile, web/Dockerfile | Three-service deployment with PostgreSQL, training at build time and local reverse proxy |
| ops | Bootstrap, smoke test, backup and recovery scripts, CloudFormation, regional release and monitoring configuration |
| .github | Delivery workflow and dependency updates. Production needs protected environment configuration. |
| artifacts | OpenAPI, measured results, verification notes and screenshots. No passwords, raw data or compiled model weights. |
| docs | [Discovery](docs/01-discovery.md), [selection](docs/02-selection.md), [design](docs/03-specification.md), [experiments](docs/04-evaluation.md), [operations](docs/05-operations.md), [commercial validation](docs/06-market.md) and [references](docs/sources.md) |

## Repeat the checks

Use a disposable local stack. The smoke check temporarily changes the active model and restarts the stack. The browser test creates a batch.

```bash
set -a
. ./.env
set +a
python3 ops/smoke.py
(cd web && npm ci && npx playwright install chromium && npm run check && npm run build && npm test)
cd api
uv sync --frozen
# Run the next line only if local models do not exist yet
uv run python -m baymark.train
uv run ruff check baymark tests
uv run ruff format --check baymark tests
uv run pytest -q
uv run python evaluate.py
```

For a preinstalled Chromium set CHROMIUM to its executable path. The Python tests use a temporary SQLite database, while the smoke and browser checks use the running stack. See [verification](docs/07-verification.md) for measured coverage and outstanding release gates.
