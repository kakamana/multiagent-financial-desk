# Feasibility Study — Multi-Agent Financial Research Desk

## 1. Data feasibility

### Synthetic events + reports + questions
- **Generator:** `src/multiagent_finance/data.py` writes ~30,000 rows total:
  - events: ~15,000 (`event_id, ts, ticker, event_type, impact`)
  - reports: ~10,000 (`report_id, ticker, type, text`) — types are `10-Q`, `10-K`, `news`
  - questions: 5,000 (`q_id, question, ticker`)

### Real-data analogues
- Edgar full-text 10-Q / 10-K
- Refinitiv news flow
- Bloomberg event feed (license-gated)
- FactSet ESG flags for compliance veto rules

## 2. Technical feasibility
- **Per-role retriever:** TF-IDF over a role-specific subset of the corpus (analyst sees reports + news; risk sees events + 10-K risk sections; compliance sees compliance flags + 10-K).
- **Aggregator:** sklearn LogisticRegression on per-agent confidence vectors.
- **Veto rule:** if compliance confidence on `do_not_trade` >= 0.6 -> final-call = `block`.
- **Compute:** notebook fits in seconds CPU-only.

## 3. Economic feasibility
| Line item | Monthly cost |
|-----------|--------------|
| 1 small container (FastAPI) | ~$8 |
| Hosted endpoint @ ~10k calls/mo (3 agents) | ~$120 |
| Storage | ~$5 |
| **Total** | **~$135 / mo** |

## 4. Operational feasibility
- **Refresh:** synthetic data regenerates in seconds.
- **Monitoring:** per-agent confidence histograms, veto rate, debate round count.
- **Human-in-the-loop:** every "block" outcome routes to a compliance officer for review.

## 5. Ethical / legal feasibility
- **Audit:** debate trace persisted per call.
- **Veto transparency:** the compliance reason is always returned alongside the veto marker.
- **PII:** none in synthetic corpus.

## 6. Recommendation
**Go.** The architecture demonstrates all the agentic-AI primitives — multi-role tools, debate loop, veto rule — on synthetic data that is realistic enough to evaluate against.
