# 02   |   Fifteen competing investments

These are proposed working names, not cleared marks. Each entry compares a deployment we could build with a documented product or technical approach. Public materials seldom disclose model weights, training sets or service internals. Architecture descriptions of incumbents stop at their public interfaces. A gap means **a capability to check in a vendor trial**. References resolve in the [index](sources.md). Estimates are engineering effort for a prototype with data in hand, excluding procurement and production assurance. Metrics are experiments to run. No savings are assumed.

### 01 · Tracefold / P01,04
**Restore service after a multi-site change.** Swedish NOCs need to rank a likely initiating change despite truncated traces. Dynatrace correlates topology and events in its platform, PyRCA provides Python graph methods, incident.io and Rootly coordinate response [a1-1, new3-1, c13-1–2]. Compare their ranking under deliberate trace gaps with an on-premises OpenTelemetry collector, temporal dependency graph and gradient ranker trained on change-to-incident distance and rollback outcomes. Surface the smallest additional trace sample that changes the top candidate. Keep identifiers local. High, 18 engineer-weeks. Sell per domain if top-three recall and restoration time improve. Hidden common causes and incumbent coverage are major risks.

### 02 · Burstroom / P02
**Price interrupted compute.** Swedish SaaS platform teams must balance wasted requests against memory kills. CAST AI already automates rightsizing in Kubernetes [a2-1]. Replay Prometheus load and OOM events inside a cluster using a conditional quantile forest plus a constrained resource allocator, reporting spend at matched p99 latency under correlated bursts. Read-only namespace permissions. Medium, 9 weeks. Per-cluster opportunity. Sparse peak events and easy replication make this weak.

### 03 · Testbound / P05
**Select CI work with an explicit omission budget.** Embedded software teams need to handle changed dependencies. Launchable uses change and test history for predictive selection [a3-1]. A local CI plug-in would combine compiler dependencies with calibrated test failure probabilities, enforcing hardware and subsystem coverage via set cover. Use private build manifests and flaky-test histories, no source export. Medium, 12 weeks. Sell per runner pool if board-hours fall at fixed escaped defects. Novel defects have no historical labels. Never omit mandatory suites.

### 04 · Portpath / P06
**Split legacy migration work by observed coupling.** SEB-like migration teams need to preserve reflective and SQL links. OpenRewrite applies recipes to code [a4-1]. Use local JVM traces, build files and SQL templates to learn edge confidence from observed co-change. Partition modules under transaction constraints, then invoke existing recipes. Exclude query payloads. High, 20 weeks. Integration-led licence measured by rollback rate per migrated module. Rare unexercised paths and long sales cycles limit transfer.

### 05 · Unitline / P07
**Detect schema-valid semantic changes.** Spotify-like event teams need to catch unit and denominator shifts. Monte Carlo supports column lineage and downstream impact [a5-1, sp1]. An in-warehouse job compares conditional quantiles and candidate scale transforms along a dbt graph using daily sketches and deploy metadata. Return a failing invariant and affected consumers, with minimum cohort sizes. Medium, 11 weeks. Charge per pipeline if precision and time to isolation beat contracts and existing observability. Promotions can resemble errors.

### 06 · Codebridge / P08
**Preserve local clinical meaning in migrations.** Swedish regions and health software suppliers already have openEHR and low-code platforms [tiet1, a12-1]. A region-hosted terminology service could score bilingual field pairs with embeddings and constrain matching by units and cardinality. Use reviewed templates, never patient text. Human approval required. High, 18 weeks. Migration licence based on accepted mappings per hour and harmful errors. Sparse gold mappings and clinical risk impede entry.

### 07 · Clockloom / P09,20
**Align machinery logs before training.** Swedish CNC integrators combine MES events and sampled SCADA channels. Maximo scores anomalies and project teams already perform signal processing [a14-1, vin1]. A local historian sidecar learns lag distributions using repeated cycle anchors, monotone dynamic programming and a reject option, preserving original timestamps and a transformation record. Use cycle IDs, sensor windows and technician anchors. OT read-only. Medium, 14 weeks. Site licence if verified joins rise at fixed mismatch rate. Repeated cycles can be unidentifiable without anchors.

### 08 · Labelwake / P11
**Decide whether drift warrants retraining.** Nordic risk teams can monitor feature shifts with Evidently [a6-1]. A private warehouse job would combine delayed label survival curves and inverse observation weighting to estimate eventual loss with uncertainty. Requires historical decision, prediction and outcome dates. Restrict joins by role. Medium, 12 weeks. Per-model licence if false retrains fall at matched detection delay. Non-random missing labels invalidate weights.

### 09 · Wattfit / P12
**Find a cheaper inference placement under quality constraints.** Klarna-like model platform teams can already benchmark endpoints with Inference Recommender [a8-1, kla1]. A private replay worker fits Gaussian-process response surfaces for latency, cost and validation loss across precision and batch sizes. Select next experiments by constrained improvement on anonymised request shapes and approved evaluation sets. Medium, 9 weeks plus GPU rental. Per-team fee if benchmark compute falls. Hardware churn erodes the advantage.

### 10 · Shiftproof / P13,15
**Reduce benign identity review during rota changes.** Swedish SOCs already get behavioural baselines through Sentinel [a9-1]. A tenant-local review layer estimates excess event counts conditional on approved role schedules using hierarchical Poisson models and analyst dispositions. Minimise identity retention and forbid employee scoring. High, 16 weeks. Price by analyst workload if adjudicated false alarms fall without losing detections. Sensitive integrations and serious bias risks. No automated suppression.

### 11 · Buildwitness / P14,24
**Route uncertain supplier inventory matches.** Embedded OEM release owners have Dependency-Track policy analysis and device-specific hardening [a10-1, axis1]. Reconcile signed component manifests and variant aliases on-premises using deterministic identifiers first, then a pair classifier on ambiguous versions trained with signed resolutions. No changes without release-owner sign-off. Medium, 10 weeks. Per-product licence measured by unresolved records and false merges. Reliable identifiers remove most ML value.

### 12 · Cellreserve / P17
**Quantify service risk before radio sleep.** Ericsson and operators already use adaptive sleep with KPI measurement [a7-1]. An offline network twin would stress spatially correlated load spikes using graph quantile forecasts and constrained scenario replay from cell counters, mobility aggregates and sleep history. Confine to operator lab. Very high, 25 weeks. Per-region licence if energy falls at matched tail service. Counterfactual KPIs, confidentiality and powerful incumbents are blockers.

### 13 · Screwprint / P18
**Separate changing load from ball-screw wear.** Volvo GTO-type plants use condition monitoring. Viking Analytics offers explainable vibration analytics [vin1, goth1–2]. A local FFT feature extractor and contrastive encoder match windows by motion recipe and load, then estimate residual wear with conformal ranks. Collect drive current, vibration, speed and replacement records across machines. No PLC writes. High, 19 weeks. Per-line licence if nuisance calls fall at fixed warning lead time. Scarce failures and domain shifts limit calibration.

### 14 · Depotmargin / P22,23
**Price the next unreliable charging slot.** Swedish freight depots already have Einride charging controls and Nordic balancing solutions [en1, a11-1]. A depot service combines quantile arrival models on historical plug events and a scenario MILP constrained by grid caps, departure charge and tariff. Report the marginal value of increasing connection capacity. Replace driver IDs with trip tokens. High, 18 weeks. Per-depot advisory licence if peak cost falls without missed departures. Tariff specificity and correlated delays threaten repeatability.

### 15 · Baymark / P21
**Allocate limited APS diagnostic reviews when telemetry is incomplete.** Swedish service engineering teams must decide which fault cases get a specialist slot. ProCare monitors components remotely, Stratio diagnoses fleets, Preteckt and Fleetio/Uptake enable proactive work [scan2, str1–2, swe1, fleet1]. Open-source APS projects already classify faults and optimise cost [pap1–3, git1–2]. Use a self-hosted calibrated tree model on anonymous counters. Remove whole channel groups, recompute optimal queues and minimise the worst loss relative to each scenario's best feasible queue. Show who would lose a slot and why, with versioned replay. No vehicle identifiers or automated release. Medium, 14 weeks. Site licensing depends on measured reduction in missed cases at a fixed budget. Mapping and safety constraints could kill it.

## Weighted decision

Points already include weights. Originality, severity, technical innovation, Swedish fit, MVP feasibility, commercial potential, accessible data and scale each run from zero to the column maximum. Near maximum means clear distinguishing experiment, costly operational decisions, substantial engineering contribution, direct local signal, bounded build, identifiable budget, available labels and repeatability respectively. Scores are founder judgements, not empirical probabilities. Treat differences below five as fragile.

| Rank | Investment | O/20 | S/20 | T/15 | SE/15 | F/10 | C/10 | D/5 | Scale/5 | Total |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|1|Baymark|16|18|14|15|9|8|5|4|89|
|2|Clockloom|17|17|13|15|8|8|3|4|85|
|3|Depotmargin|14|18|14|14|7|9|3|4|83|
|4|Screwprint|14|17|13|15|7|8|3|4|81|
|5|Unitline|14|16|12|12|9|8|4|5|80|
|6|Tracefold|13|18|13|14|6|8|2|4|78|
|7|Cellreserve|11|19|14|15|4|8|1|4|76|
|8|Labelwake|14|15|13|11|8|7|2|5|75|
|9|Testbound|12|14|12|13|8|7|3|5|74|
|10|Codebridge|13|17|11|13|6|7|2|4|73|
|11|Portpath|12|16|12|12|6|8|2|4|72|
|12|Shiftproof|10|17|11|12|6|8|1|4|69|
|13|Wattfit|9|13|11|11|9|7|4|4|68|
|14|Burstroom|8|14|10|11|9|7|4|4|67|
|15|Buildwitness|9|15|8|13|8|6|3|4|66|

## Five finalists under the same burden of proof

| Candidate | First credible test and strongest cheap rival | Evidence needed before integration | Compounding asset if successful | Stop or pivot when |
|---|---|---|---|---|
| Baymark | Paired batches on the public split, same calibrated model ranked by risk, stress tests with and without missing groups | Pre-review data, field dictionary, actual slot histories, independent diagnosis | Local disruption profiles and adjudicated decision outcomes | Risk sorting suffices, no discretionary slots exist or the mapping is unavailable |
| Clockloom | Independently timestamp a cycle and compare joins with fixed offset and cross-correlation | Read-only historian sample with known anchors and maintenance gaps | Equipment-specific clock error library | Periodicity prevents identifying true matches, or clock synchronisation alone fixes it |
| Depotmargin | Reconstruct dispatch with strictly as-of arrivals against earliest-deadline scheduling and existing vendor plan | Meter cap history, tariff and departure requirements | Matched delay and charging distributions by site | No tariff exposure or forecasts add little over constraint solving |
| Screwprint | Hold out a machine and its maintenance period, compare OEM thresholds by load band | Confirmed replacements under multiple recipes, sensor mounting consistency | Cross-machine recipe alignment | Labels track operator decisions instead of wear or existing system performs as well |
| Unitline | Inject semantic changes into approved pipeline replays, compare contracts and existing lineage alerts | Historical incidents, protected aggregates, access to owners | Approved invariants and historical valid transformations | Contracts already catch material incidents or alert fatigue grows |

**Select Baymark for a falsifiable feasibility build.** Clockloom has strong Swedish plant evidence but lacks ground truth for clock alignment. Depotmargin has priceable outcomes but requires simultaneous fleet, grid and tariff data. Screwprint needs long observation periods. Unitline is easier to integrate but faces a crowded observability market. Removing Baymark's five data points puts Clockloom ahead. The availability of independent, pre-decision customer evidence is therefore the first commercial gate.

### Originality check and redesign

The initial idea of a more accurate APS classifier fails a novelty test. IDA 2016, academic work and GitHub already supply cost benchmarks. Schedule optimisation from remaining useful life and active feature acquisition also have prior art [opt1–2, val1–2]. US12093901B2 describes vehicle component predictive maintenance and US6609051B2 describes condition monitoring. US7636622B2 concerns interactive diagnostics [pat1, pat3, c10-1]. These are search hits, without claim charts, family status or European clearance. Search Espacenet and PRV by claims, active jurisdictions and assignee with counsel before sale.

The narrower question is whether a workshop can **measure and limit queue changes caused by absent channel families** at a fixed capacity, expose displacement and retain the evidence. Compare this against an unchanged risk sort, existing vendor exports and specialist review. The minimax criterion itself is established mathematics. Practical defensibility would come from deployment integrations and verified scenario libraries. There is no evidence of exclusivity, patentability, field advantage or willingness to pay. If the incumbent can supply the same audit and stress workflow, prefer integration or stop.
