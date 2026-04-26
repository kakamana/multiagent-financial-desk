# Business Requirements — Multi-Agent Financial Research Desk

## 1. Problem Statement
Buy-side and corporate-strategy teams ask the same question of every ticker — "should we buy more, hold, or trim?" — and the answer must come from three perspectives: the **analyst** (what is the upside), the **risk manager** (what could blow up), and the **compliance officer** (is there a rule we cannot cross?). Today this is a meeting, not a workflow. Leadership wants a research-desk system where three agents run the same query in parallel, debate, and produce a final call with a **transparent debate trace** and a **veto marker** when compliance blocks the trade.

## 2. Stakeholders
| Role | Interest | Success criterion |
|------|----------|-------------------|
| Portfolio Manager | Faster ticker triage | <= 30 seconds per /research call |
| Risk Manager | Adverse-event surfacing | Risk-flag recall >= 70% on adverse events |
| Compliance Officer | Veto power on tagged tickers | Veto precision >= 90% |
| Head of Research | Audit trail for every call | Full debate trace persisted per call |
| Investor Relations | Consistent narrative | Same question -> same final-call >= 95% of the time |

## 3. Business Objectives
1. Achieve **final-call accuracy >= 0.79** on a held-out gold set.
2. Keep **compliance-veto precision >= 0.90** so vetoes are not over-triggered.
3. Surface **risk recall >= 0.71** on questions about tickers tagged with adverse events.
4. Cap **mean debate rounds <= 3** for cost predictability.

## 4. KPIs
| KPI | Definition | Target | Baseline |
|-----|-----------|--------|----------|
| Final-call accuracy | argmax over {buy, hold, trim} matches gold | >= 0.79 | 0.61 |
| Compliance veto precision | % of vetoes that match gold-veto | >= 0.90 | n/a |
| Risk-flag recall | adverse events flagged / adverse events present | >= 0.71 | 0.42 |
| Mean debate rounds | avg rounds before stop | <= 3 | n/a |

## 5. Scope
**In scope:** synthetic market events + reports + 5,000 questions across ~30 tickers; English text only.
**Out of scope:** live market data; real-money trading; multi-asset (only equities in scope).

## 6. Constraints & Assumptions
- **Vendor-neutral LLM** behind any hosted endpoint.
- **PII:** none — synthetic data only.
- **Compute:** notebook fallback CPU-only (Dataiku-compatible).

## 7. Risks
| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Compliance over-vetoes | Medium | Medium | Calibrate veto threshold; review samples weekly |
| Analyst over-confidence | High | High | Risk agent acts as devil's advocate by design |
| Hallucinated event references | Medium | High | All claims must cite a `report_id` or `event_id` |
| Vendor lock-in | Medium | Medium | Adapter pattern per agent |

## 8. Timeline
- **Week 1** — synthetic events + reports generator + EDA
- **Week 2** — per-role TF-IDF retrievers + rule-based agent stubs
- **Week 3** — sklearn aggregator + veto rule + eval harness
- **Week 4** — FastAPI + Next.js cockpit; ship
