# Baymark

Baymark helps service engineers compare inspection plans using historical truck fault records. The built-in example shows how missing sensor readings can change which eight cases a workshop selects from a batch of 200.

Each record in the [Scania dataset](https://doi.org/10.24432/C51S51) describes a reported fault. Baymark estimates the probability that the fault involves the air pressure system (APS). You can set a review limit, compare two ways to fill the slots, and export the results.

**Use Baymark for historical analysis only.** It cannot predict when a truck will break down, identify a failed part, or determine whether a truck is safe to drive.

![Baymark inspection planner showing review slots, policy choices, and the ranked queue](artifacts/planner.png)

## Run locally with Docker

Use a Linux x86-64 host with Git, a POSIX shell, OpenSSL, Docker Engine with BuildKit, and Docker Compose v2.24.4 or later. The [setup guide](docs/05-operations.md) recommends two CPUs, 8 GiB of memory, and 12 GiB of free disk space. The first build needs internet access to download dependencies and the public dataset from UCI.

```sh
git clone https://github.com/Mukesh-Cse/baymark.git
cd baymark
./ops/init.sh
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 180
```

Run `./ops/init.sh` only once. It generates separate application and database passwords in `.env` and refuses to overwrite an existing file. Keep `.env` private and out of Git.

The first build verifies the dataset checksum and trains both models. This can take several minutes. You don't need to install Python or Node.js on the host to run the Docker stack.

Open [http://127.0.0.1:3100](http://127.0.0.1:3100), select **Operator**, and sign in with the value of `OPERATOR_PASSWORD` from `.env`.

### Configuration and troubleshooting

- **Port already in use?** Add `WEB_PORT=3101` to `.env`, run `docker compose up -d --wait`, and use port `3101` in the URL.
- **Trouble starting?** Check `docker compose ps` and `docker compose logs api`. The [readiness endpoint](http://127.0.0.1:3100/api/health/ready) returns `{"status":"ready"}` when the API can reach the database and load the active model.
- **Stop and restart** with `docker compose down` and `docker compose up -d --wait`. Keep the PostgreSQL volume to preserve saved batches.
- **Keep HTTP local.** The default setup uses `BIND_ADDRESS=127.0.0.1` and `SECURE_COOKIE=0`. Before allowing network access, configure HTTPS and set `SECURE_COOKIE=1`. See the [operations guide](docs/05-operations.md) for private certificates, backups, and deployment requirements.

## Try the sample batch

On a fresh installation, Baymark opens **Public replay** with the first 200 test cases, eight review slots, and model `aps-1.0`. To start another replay, choose **Import batch** → **Run public replay**.

1. Open **APS-0043**. Its score drops from 91.6% under **Observed** to 9.0% under **A offline**. This scenario hides all readings whose field names start with `a`.
2. Close the case and select **Compare plans**. **Risk first** picks the cases with the highest observed scores. **Robust** considers the original readings and four simulated outages. For each scenario, it estimates how much more a plan would cost than the best plan for that scenario. It tries to keep the largest of these gaps, called *worst-case regret*, as small as possible.
3. Close the comparison, select **Robust**, and choose **Changed**. With eight slots, **APS-0055** replaces **APS-0130**. Set **Review slots** to six and both policies select the same cases.
4. Choose **Export CSV** to save the plan. The export includes every case, even when a filter is active. It records both policies' selections, the scenario scores, slot count, model version, and input checksum.

Reopen saved scores under **Batches**. The planner resets to **Risk first** and up to eight slots, so keep the export if you need the exact plan you reviewed.

## Import a CSV

Choose **Import batch** → **Download sample CSV** for a working example. Use **Choose CSV** to upload it or a smaller set of rows. Use only authorized, anonymous benchmark data. Leave out personal information and vehicle identifiers.

| Field | Requirement |
| --- | --- |
| File | UTF-8 CSV, 1–500 cases, up to 2 MiB |
| Header | Put the [170 APS fields](api/baymark/schema.csv) in the exact sample order on the first line. Remove any introductory text from the original UCI file. |
| Readings | Use numbers from 0 through `1e15` or lowercase `na` for missing values. Include at least one numeric reading per case. |
| Optional outcome | Put `class` first and use `pos` for an APS fault or `neg` for another fault. Omit the entire column if outcomes are unknown. |

Labels let you compare predictions with recorded outcomes. They never enter the model as inputs. Open **Batch details** to inspect missing readings and, for labeled data, prediction quality.

## Why Risk first is the default

On the 16,000 public test cases, the calibrated LightGBM model achieved an average precision of **0.913**, compared with **0.866** for logistic regression.

To compare queues, we split the same cases into 80 consecutive batches of 200. Each method had six slots per batch, or 480 reviews in total.

| Selection method | APS faults selected out of 375 |
| --- | ---: |
| Risk first (`aps-1.0`) | 319 |
| Robust (`aps-1.0`) | 317 |
| Logistic regression | 312 |

**Robust** reduced average worst-case regret by 30.5% but selected two fewer confirmed APS faults than **Risk first**. The benchmark assigns 10 cost units to an unnecessary check and 500 to a missed APS fault. These figures don't establish savings in a working repair shop.

See the [evaluation](docs/04-evaluation.md), [model results](artifacts/aps-1.0.json), and [results at other review limits](artifacts/capacity.json).

## How it works

[Docker Compose](compose.yaml) runs three services.

| Service | What it does |
| --- | --- |
| [Web](web/src) | Nginx serves the React and TypeScript app and forwards `/api/` requests to FastAPI. |
| [API](api/baymark) | FastAPI validates each batch and scores it locally using the original readings and four simulated outages. The planner uses SciPy to solve the robust selection problem. |
| [Database](db) | PostgreSQL 17 stores scores, optional labels, batch metadata, the active model version, sessions, and audit events. The database does not store raw CSV files. |

To change the model, sign in as **Administrator** with `ADMIN_PASSWORD`, open **Models**, and activate `aps-0.9` or `aps-1.0`. The change applies to new batches. Saved batches keep their original scores and model version. **Audit log** shows recent imports, sign-ins, and model changes.

## Run the checks

Run each block from the repository root. For a setup without Docker, follow the [local development instructions](docs/05-operations.md#python-and-frontend-development-without-containers).

### Backend and evaluation

Use Python 3.12, `libgomp`, and [uv](https://docs.astral.sh/uv/) (0.13.9 in CI). Docker keeps its models inside the image, so local tests need a separate copy. On the first run, the training command downloads `api/data/aps.zip` and creates both versions in `api/models/`.

```sh
(
  set -e
  cd api
  uv sync --frozen
  if [ ! -d models/aps-1.0 ]; then
    uv run python -m baymark.train
  fi
  uv run ruff check baymark tests
  uv run ruff format --check baymark tests
  uv run pytest -q
  uv run python evaluate.py
)
```

The [backend tests](api/tests) use a temporary SQLite database. The [evaluation script](api/evaluate.py) prints results for 3, 6, and 12 review slots per batch.

### Web app and integration tests

Use Node.js 24, npm, Python 3, and a disposable Docker stack running on the default port. The [smoke test](ops/smoke.py) temporarily switches models and restarts the stack. Both the smoke test and the [browser test](web/tests) create batches.

```sh
(
  set -e
  cd web
  npm ci
  npm run check
  npm run build
  npx playwright install --with-deps chromium
  cd ..
  set -a
  . ./.env
  set +a
  python3 ops/smoke.py
  cd web
  npm test
)
```

If Chromium is already installed, export `CHROMIUM` with its executable path and skip the browser installation step. The [GitHub Actions workflow](.github/workflows/release.yml) also audits dependencies and scans all three images with Trivy. AWS deployment requires separate configuration.

## Further reading

- [Full report](REPORT.html) — download and open it in a browser to view the diagrams.
- [Project decision](docs/00-decision.md) · [Industry research](docs/01-discovery.md) · [Project selection](docs/02-selection.md) · [Customer validation plan](docs/06-market.md) · [Sources](docs/sources.md)
- [Engineering specification](docs/03-specification.md) · [OpenAPI schema](artifacts/openapi.json) · [Operations and recovery](docs/05-operations.md) · [Verification results](docs/07-verification.md)
- [Data and dependency notices](docs/data-notice.md) — check the UCI and Scania license terms before commercial use or redistribution of the data or built images.
