# 03   |   Baymark engineering specification · v1

**Design fixed before implementation.** Single-organisation, retrospective workshop decision support. A service engineer imports an APS diagnostic cohort, chooses how many specialist reviews to simulate, checks the price of resilience to missing telemetry and exports a traceable queue. The buyer is a service analytics lead at a Swedish heavy-vehicle OEM, workshop network or industrial research partner. Scania service engineering is the closest data fit. Volvo Group is a separate potential research partner requiring its own model. Existing fleet platforms own dispatch. This product owns the reproducible comparison before changing a review policy.

**Non-goals and safety boundary.** Each row is an already faulty case. No prediction of breakdown time, cause, roadworthiness, benefit of repair or probability in the general fleet. No write path to vehicles, work orders or driver management. Keep mandatory inspections, safety alerts and normal diagnostic procedures outside the capacity calculation. Do not defer them. A human must review any operational translation. The demonstration uses the public Scania APS benchmark only. No arbitrary sensor CSV is compatible.

## Functional contracts

| User problem and workflow | Input → behaviour and output | Benefit and failure handling |
|---|---|---|
| Planner needs reproducible evidence · start public replay or select a CSV | Operator uploads pristine APS header and rows, optional class. Validate all rows, record content digest, version and missingness, score all scenarios server-side. Return opaque case IDs. | Prevent silent feature permutation. Reject duplicates in header, shape errors, infinities, extreme values and unusable rows as a whole. No raw file storage in DB. |
| Specialist time is scarce · set review slots and compare policies | Select one batch and K. Show priority order, selected status, scenario costs, baseline swaps and stress sensitivity. Server solves bounded assignment on cached scores. | Reveal the cost of making a more stable plan. Reject impossible K. Flag non-optimal solver fallback, never fabricate a solution. |
| Specialist needs context · open a row | Display observed and masked scores, missing inputs, model version, allocation and reference outcome if supplied. | Identify dependence on missing data. Never present masked scores as causal effects. Show unknown labels explicitly. |
| Analyst needs a record · revisit batch or export | Persist immutable scoring snapshot. Download current plan with case ID, decision, K, policy and model for reproducible comparison. | Support offline reconciliation without names. Restrict exports to authenticated users and avoid user-controlled formula fields. |
| Owner needs quality control · inspect model registry | Admin selects a validated version. Check file integrity, schema, metrics and ability to infer before activation. Old runs stay pinned. | Roll back by reactivating a compatible version. Reject corrupt or incompatible bundles. Fail readiness if active model is unavailable. |
| Operator needs oversight · inspect audit and monitoring | Auth events, imports, model changes and retention are logged. Expose data drift and measured outcome metrics on labelled batches. | Detect degradation without storing raw features. No outcome claim for unlabelled cohorts. Limit access and retain only agreed time window. |

Future work requires separate approval and validation. Add workshop-specific feature mappings and delayed outcome joins with held-out sites, then validate unequal slot lengths and real fault correlations. Later add SSO group mapping, signed remote registry, independent audit storage and integration with dispatch in read-only mode. Avoid automatic retraining, live safety decisions and recording operator performance.

## Diagrams

### Overall architecture
```mermaid
flowchart LR
  U[Planner or admin] -->|HTTPS| W[Static React and reverse proxy]
  W -->|Same origin REST| A[FastAPI]
  A --> V[CSV validator]
  V --> M[Calibrated trees]
  M --> S[Scenario scores]
  S --> DB[(PostgreSQL)]
  DB --> O[Allocation solver]
  O --> A
  A --> DB
  R[Versioned read-only models] --> M
```

### Component interaction
```mermaid
sequenceDiagram
  actor User
  participant UI
  participant API
  participant DB
  participant ML
  User->>UI: Select public replay or CSV
  UI->>API: Send authenticated request
  API->>DB: Verify session, role and active model
  API->>ML: Validate, infer, mask and rescore
  ML-->>API: Score matrix, drift and summary
  API->>DB: Commit snapshot and audit event
  API-->>UI: Batch ID
  UI->>API: Query policy and slots
  API->>DB: Read pinned scores
  API-->>UI: Optimise and return ranked queue
```

### Data flow and deletion
```mermaid
flowchart LR
  CSV[Bounded UTF-8 upload] --> T[Validate fixed schema]
  T --> X[Ephemeral float matrix]
  X --> F[Prepare five views]
  F --> P[Probability matrix]
  P --> B[(Batch snapshot)]
  T -->|Optional outcomes only| B
  X --> D[Discard after processing]
  B --> C[Scenario comparison and export]
  B -->|Retention job| E[Delete expired runs]
```

### ML lifecycle
```mermaid
flowchart LR
  H[Verify public archive digest] --> Split[Fit and calibration split]
  Split --> Train[Tree and linear baseline]
  Train --> Cal[Calibrate and validate]
  Cal --> Hold[Fixed test and stress replay]
  Hold --> Store[Immutable release artefacts]
  Store --> Gate[Review schema, results and safety]
  Gate --> Active[(Active version)]
  Active --> Watch[Drift and labelled performance]
  Watch -->|Investigate| Split
  Watch -->|Rollback| Gate
```

### Deployment boundary
```mermaid
flowchart TB
  Browser[Managed browser over VPN] -->|TLS| LB[Internal ALB with ACM]
  subgraph Stockholm private VPC
    LB --> Front[Non-root web container]
    Front --> API[Non-root application and ML]
    API --> DB[(PostgreSQL on encrypted EBS)]
    API --> Registry[Read-only bundle]
    DB --> Backup[Encrypted snapshots and logical backups]
  end
  CI[Approved release] -->|SSM| Front
  API --> Logs[Restricted logs and metrics]
```

React with TypeScript supports a responsive planner and typed tables. FastAPI provides validation, cookie sessions and OpenAPI. One process boundary for Python, CPU LightGBM, scikit-learn calibration and SciPy/HiGHS avoids distributing private feature vectors. Limit concurrent CPU jobs and upload size. SQLAlchemy targets PostgreSQL with SQLite for a portable single-process installation. No multi-tenant access. A bounded JSON snapshot keeps scenario columns and provenance atomic. No Redis, task queue, GPU, external inference service or Kubernetes needed. At larger volumes move training and uploads to isolated workers with an authenticated queue, store immutable arrays in region-bound object storage, separate metadata and rows, use managed PostgreSQL, and centralise rate limiting before scaling replicas.

### Persistent schema and protocol

* Users are provisioned by deployment configuration with distinct operator and admin credentials. Store expiring random session token digests with principal and role. Operator can read, import and replay. Admin can activate models and purge. Optional preview mode is isolated from live installations.
* Batches have unique ID, UTC creation time, source, digest, pinned model ID, row count and snapshot JSON containing derived probabilities, ordinal IDs, completeness, optional labels and monitoring. No registration numbers, free text or driver data. Index time for history and purge.
* Model pointer is a singleton in SQL referencing an immutable bundle version on disk. Bundles contain feature order, calibrator, native booster, parameters, training digest, metrics, environment and reference summaries. Audit rows store UTC, principal, action and minimal details. No bearer secrets or telemetry logs. Use transactional mutations, parameterised queries and schema creation for v1. Require reviewed migrations before changing persisted shape.
* Same-origin JSON under /api. Session, login and logout, batches, example, batch plan with bounded slots and policy, models and activation, audit, retention, health and metrics. Raw CSV upload has no multipart file-path handling. Generated OpenAPI and the operations guide define exact routes, statuses and limits. Return structured errors for 4xx and generic internal errors with request IDs. Cookies HttpOnly, SameSite Strict and Secure on TLS. Require a custom request header on writes. No cross-origin access. Public liveness and readiness reveal status only.
* Release isolation. On-premises Compose is the primary installation. PostgreSQL on a private bridge, no database or application listener outside the stack. Serve static assets locally. For AWS use private Stockholm subnet and controlled HTTPS ingress, instance role, no SSH, snapshot policy and restricted registry access. CI validates code, builds versioned images, scans, checks startup and persistence, then gates staging and production separately. Keep the prior image pair and matching database recovery point.

## Mathematical specification

For each case i with 170 numeric fields x and natural missing values, estimate p = P(APS component failure | faulty case, x, benchmark selection). Minimise binary log-loss by additive histogram tree boosting with learned missing directions. Calibrate raw margins on disjoint training rows using a fitted sigmoid. Compare an intercept/prior, a regularised logistic regression on log-transformed median-imputed counters, and the same calibrated tree with no allocation robustness. No future-horizon interpretation.

Use the released 60,000 training rows, fixed stratified calibration split, seeded model and fixed hyperparameters. Keep the 16,000 official test rows outside fitting and calibration. No vehicle identifiers or reliable chronology for group/time splits. Measure average precision, ROC AUC, Brier, false alarms, misses, precision, recall and challenge loss. Report calibration drift using cohort means and Brier when labels arrive, monitor missingness and distribution change separately. Do not infer safety from a metric. Replay fixed-size batches, paired at identical K. Measure selection turnover, nominal loss and worst scenario regret, plus solver status and wall time. Compare empirical losses and explicitly count ties or reversals. These scenarios are synthetic stress, not observed outages.

**Decision problem.** Define the observed view and four additional views with a predefined disjoint set of channels missing in each. Families are artificial stress partitions, without physical meaning. For scenario s and binary selection z, exactly K reviews, expected benchmark loss is

    L_s(z) = Σ [10 z_i (1-p_is) + 500 (1-z_i) p_is]
    b_is = 510 p_is − 10
    R_s(z) = sum(top K of b_s) − b_sᵀ z

Nominal ranking maximises observed benefit. Minimise t subject to R_s(z) ≤ t for every view, Σz = K and z binary. If a solve times out, retain the best feasible plan or nominal solution with explicit status. Reject any result with worse worst-case regret than nominal, up to numerical tolerance. When capacity is fixed both penalty magnitudes affect units but not the optimal set under uniform positive costs. K is a compulsory simulation count. An unconstrained rational threshold is 10/510. If reviews are optional, charging every slot may be wasteful. No personalised financial claims. This is robustness to score changes, without any guarantee of lower realised loss.

**Gates.** Verify digest, feature schema, finite output, nondegenerate performance relative to prior, deterministic inference and bounded regret. Review every challenger against incumbent on fresh sites before new operational use. Investigate shifts by data provenance first. Retrain offline on consented and independently adjudicated outcomes, hold out later time periods and sites, recalibrate and require manual promotion. Never reuse this benchmark to claim customer accuracy. Performance targets for a future pilot include correct slot counts on every run, no increase in adjudicated safety misses and shorter review time against the existing process. Customer safety owners must define sample sizes and tolerances.

## Data acquisition decision

| Candidate, access and licence | Scale, structure and fields | Use and limits |
|---|---|---|
| Scania CV AB 2016, UCI 421 [aps1], DOI 10.24432/C51S51, HTTPS ZIP | 60,000 train and 16,000 test, preamble then CSV with class plus 170 counters and histogram bins. Training has 1,000 positives. Archive header and na values take precedence over catalogue metadata. | Actual training and test. UCI displays CC BY 4.0, files state GPL v3 or later. Preserve both notices. Fetch from source with hash check. Resolve rights for redistribution, models and commercial use before shipping externally. |
| Scania Component X, Swedish National Data Service [cx1, c5-1–2] | Open access CC BY 4.0, 11 files, 1.54 GiB, longitudinal vehicle readings, specifications, repair and time data. | New task for temporal validation. No APS label mapping. Do not pool datasets. |
| Swedish Trafiklab GTFS Regional [c1-1] and EU transport catalogue [c2-1] | Feed/API timetable and vehicle positions, changing size by operator. Eurostat aggregate freight tables with five distributions listed. Check each distribution's reuse and attribution terms before ingest. | Logistics context only. No diagnostic labels. Neither trains nor tests APS. |
| Kaggle UCI mirror [c4-1], Hugging Face search [c3-1–2], GitHub APS projects [pap2–3] | Mirror has the same task, repo versions and rights vary. A fleet management sample is a different schema. No independent compatible volume established. | Reject as duplicate or incompatible. No third-party model or code imported. |
| Local corruption harness | Four extra views per real row. No simulated outcomes, preserve source conditions. | Stress test only. Missingness may encode service procedures. Synthetic partitions cannot validate field failure modes. |
| Future partner export | Contracted, encrypted, pseudonymous pre-review vectors and downstream adjudication, volumes and rights unknown. | Separate validation and retraining only after lawful access, dictionary, deduplication and leakage review. |

Pinned input digest, model lineage, schema and scenario definitions must accompany every experiment. CSV input order is significant. Reject malformed files without partial writes. Treat na as missing, never zero. Anonymised columns cannot be mapped to actual hardware by guesswork. Production integrations need approved signal semantics, event timestamps, vehicle-group splits, consent or another legal basis where applicable, and independently reviewed labels.
