# Evaluation Plan — Multi-Agent Financial Research Desk

## 1. Held-out eval set
20% stratified by `ticker` and `gold_call` of the 5,000 synthetic questions.

## 2. Primary scorecard
| Component | Metric | Target |
|---|---|---|
| Analyst retriever | Recall@5 | >= 0.70 |
| Risk retriever | Recall@5 | >= 0.65 |
| Compliance retriever | Recall@5 | >= 0.75 |
| Aggregator | Final-call accuracy | >= 0.79 |
| Veto | Precision | >= 0.90 |
| Veto | Recall | >= 0.80 |
| End-to-end | Mean debate rounds | <= 3 |

## 3. Subgroup analysis
- Per-sector recall (financials, energy, tech, consumer, healthcare)
- Per-event-type analyst/risk recall (`earnings`, `guidance`, `news`, `regulatory`, `sanction`, `fraud`)
- Per-`gold_call` precision (buy / hold / trim / block)

## 4. Robustness
- Drop 30% of events -> measure risk recall decay
- Inject 5% adversarial questions (off-ticker phrasing) -> measure veto false-positive rate
- Suppress compliance retriever -> measure final-call accuracy decay (should be substantial: it's the veto)

## 5. Error analysis
- Confusion matrix on final calls
- 10 false-block samples (compliance triggered erroneously)
- 10 missed-block samples (compliance should have vetoed, did not)

## 6. Business impact simulation
- If 1 in 50 retail recommendations should have been blocked but were not, regulatory risk per quarter is non-trivial.
- Improving veto recall from 0.0 to 0.80 on a 5k question set means ~400 avoided "should have blocked" calls per quarter at scale.

## 7. Deployment readiness checklist
- [ ] Final-call accuracy >= 0.79
- [ ] Veto precision >= 0.90
- [ ] Debate trace persisted per call
- [ ] Model card published
- [ ] Per-sector subgroup recall reviewed
