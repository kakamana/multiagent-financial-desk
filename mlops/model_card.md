# Model Card — Multi-Agent Financial Research Desk

## Intended use
Decision aid for portfolio teams: combine analyst, risk, and compliance views
on a question about a ticker, with a debate loop and a hard compliance veto.
Not investment advice.

## Training data
Synthetic events / reports / questions from `src/multiagent_finance/data.py`.
No real PII or market data.

## Model family
- **Production:** three independent agents behind any hosted endpoint
  (e.g. GPT-4o-mini, Mistral-Large, Llama-3-Instruct), each with its own tool set,
  orchestrated as a debate loop.
- **Notebook fallback:** rule-based agent stubs + per-role TF-IDF retrieval +
  sklearn LR aggregator.

## Metrics (held-out test, to be filled)
| Metric | Target |
|--------|--------|
| Final-call accuracy | >= 0.79 |
| Compliance veto precision | >= 0.90 |
| Risk-flag recall | >= 0.71 |
| Mean debate rounds | <= 3 |

## Limitations
- Synthetic templates make per-role retrieval easier than reality.
- Veto rule is hard; production should learn a calibrated veto classifier.
- No live market data — back-testing is for architecture validation only.

## Ethical considerations
- Decision-aid disclaimer in every response.
- Debate trace + veto reason always returned.
- Compliance is a hard gate.

## Retraining
- Aggregator retrained whenever the question/event corpus is regenerated.

## Ownership
- On-call DS: Asad
