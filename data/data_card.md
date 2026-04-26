# Data Card — #27 Multi-Agent Financial Research Desk

## Dataset composition

| Layer | Source | Rows | Purpose |
|-------|--------|------|---------|
| events | Synthetic (`multiagent_finance.data`) | ~15,000 | Risk + compliance retrieval |
| reports | Synthetic | ~10,000 | Analyst retrieval (`10-Q`, `10-K`, `news`) |
| questions | Synthetic | 5,000 | Eval + aggregator training |

## Schemas

**events:** `event_id, ts, ticker, event_type (earnings|guidance|news|regulatory|sanction|fraud), impact (positive|neutral|negative)`
**reports:** `report_id, ticker, type (10-Q|10-K|news), text`
**questions:** `q_id, question, ticker, gold_call (buy|hold|trim|block), gold_event_ids`

## Known biases
- Templated text → easy on bag-of-words; a real corpus is much noisier.
- The `block` class is over-represented (~12%) so the system learns to use the veto.
- Sector mix is balanced; production sees skewed coverage.

## PII
None. Synthetic only.

## Splits
80/20 stratified by `ticker` x `gold_call`.

## Reproducing
```bash
python -m multiagent_finance.data
```
Deterministic seed = 42.

## Licensing
- Synthetic only — MIT (this repo).
