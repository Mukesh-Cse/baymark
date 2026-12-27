# 04   |   Experimental record and model card

**Decision.** Use observed-score ranking by default. Keep the robust queue as an explicit sensitivity analysis. The classifier improves on the tested linear comparator. The data do not establish that the robust policy finds more APS faults. These results are from an offline replay of publicly released cases.

### What was measured

Scania CV AB's APS Failure at Scania Trucks, UCI 421, DOI [10.24432/C51S51](https://doi.org/10.24432/C51S51), published for the IDA 2016 challenge. Actual header is class followed by 170 fields. The negative class consists of other failures. No censored healthy fleet, repair effectiveness or timing is available. The split puts 800 positive cases in 48,000 fit rows and 200 in 12,000 sigmoid calibration rows. The supplied 16,000-row holdout contains 375 positives. Neither model used those rows for fitting. The two versions were evaluated on the same public test. Future tuning requires a fresh holdout.

The primary model uses 145 LightGBM rounds, binary objective, 24 leaves, minimum 35 observations per leaf, learning rate 0.065, deterministic CPU fitting and seed 417. The earlier configuration uses 65 rounds. Fixed unweighted training preserves the rare-case base rate for later calibration. Sampling a balanced set without probability correction would change the interpretation of the cost threshold. The linear comparator uses log1p, training medians, standardisation and L2 logistic regression. Average precision is the recall-weighted sum of precisions at successive thresholds. It is informative under imbalance. ROC AUC, Brier and costs answer different questions.

### Classification with no slot constraint

Classify positive above or equal to 10/510. The observed 1.0 confusion counts are 361 true positives, 383 false positives, 14 false negatives and 15,242 true negatives. Precision is 48.52%, recall 96.27% and false positive rate 2.45%. High recall still means many unnecessary specialist checks.

| Model | Average precision | ROC AUC | Brier ↓ | False alarms | Misses | 10 FP + 500 FN ↓ |
|---|---:|---:|---:|---:|---:|---:|
| Fit prior | 0.0234 | 0.5000 | 0.02293 | 0 | 375 | 187,500 |
| Linear | 0.8659 | 0.9908 | 0.00712 | 567 | 20 | 15,670 |
| Tree 0.9 | 0.9062 | 0.9929 | 0.00595 | 442 | 13 | 10,920 |
| Tree 1.0 | 0.9132 | 0.9955 | 0.00547 | 383 | 14 | 10,830 |

Loss fell by 4,840 benchmark units versus the linear baseline. The source archive reports a better IDA 2016 winning cost of 9,920. No state-of-the-art claim. Version 0.9 misses one fewer APS case and does slightly better on the six-slot hit count. Choose the model against the actual review objective. Version 1.0 is a demonstrator, selected for its higher calibration-split average precision and lower Brier error. Neither version has prospective evidence.

### Same number of reviews

The evaluation chunks the test file into 80 consecutive groups of 200. These are artificial queues. The real dataset was neither reordered to improve results nor supplied with workshop-shift IDs. Count labelled APS cases included, out of 375. The file-order policy is a weak sanity check. It cannot represent a real workshop policy.

| Slots per batch | Total reviews | File order | Logistic ranking | Risk first 1.0 | Robust 1.0 | Illustrative 95% interval, robust minus risk |
|---:|---:|---:|---:|---:|---:|---:|
|3|240|4|206|212|210|−5 to 0|
|6|480|13|312|319|317|−8 to +4|
|12|960|20|356|365|365|−4 to +4|

Intervals use 10,000 paired resamples of the 80 batch-level differences, seeded 417, using percentile bounds. Treat these as sensitivity to the sampled batches. Repeated vehicles cannot be excluded. Exchangeability and independence across real shifts are unverified. Results from these alternative capacities are exploratory.

At six slots, robust swaps 47 positions across 80 batches. It captures more positives on three batches, fewer on five and the same number on 72. Its realised cost is 30,630 vs 29,610 for risk first. The modelled mean worst-case regret drops from 104.70 to 72.74 units (30.5%). This decrease is partly mechanical because the optimisation targets that quantity. Scores on masked inputs may be miscalibrated. A simulated outage may tell us little about an actual failure to record sensor readings.

### Runtime, validation and reproducibility

* Python 3.12.14, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.10.0 and offline LightGBM 4.7.0. Two CPU quota, 8 GiB limit, shared build workload. One local run measured 4.52 seconds to score 16,000 cases under five views with the portable scorer, excluding model loading, API, database and solver. The 95th percentile of the 80 six-slot solves was 289 ms in that run. All 80 returned optimal status. This is neither a load test nor an SLA.
* The training exporter accepts numeric binary trees only. Every release compares all 80,000 probabilities per version to direct native predictions and stops if maximum error exceeds 1e-10. Both versions recorded zero maximum difference. The API interprets bounded JSON trees and checks model digest, field names and a zero-vector canary. Input labels are isolated from prediction. Outcomes in the UI refer to recorded historical labels.
* Reproduce from the api directory with **uv run python -m baymark.train --out models-new**, then **MODEL_DIR=models-new uv run python evaluate.py**. Use an unused directory. The pinned dataset digest, model hash, parameters and metrics are in [aps-1.0](../artifacts/aps-1.0.json), [aps-0.9](../artifacts/aps-0.9.json) and [capacity](../artifacts/capacity.json). Minor numerical differences and solve times depend on platform. Any solver fallback must be reported.
* Operational release gate is stricter than the code's minimum eligibility test. Code requires calibration-set AP above prevalence and Brier below the constant fit, checks parity, and tests non-regression against linear on this public benchmark. The sigmoid uses that calibration set, so its score there is optimistic. Require an independent time/site split for any operational release. Archive signed image digest, immutable release ID, training commit, review decision, model manifests and dataset entitlement together. Do not silently overwrite an identifier.
* Monitor the maximum per-column missing-rate shift and labelled Brier score against the fit and calibration references. Exploratory flags trigger at over 15 percentage points or +0.02 Brier for n ≥ 100. A maximum over 170 fields has multiple-testing risk. No label means no outcome alert. Check changes in vehicle mix, measurement collection and calibration before retraining. Log cohort size and uncertainty. Investigate monthly or immediately on a safety incident, field mapping change or persistent flag. Stop use on unexpected scope or broken provenance.
* Software releases package multiple compatible bundles. Model activation is a separate audited pointer change. Activate the previous version to roll back future imports. Existing snapshots retain probabilities and label metadata. Allocations are recomputed by the running solver. Preserve the CSV export, release digest and policy for an exact decision record, particularly in case of ties. Re-score using the original approved input after a mapping fix. Never train directly on accepted recommendations.
