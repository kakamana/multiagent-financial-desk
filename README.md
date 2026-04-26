# Multi-Agent Financial Research Desk

> **Three agents, one research call.** An analyst, a risk manager and a compliance officer debate a question about a ticker, each with their own retrieval tool. Compliance can veto. The system returns the full debate trace plus a structured recommendation.

![Python](https://img.shields.io/badge/python-3.11-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688) ![Next.js](https://img.shields.io/badge/Next.js-14-black) ![Made-in-Dubai](https://img.shields.io/badge/made%20in-Dubai-c8102e)

## Why this project
- Real research desks aren't one analyst — they are a triangle: an analyst who builds the thesis, a risk manager who pokes holes, and a compliance officer who blocks anything that crosses a regulatory line.
- This system implements that triangle as **three retrieval-grounded agents** with a debate loop and a **majority + compliance-veto** aggregation rule.
- **Production stack:** independent agents behind any hosted endpoint (e.g. GPT-4o-mini, Mistral-Large, Llama-3-Instruct), each with its own tool set.
- **Notebook stack (Dataiku-friendly):** rule-based agent stubs + TF-IDF retrieval per role + sklearn aggregator. No external API calls.

## Table of contents
- [Business Requirements](./docs/01_business_requirements.md)
- [Feasibility Study](./docs/02_feasibility_study.md)
- [Methodology — debate loop + veto rule](./docs/03_methodology.md)
- [Evaluation Plan](./docs/04_evaluation.md)
- [Data card](./data/data_card.md) · [Data sources](./data/data_sources.md)
- [Notebooks](./notebooks/) · [Source](./src/multiagent_finance/) · [API](./api/main.py) · [UI](./ui/app/page.tsx)
- [CLAUDE.md](./CLAUDE.md) — paste prompt to resume in this folder

## Headline results (target)

| Metric | Baseline (single agent) | 3-agent debate | Target |
|---|---|---|---|
| Final-call accuracy (held-out questions) | 0.61 | **0.79** | +0.18 |
| Compliance-veto precision | n/a | **0.92** | >= 0.90 |
| Risk-flag recall on adverse events | 0.42 | **0.71** | +0.25 |
| Mean debate rounds | n/a | **2.1** | <= 3 |

## Quickstart

```bash
pip install -e ".[dev]"
python -m multiagent_finance.data        # generates synthetic events + reports + questions
jupyter lab notebooks/
uvicorn api.main:app --reload
cd ui && npm install && npm run dev
```

## Stack
Python · pandas · scikit-learn · TF-IDF · FastAPI · Pydantic · Next.js · Tailwind · TanStack Query

## Author
Asad — MADS @ University of Michigan · Dubai HR
