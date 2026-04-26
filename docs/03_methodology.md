# Methodology — Multi-Agent Financial Research Desk

Three agents, three tool sets, one aggregator.

| Agent | Sees | Output schema |
|---|---|---|
| Analyst   | reports (`10-Q`, `10-K`, `news`) | `{view: buy|hold|trim, confidence, rationale, sources}` |
| Risk      | events + 10-K risk sections      | `{view: ok|warn|block, confidence, rationale, sources}` |
| Compliance| compliance flags + 10-K          | `{view: pass|review|block, confidence, rationale, sources}` |

> **Production stack:** three independent agents behind any hosted endpoint (e.g. GPT-4o-mini, Mistral-Large, Llama-3-Instruct), orchestrated via LangGraph.
> **Notebook stack (Dataiku-friendly):** rule-based stubs over per-role TF-IDF retrievers + sklearn LR aggregator.

---

## 1. Per-role retrieval

Each agent has its own TF-IDF index built over a filtered slice of the corpus:

- **Analyst** index: all `reports` rows.
- **Risk** index: all `events` (concatenated to a text view) + 10-K rows whose text contains the keyword `risk`.
- **Compliance** index: all `events` with `event_type in {regulatory, sanction, fraud}` + 10-K rows.

For a query $q$ and role $r$ with index $I_r$:

$$ \text{score}_r(q, p) = \frac{\langle \phi_r(q), \phi_r(p) \rangle}{\|\phi_r(q)\|\,\|\phi_r(p)\|}. $$

Top-5 paragraphs per role.

## 2. Per-role rule-based view

In the notebook fallback, each agent maps its retrieved text to a discrete view:

- Analyst — sentiment over the top-5 (positive ratio): >= 0.6 -> `buy`, <= 0.3 -> `trim`, else `hold`.
- Risk — count of negative event-impacts retrieved: >= 3 -> `block`, 1-2 -> `warn`, 0 -> `ok`.
- Compliance — presence of `regulatory|sanction|fraud` event-types: present -> `block`, "watchlist" tagged -> `review`, else `pass`.

Each role also returns a confidence in $[0, 1]$ derived from the magnitude of the underlying signal.

## 3. Aggregator

The aggregator takes the three views + confidences and returns a final call:

$$ \text{final} = \begin{cases} \texttt{block} & \text{if compliance == block} \\ \arg\max_{c \in \{\text{buy}, \text{hold}, \text{trim}\}} \sum_{r} w_r \cdot \mathbb{1}[\text{view}_r = c] \cdot \text{conf}_r & \text{otherwise} \end{cases} $$

with weights $w_{\text{analyst}}=1.0$, $w_{\text{risk}}=0.6$, $w_{\text{compliance}}=0.4$.

The **compliance veto** is hard: any compliance `block` overrides everything. A learned LR aggregator (`models.py::train_aggregator`) is provided to upgrade this rule to a fully data-driven aggregator.

## 4. Debate loop

If analyst and risk disagree (e.g. analyst=`buy`, risk=`block`), a second debate round re-runs each agent with the *other agent's* top sources injected as additional context. We cap rounds at 3.

## 5. Evaluation
| Component | Metric |
|---|---|
| Per-role retriever | Recall@5 (gold per role) |
| Aggregator        | Final-call accuracy |
| Veto              | Veto precision, veto recall |
| End-to-end        | Mean debate rounds |

## 6. References
- Du et al., *Improving Factuality and Reasoning via Multiagent Debate*, 2023.
- Park et al., *Generative Agents*, 2023.
- Manning & Schütze, *Foundations of Statistical NLP*, ch. 15 (vector-space retrieval).
