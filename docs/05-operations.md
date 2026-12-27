# 05   |   Installation, API, security and operations

## Level 1 and 2 · private demonstration or site pilot

Use Linux x86-64, Docker Engine with BuildKit, Compose v2.24.4 or newer, OpenSSL and a POSIX shell. Allow several minutes, two CPUs, 8 GiB memory and at least 12 GiB free disk for builds. A normal overlay filesystem avoids repeated full image copies. The build downloads locked dependencies and the public UCI archive over HTTPS. The archive is verified before training. Runtime makes no remote model calls. Obtain data rights approval before distributing any built images.

From a fresh checkout, with a working Docker service, run

```bash
./ops/init.sh
docker compose config --quiet
docker compose up --build -d --wait --wait-timeout 180
docker compose ps
curl -fsS http://127.0.0.1:3100/api/health/ready
```

Open [the local planner](http://127.0.0.1:3100). Choose Operator and use OPERATOR_PASSWORD from the newly generated local .env. To change versions choose Administrator and ADMIN_PASSWORD. Read privately. Never post credentials or include .env in source control. The script refuses to overwrite a file. It generates separate hex secrets for PostgreSQL bootstrap, application role and both application principals. SECURE_COOKIE=0 is **only for HTTP loopback**. Set it to 1 behind HTTPS. Default BIND_ADDRESS is 127.0.0.1, WEB_PORT 3100. Never expose a bare HTTP deployment to other users.

The optional trust override for an organisation's trusted CA bundle is

```bash
TRUST_BUNDLE=/etc/ssl/certs/ca-certificates.crt docker compose -f compose.yaml -f ops/trust.yaml build
docker compose up --no-build -d --wait --wait-timeout 180
```

This passes the combined public and corporate CA bundle via a BuildKit secret only. Do not disable certificate checks. For an isolated site, train, verify, scan and approve images on a connected build host, then transfer the exact reviewed API, web and PostgreSQL images with verified digests through the site's approved channel. Copy compose.yaml and ops/db-init.sh and initialise a new .env on the target. Use docker compose up --no-build --pull never -d --wait. Preserve the PostgreSQL major version. Stop with docker compose down. Do not use the volume removal flag.

### Python and frontend development without containers

Use Python 3.12 with libgomp, uv 0.13.9, Node 24 and npm. The API directory is the Python working directory. With .env created at the root, run

```bash
set -a
. ./.env
set +a
(cd web && npm ci && npm run build)
cd api
uv sync --frozen
uv run python -m baymark.train
uv run pytest -q
uv run python -m uvicorn local:app --host 127.0.0.1 --port 3100 --no-access-log
```

Stop the Compose web listener first or choose a free port. Training creates data/aps.zip and models. On later starts skip training. Use a new --out directory for a fresh experiment. The local launcher serves the compiled client and API together. Rebuild web after client changes. SQLite stores baymark.db. DATABASE_URL can point to PostgreSQL using postgresql+psycopg. **preview.py** is a different launcher for isolated public-data demonstrations. It enables automatic operator sessions and uses preview.db. Do not use preview mode with customer data or any production environment.

### Three-minute walkthrough

1. Start the public replay. It contains the first 200 test cases with labels, without any label-based case selection. The initial counter is eight slots. Open APS-0043 and compare observed risk with the view that drops A fields.
2. Open Compare plans. With version 1.0 at eight slots the two policies swap one slot. Switch to Robust, then Changed to inspect the two affected cases. Set six slots to see an example where the selections agree.
3. Download the sample under Import batch. Upload the same file or a properly formed subset. Save the plan using Export CSV. Reopen it through Batches. Labels are optional and excluded from features.
4. Sign in as administrator, activate 0.9 and run a new replay. Check the different version, revisit the original batch and activate 1.0 again. Open Audit log. Keep demonstrations separate from any production database.

## API contract

Prefix /api. All write requests require X-Baymark: 1. Use JSON bodies except for text/csv. The [machine-readable OpenAPI contract](../artifacts/openapi.json) defines detailed field shapes. GET /api/openapi.json serves it directly. All times are Unix seconds. Successful GET and POST return 200 except for imports (201). Use an HTTP cookie jar. Roles are local principals for one site. No tenant isolation inside a database.

| Route | Access | Schema and behaviour |
|---|---|---|
| GET /health/live and /health/ready | Public | Process status. Readiness also checks DB and configured model. |
| GET /session | Public | role or null and preview flag |
| POST /login | Public | JSON role and password → role, preview, HttpOnly cookie. Operator and admin only. |
| POST /preview | Isolated demo only | Empty body creates operator session. Returns 404 otherwise. |
| POST /logout | Signed in | Revoke digest and expire cookie → ok |
| GET /batches | Both | Latest 100 summaries with id, created, source, digest, model and size |
| GET /sample | Both | Labelled public sample CSV |
| POST /example | Both | Empty object → new replay summary |
| POST /batches | Both | Raw UTF-8 CSV, ≤2 MiB, 1–500 rows. Exact schema.csv order with optional leading class (pos or neg), finite 0 to 10^15 or na, at least one reading per row. Returns batch summary. |
| GET /batches/{id}/plan?policy=risk&slots=8 | Both | policy risk or robust, slots 1 through min(size,500). Returns case scores in scenario order, selected, nominal and robust flags, counts, monitoring, costs, regret vectors, swaps and solver status. |
| GET /models | Both | Active ID and available bundles with evaluation and training provenance |
| POST /models/{version}/activate | Admin | Checked local version in form aps-1.0 → active ID. Model files cannot be uploaded. |
| GET /audit | Both | Latest 100 timestamped events, actor role and details |
| GET /metrics | Admin | In-process request, error and row counts since start, SQL batch count and active model |
| POST /retention?days=30 | Admin | Delete older batches, expire tokens and delete audit older than max(days,90). Allowed range 1–3650. Returns removed batch count. |

Typical application errors are JSON with detail. 401 unauthenticated, 403 role or required header, 404 missing run, 413 excessive size, 415 wrong media type, 422 invalid schema or capacity, 429 rate limited, 500 internal failure and 503 busy or unready. Match X-Request-ID to the structured log. Proxy errors can be HTML. A process-local rolling minute permits 10 login or preview calls, 30 other writes and 240 reads per direct peer. The reverse proxy is one peer, so limits are intentionally shared. Add trusted ingress throttling and shared accounting before scaling. Two concurrent scoring or solver jobs per process. Imports are atomic and create a new record on each retry. Check the digest in history before retrying uncertain results.

## Level 3 · optional Stockholm cloud installation

| Criterion | AWS | Azure | Google Cloud |
|---|---|---|---|
| Local infrastructure | Stockholm eu-north-1 [a15-1] | Sweden Central, Gävle [a16-1] | Stockholm listed by Google [a17-1]. Check specific services and failure domains. |
| MVP shape and complexity | EC2 Compose plus internal ALB, SSM, EBS and AWS Backup. Straightforward single-node migration. | VM or Container Apps, private endpoint and managed PostgreSQL. Strong fit where Entra already governs identity. | Compute Engine or Cloud Run plus Cloud SQL. Verify serverless concurrency limits and regional services. |
| Security and growth | IAM, ACM, KMS, Security Groups. Move to ECS and private RDS for replication. | Entra, Key Vault and network security groups. Managed identities simplify Microsoft estates. | IAM, Secret Manager, Cloud KMS, VPC controls. Managed compute scales independent workers. |
| ML and costs | SageMaker optional. Account for ALB, logs, NAT, storage and backups on top of compute. | Azure ML optional. Price private networking, logs and database separately. | Vertex AI optional. Scale-to-zero can reduce compute for intermittent workloads, database remains billable. |

Choose an on-site Compose stack first to minimise data movement. AWS is the reference cloud implementation because an existing private VPC can host the tested stack without re-platforming. No comparable live quotes or customer cloud preference. Request same-region estimates for matched high availability, egress, storage, backup, discounts and support. Regional deployment alone does not establish residency.

### Deployment procedure

1. In eu-north-1 provision or choose a private VPC with VPN, two private subnets in distinct AZs, private DNS and filtered HTTPS egress or equivalent endpoints. Enable EC2 protection in AWS Backup. Supply a current x86-64 hardened image with root device /dev/xvda, Docker Engine and Compose, SSM agent, Python 3, AWS CLI v2, curl, bash and tar. Enable Docker and SSM on boot. Require IMDSv2. No SSH or public IP. Prepare a regional certificate for a corporate DNS name and an SNS incident topic.
2. Prepare regional immutable ECR repositories baymark-api, baymark-web and baymark-db in one account shared by the staging and production roles. Enable scanning. Create a private, versioned, encrypted S3 release bucket per environment, and separate Secrets Manager secrets containing JSON keys DB_ROOT_PASSWORD, DB_PASSWORD, ADMIN_PASSWORD, OPERATOR_PASSWORD, each a distinct 48–128 character lower-case hex secret. Never commit them. Grant the instance profile SSM managed-node access, ECR read, the single secret, read-only release prefix and log stream creation/write within its environment log group. Provide KMS permissions only where needed. AWS Backup needs a service role. Confirm ECR access for all three approved images.
3. Define parameters in the shell. Use a separate stack name, secrets and host for each environment. Inspect the change set before execution. A fresh stack incurs costs. The template retains the host and vault on deletion. Plan explicit cleanup and never replace a stateful instance without a tested restore.

```bash
aws cloudformation deploy --region eu-north-1 --stack-name baymark-stage \
  --template-file ops/stockholm.yaml --no-execute-changeset \
  --parameter-overrides Vpc="$VPC" PrivateA="$A" PrivateB="$B" ClientCidr="$VPN_CIDR" \
    CertificateArn="$CERT" ImageId="$AMI" InstanceProfile="$PROFILE" \
    BackupRole="$BACKUP_ROLE" AlarmTopic="$SNS"
aws cloudformation execute-change-set --region eu-north-1 --change-set-name "$REVIEWED_CHANGE_SET_ARN"
aws cloudformation wait stack-create-complete --region eu-north-1 --stack-name baymark-stage
aws cloudformation describe-stacks --region eu-north-1 --stack-name baymark-stage --query 'Stacks[0].Outputs'
```

4. Alias the approved private DNS name to InternalDns. Check the instance appears in SSM. The ALB health alarm will fire until the first release. Only the ALB can reach 3100. Client HTTPS terminates at the ALB. The short private hop is HTTP. Add TLS re-encryption for policies requiring all hops encrypted.
5. On the authorised GitHub repository use main as the protected release branch. Configure OIDC trust constrained to the repository and environment. Set the environment variables DEPLOY_ROLE, REGISTRY (ECR hostname only), BUCKET (name), INSTANCE (InstanceId output), SECRET_ID and LOG_GROUP (LogGroup output) separately for staging and production. Allow the staging role to push immutable ECR tags. Each role may write its S3 release prefix, invoke SSM on its designated host and read command status. Scope this powerful deployment role tightly. Require independent reviewers, block self-approval and restrict branches on the production environment **before** enabling repository variable DELIVER=true. Without the variable the workflow only verifies. Without configured reviewers GitHub environment naming alone does not enforce approval.
6. Merge the reviewed release once. GitHub Actions runs lint, formatting, dependency audits, model tests, builds, health, restart replay, browser checks and Trivy for fixable high/critical findings. It promotes the tested web, database and API images with the commit SHA. The dispatch script checks the release archive checksum over SSM, reads secrets on the node, installs the Compose stack and verifies local readiness. Validate the private URL, SSO boundary if installed, login, score, monitoring and restore in staging before approving production. Monitor /api/health/ready and CloudWatch alarm. Tag immutability means rerunning a published SHA may require redeploying the existing image pair instead of pushing again.
7. For rollback use the previously approved SHA and its matching /opt/baymark release directory on the host. Through a controlled SSM session run **cd /opt/baymark/PREVIOUS_SHA**, export COMPOSE_FILE=compose.yaml:ops/aws-logs.yaml, then **docker compose up -d --no-build --wait**. Confirm stored credentials are still valid, active model exists in that image and database schema is compatible. Reapply current secrets with ops/release.sh if rotated. If incompatible, isolate writes and restore the corresponding backup to a separate host first. Retire old credential files securely according to site policy.

## Maintenance and recovery

* **Daily.** Check readiness, 5xx, saturation, disk, model status, resource limits and backup jobs. Local log rotation is 3 × 10 MiB per service. The cloud override uses awslogs with 30-day retention. Alert on high disk and error rates in the customer's monitoring stack. A stopped container restarts under unless-stopped. An unhealthy but running process needs an operator or supervisor. Before maintenance drain requests for 30 seconds. Uvicorn has a 20-second graceful shutdown budget.
* **Backups.** Schedule **ops/backup.sh /encrypted/backup** using the site's job runner. It takes a PostgreSQL custom dump without session data, checks readability and saves a digest. Replicate encrypted copies to approved separate storage. Verify with **ops/restore-check.sh /encrypted/backup/FILE.dump** in the project directory. It creates and removes only its own scratch database. This needs spare space. The CloudFormation template additionally schedules daily, 14-day crash-consistent AWS backups. Proposed RPO 24 hours and RTO 4 hours require witnessed drills.
* **Full recovery.** Isolate failed instance and preserve evidence. On a replacement with matching PostgreSQL major, initialise empty volume and roles with the approved credentials and start only db. Verify checksum. Restore to its empty database with **docker compose exec -T db pg_restore -U bootstrap --exit-on-error --single-transaction -d baymark < FILE.dump**. Revoke restored sessions after any disk snapshot restore. Start matching release, verify model ID, cases, latest timestamps, login, health and known plan. Only then change routing. Compare loss window against logs. Restore checks do not certify infrastructure failover.
* **Weekly and on incident.** Review Dependabot and advisories, including build tools. Rotate app credentials in the secret store, recreate the API and revoke existing sessions in SQL. PostgreSQL passwords must actually be changed in PostgreSQL before updating connection settings. Do not assume changing initialization variables changes an existing volume. Run an authorised retention job after confirming preservation obligations. Purge expired copies from object storage, exports and backups on their own schedules.
* **Single-node limitations.** User roles are two site-level accounts. There is no identity federation, unique user accountability, hardened audit sink, point-in-time recovery, automatic failover, durable metrics time series or unattended deletion scheduler. The design supports a controlled pilot. Resolve these before live enterprise use.

## Level 4 · enterprise boundary and legal review

**Proposed controls.** Deploy per customer in their private cloud or on premises. Keep raw exports inside an OT-adjacent read-only staging zone. Allow signed one-way transfers, deny inbound plant control, restrict outbound traffic and use TLS on every service link. Operate hybrid installations by sending only approved aggregate performance summaries out of the site. Integrate an OIDC identity-aware proxy with Entra or customer IdP, validate issuer, audience, expiry and groups server-side, force MFA and replace shared roles with named principals. Forward immutable admin and export events to the customer SIEM. Restrict key access, rotate secrets, pin image digests, generate software bills of materials and verify signatures. Test disaster recovery, penetration resistance and change control independently.

**Threat model.** Unauthorised readers could infer vehicle history. Use isolated networks, minimal fields, cookies, no cross-origin API, bounded uploads, parameterised SQL and read-only model storage. The proxy may temporarily buffer payloads. Treat scores, outcomes, logs, exports and backups as sensitive. Input file hashes support reconciliation, not proof of authenticity. A privileged image author could replace a model and its digest. Enforce registry controls and independent review. An intentionally malformed data distribution can make recommendations useless even if syntactically valid. Stop when scope is doubtful. Shared accounts and a mutable database audit table limit forensic evidence.

**Build advisory.** [GHSA-fhjh-xqqj-cjf5](https://osv.dev/vulnerability/GHSA-fhjh-xqqj-cjf5) affects LightGBM through 4.7.0. No fixed build was listed in the checked advisory. The pipeline trains from the checked dataset and calls no native model file import or SHAP. Only an in-memory model is exported as numeric JSON. The production container installs the trainer into temporary storage and contains no LightGBM package. Keep training isolated and update it when a fix is available. The clean runtime audit does not clear the trainer or all OS packages.

**Applicability, not legal certification.**

* **GDPR.** Even anonymous-looking fault rows could be linkable to drivers via timestamps, case order or work orders. IP addresses and identities in logs may be personal data. Establish controller/processor roles, purpose, Article 6 basis, notices, minimisation and deletion schedule. Execute Article 28 contracts where required. Apply privacy by design, risk-based security, rights workflows and transfer safeguards. Screen for Article 35 DPIA and Article 22 if used for consequential decisions about people. Do not monitor workers. Incident response must assess supervisory notification timing including the 72-hour rule where applicable [a19-1, c7-1].
* **EU AI Act.** Record provider and deployer roles and intended use. The retrospective standalone comparison appears distinct from a regulated vehicle safety component or an Annex III employment tool. Do not assume automatic exemption. Reassess Article 6, Annex I, Annex III, relevant vehicle conformity pathways and application dates against current consolidated law before changing use. If high-risk duties apply, obtain counsel on risk management, data governance, logs, documentation, human oversight, accuracy, cybersecurity, conformity and post-market monitoring. Provide AI literacy and instructions regardless [a18-1, c8-1–2].
* **Swedish cybersecurity law and NIS2.** Check entity type, manufacturing or transport activity, size, exceptions and sector supervision under the law effective 15 January 2026. A supplier may face contractual security, incident reporting and continuity requirements even without direct coverage [gov1–2]. DORA concerns financial entities and relevant providers. It is not assumed to govern a truck workshop [a20-1].
* **Transport and data rights.** Keep statutory vehicle inspection and OEM obligations independent [c9-1]. Ask counsel about vehicle type-approval, UNECE R155/R156 and product safety implications before any connected or vehicle-integrated change. Review the EU Data Act vehicle guidance, trade secrets and licence rights before requesting OEM telemetry [c14-2]. A right to access certain data does not authorise unrestricted model training. Keep Swedish hosting, subprocessors, backups, support access and cross-border transfer review separate.
