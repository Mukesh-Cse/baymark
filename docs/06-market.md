# 06   |   Customer validation and commercial plan

## Who could use this

The first buyer hypothesis is a Swedish service engineering group with several workshops, an existing diagnostic export, independent technician outcomes and an actual limit on specialist review hours. A small fleet with few confirmed cases or a mature OEM platform that already audits policy changes is a poor prospect. The public dataset is anonymous. Even Scania would have to confirm that its current data can be mapped to a meaningful task. Start by selling a **retrospective evaluation**. Do not promise to install a universal truck diagnostic model.

| Prospect or partner | First conversation | Important boundary |
|---|---|---|
| Scania service, connected services or reliability engineering in Sweden | Ask a service engineering manager to walk through one historical inspection queue and identify pre-decision fields. | Public APS and ProCare sources demonstrate relevance. Separate rights and access still required. |
| Volvo Group service analytics and diagnostic engineering | Ask the uptime owner about mixed-fault case review, outputs from current remote diagnostics and review costs. | Different manufacturer and labelling. The model cannot be transferred directly. |
| Independent heavy-vehicle workshop network, logistics operator or authorised dealer | Ask workshop lead and scheduler for evidence of competing requests and how time limits are enforced. | Verify contract permits export. Dealers may lack labels, rights and enough volume. |
| RISE, Chalmers and Vinnova's FFI community | Explore a retrospective machinery or vehicle service test with an independent evaluator [rise1, vin1–2, new5-1–2]. | Prior programmes are leads, without implied access or an open grant. |
| AI Sweden and industrial integrators such as Jernbro | Explore isolated evaluation and data localisation, and compare the log-alignment alternative [sw1, vin1]. | Recheck membership, partner availability and data terms. Industrial signals need a separate model. |

**Buying group.** Service engineering manager or industrial technology manager owns throughput. Workshop specialists review exceptions. Head of ML and model risk owner challenge calibration. Data engineering lead and CDO control mappings and retention. Infrastructure architect and DevOps manager own installation, support and recovery. Security director, data protection officer and product safety owner can veto. CTO sponsor, procurement and legal decide internal development vs supplier contract. Each is a role to identify in discovery. No person has been contacted.

## Twenty interview questions

Ask for recent examples before showing a demo. Record role and process. Obtain permission for notes and remove names.

1. Walk me through the last shift when several fault reports arrived together.
2. How was the order of work decided that day?
3. Which kinds of checks are mandatory, and who sets those rules?
4. How many cases entered and left the queue on the last complete working day?
5. What changed on a day when demand looked different?
6. Which tools, vendor programmes and exports did the team use?
7. Where do technicians spend their time between receiving an alert and recording a diagnosis?
8. What information was available at the moment each decision was made?
9. How do you handle gaps in readings, and what tends to explain them?
10. Describe the last time the initial diagnosis changed. What made the difference?
11. How are outcomes recorded for cases that received no specialist review?
12. What determines how long an inspection takes?
13. How do you estimate the cost of an extra check, a late diagnosis and lost availability?
14. How frequently do you revisit prioritisation rules, and what triggers a review?
15. How do you currently evaluate whether a policy change helped?
16. Which interfaces and data definitions would an external evaluation need?
17. Which data may leave the workshop, under what agreement and for how long?
18. What security, safety and staff consultation steps precede a trial?
19. How was the last comparable software purchase or internal build funded and approved?
20. What evidence, price range and contractual terms would justify continuing, changing or discontinuing an evaluation?

## Proposed falsification sequence

1. **Discovery, weeks 1–3.** Target twelve interviews across at least three organisations, split among planners, technicians, service owners and IT. Independently code frequency, binding capacity, recovery cost and workarounds. Look for counterexamples. Stop if fewer than two independent sites document recurring discretionary queues or existing software already answers the question.
2. **Data gate, weeks 3–6.** Obtain a limited evaluation agreement, lawful basis review, signal catalogue, de-identified sample, eligibility rules, fault onset and decision timestamps. Run a leakage audit. Determine whether unresolved cases ever receive independent diagnoses. Reject a pilot trained only on actions already taken. If clock alignment prevents joining inputs and outcomes, revisit Clockloom.
3. **Retrospective paired evaluation, weeks 7–12.** Freeze candidate, mapping, costs, operating point and baseline. Follow time order and group by vehicle and site. Match specialist minutes, not merely review counts. Include existing OEM order, workshop policy, logistic baseline, risk ranking and robust selection. Audit a random sample of unselected cases if safe and approved. Measure unreviewed confirmed faults, additional checks, decision time, calibration, turnover, worst observed subgroup performance and export burden. Review unusual cases blinded to policy.
4. **Shadow period, conditional.** Service owners specify tolerated risk and a minimum useful labour reduction before examining results. Estimate sample size using pilot discordance, site clustering and desired confidence. Many ordinary days with few failures may require months. Stop on any safety concern or missing ground truth. Only proceed with the safety owner, representative outcomes, signed-off uncertainty bounds, successful recovery test and a priced purchase decision. Continue normal safety procedures throughout.

## Market and economics

**Measured context.** Trafikanalys lists 86,125 heavy lorries in traffic in Sweden at year-end 2025 [traf2]. This is a national vehicle count. It says nothing about compatible vehicles, available work orders or purchasing organisations. SCB's technology adoption percentage has a different denominator. Do not multiply them. The serviceable market is unknown.

**Pricing evidence.** Fleetio lists Essential, Professional and Premium tiers [fle1, c6-2]. A third-party pricing review and competitor comparison indicate approximately USD 4, 7 and 10 per vehicle/month on annual billing [price1–2]. These are directional anchors for a broader fleet package. Verify with a current Swedish quote. No directly comparable local price was verified for ProCare, Stratio or stress testing.

**Scenario arithmetic in SEK, excluding VAT.** Offer a fixed 6–10 week evaluation at 90,000–180,000, conditional on integration effort. Explore 120,000–240,000 per site/year with a capped number of models. Test an enterprise option at 450,000–900,000 annually plus agreed on-premises support and data integration. These are hypotheses. Charge mapping work separately at agreed day rates and avoid vehicle-based fees if the unit of use is a service desk. A paid evaluation is stronger buying evidence than a favourable interview.

| Illustration only | Eligible buying sites assumed | Annual licence per site | Implied annual pool at 100% | Assumed initial sites won | Annual recurring revenue |
|---|---:|---:|---:|---:|---:|
| Small niche | 10 | 120,000 | 1.2m | 1 | 120,000 |
| Middle case | 30 | 180,000 | 5.4m | 5 | 900,000 |
| Expansion in Sweden | 75 | 240,000 | 18m | 12 | 2.88m |

These are arithmetic sensitivities, **not estimates of actual site counts or forecasts**. Build a verified list of service organisations, remove overlapping groups, count only sites with legal access and enough independent cases, then replace the assumptions. Even the middle case would be thin for a full engineering team.

**Break-even test.** At 180,000 per year plus 120,000 setup amortised over two years, annual customer cost is 240,000 before internal labour. At an assumed 800 per workshop hour, that needs 300 saved hours per year absent any other benefit. Measure value as avoided rework hours × loaded cost plus avoided documented disruption minus incremental checks, subscription, integration and operating costs. Never translate challenge units into kronor. For the vendor, budget 2,000–6,000 per month per isolated pilot for infrastructure and 4–12 engineering hours per month at an assumed 900 per hour. This gives recurring direct costs of 67,200–201,600 per year before sales and development. At the high end a mid-priced licence loses money. Reduce support or change the offer.

**Acquisition.** Seek introductions through mobility research programmes and existing service integrators. Assume 3–9 months for a paid evaluation with a large firm and longer for deployment. Supply security questionnaire, DPA if needed, architecture, provenance, incident contacts, insurance, acceptance test and exit plan. An in-house team should build if it has consistent data, capacity and a maintained evaluation harness. An incumbent should win if dispatch integration and continuous fleet coverage dominate. Baymark earns a fee only if a verified, independently reproducible policy comparison costs less than maintaining that capability internally. Expand to Nordic and then EU workshop groups only after repeatable mappings, local legal review and a second independent Swedish deployment.

## Development roadmap

Forward estimates assume two engineers, an ML lead and part-time safety, service and security specialists. Phases can overlap where gates allow. The shipped public-data build covers a narrow part of each phase. Production adoption remains conditional.

| Phase and duration | Tasks and output | Depends on | Risk and exit criterion |
|---|---|---|---|
| 1 · Discovery, 3 weeks | Interview, competitor trial, rights review, signed decision map | Partner introductions | No real queue. Two sites evidence recurring constraints. |
| 2 · Design, 2–3 weeks | Define point-in-time schema, safety exclusions, cost function, threat model and data agreement | Phase 1 and data steward | Selection bias. Stakeholders approve auditable evaluation plan. |
| 3 · Core, 4–6 weeks | Build source adapter, quality gates, labels and local model with baselines | Approved sample and reference diagnoses | Leakage or schema mismatch. Reproducible site and time holdouts. |
| 4 · Integration, 3–4 weeks | Operator workflow, SSO, group roles, outcome joins, telemetry and immutable audit | Sandbox and identities | Permission creep. Authorised end-to-end shadow replay and negative access tests. |
| 5 · Deployment, 2–4 weeks | Harden private stack, scan, stage, restore and rollback drill | Approved cloud or site, approved licences | Installation restrictions. Customer observes recovery to agreed objectives. |
| 6 · Validation, 6–12+ weeks | Paired study, safety review, load, security, cost and usability testing | Representative fault volume | Underpowered results. Pre-agreed bounds met and paid next step or stop. |
| 7 · Improvement, 4–8 weeks then quarterly | Recalibrate, measure real outages, address reliability and transfer to a second site | Approved study results | Overfit first site. Independent replication and support economics pass. |
