# 07   |   Verification and handover

Executed in the supplied Linux x86-64 workspace with local Docker, Node 24, Python 3.12 and headless Chromium. See [the runbook](05-operations.md) for environments and commands, and the README for the full check sequence. The externally accessible demonstration uses the isolated operator preview. The full Compose stack uses passwords and PostgreSQL on loopback.

| Acceptance area | Evidence | Disposition |
|---|---|---|
| Data and fit | Verified source SHA-256, 60,000 train and 16,000 official test rows, seeded training and a second run inside Docker. Local and container 1.0 JSON model SHA-256 matched. | Passed on this platform |
| ML and policy | Compared prior, linear and tree classifiers. Per-version native equivalence checks cover all five views. Enumerated all feasible assignments on small inputs to check the solver. | Passed. Robust did not exceed risk ranking on labelled hits. |
| Unit and integration | 15 pytest cases passed including schema, nonfinite values, rate limiting, unauthorised routes, login, logout, role isolation, immutable scoring, promotion, corruption, label separation, persistence and regret. | Passed. The test client emits an httpx deprecation warning. Migrate to its supported replacement before removal. |
| Stack | Built web, API and database images with an optional trusted CA mount. Health checks passed for all three. No LightGBM installation in the runtime image. | Passed after correcting CA trust, file access and local health probe handling |
| User path | Playwright drove Chromium through sign-in, rejection of a bad CSV, successful upload and inference, eight-slot comparison, slot change, case explanation, CSV export, reopening, models, mobile search and logout. | Passed against PostgreSQL Compose and against local SQLite. Desktop, tablet and phone captures checked. |
| Restart and model rollback | Authenticated admin activated 0.9, scored a new run, restarted all services and matched the full plan and pointer after restart. Restored 1.0 and logged out. | Passed |
| Backup | Custom-format PostgreSQL archive checked by digest and restored into a separate temporary database. Verified model pointer, saved batches and zero restored sessions. | Passed. Full host loss and backup service were not exercised. |
| Logging and controls | Inspected status logs and request IDs. Exercised 401, 403, 413, 415, 422 and 429 responses. | Passed selected checks. No external penetration test. |
| Dependencies | npm audit found no vulnerabilities and pip-audit found no known runtime issues at check time. LightGBM 4.7.0 remains a training-only advisory. See the [security notes](05-operations.md). | Review offline training environment before reuse |
| Container scanning | Trivy 0.77.0 scanned local Linux images for fixable HIGH and CRITICAL vulnerabilities. The final images returned zero in scope after rebuilding Alpine packages, removing the standalone Go privilege helper and using su-exec. [Image IDs and scan counts](../artifacts/scans.json) | Passed this filter. Scanner warned it lacked Alpine 3.25 lifecycle status. No assertion about unfixed or lower-severity findings. |
| Delivery | Checked Compose including the AWS logging override, Python style and lint, client formatting, TypeScript build and region-specific CloudFormation lint. | Local checks passed. See [GitHub Actions](https://github.com/Mukesh-Cse/baymark/actions/workflows/release.yml) for CI results by commit. AWS provisioning, identity setup and customer deployment remain pending. |

### Release decision

Suitable for a controlled public-data demonstration. Do not treat this as commercial release approval. A live rollout still needs a customer-approved decision policy, licensed field data, operational safety case, named identities, an independent security review, tested recovery objectives, protected delivery environments, capacity tests and a witnessed shadow evaluation. Re-run scans against the images actually shipped. Base image tags and security databases evolve.

### Evidence files

The source archive contains machine-readable metrics and scan summaries, the OpenAPI contract, screenshots, Mermaid source in the specification and a self-contained HTML report with rendered diagrams. Select a diagram to enlarge it. The source distribution excludes local secrets, generated model weights, raw CSV data, binaries, image layers, databases, dependency directories and backup files. Model generation runs during installation.
