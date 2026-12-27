# Baymark · Investment decision

**Proceed to customer discovery and a retrospective comparison. Defer live deployment.** A service team with more reported faults than diagnostic slots needs to decide which cases deserve specialist attention. When readings are missing, the useful question is how much that uncertainty changes the queue. Baymark shows which cases move, what is lost under different assumptions, and whether the proposed policy would have found more confirmed faults.

A Swedish industrial research programme documents real sensor quality constraints [vin1]. Scania's released data let us test a related workshop decision using 76,000 public failure records [aps1]. Those are two separate findings. The volume and costs of capacity-constrained Swedish workshop queues remain unverified. This distinction sets the boundary of the investment.

The strongest result came from **risk ranking**. With 480 reviews across 80 simulated queues, the tree model selected 319 confirmed APS cases, seven more than the linear baseline. The more complex robust policy selected 317. It reduced sensitivity measured in expected loss units, but that is not sufficient reason to adopt it. The product makes the trade-off inspectable and leaves the better observed policy as the default.

**What to demonstrate.** Open a public replay. At eight review slots one assignment changes between policies. Open the two affected cases and inspect the effect of removing groups of counters. Show the recorded outcome after reviewing the scores. Export the candidate plan with the model version and source digest. No operational action occurs.

**What to validate next.** Establish whether at least two independent sites document recurring discretionary queues. Ask whether their existing OEM platform already solves the comparison, whether pre-decision measurements can be mapped to independent diagnoses and whether those datasets can legally and safely be used. If any of these gates fail, pause adoption. Revisit the manufacturing log-alignment opportunity if timestamp quality is the limiting problem.

This report is an evidence review, technical specification and measured implementation record. It contains no customer endorsements, proprietary company records, Swedish sales forecast or safety certification. Commercial figures and delivery durations are planning assumptions.
