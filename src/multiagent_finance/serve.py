"""Inference for the multi-agent debate desk."""
from __future__ import annotations

import uuid
from functools import lru_cache
from pathlib import Path

import pandas as pd

from . import features as F
from . import models as M

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

MAX_ROUNDS = 3


@lru_cache(maxsize=1)
def _load_corpus():
    events = pd.read_parquet(PROCESSED / "events.parquet")
    reports = pd.read_parquet(PROCESSED / "reports.parquet")
    return events, reports


@lru_cache(maxsize=1)
def _load_indexes():
    events, reports = _load_corpus()
    return F.build_indexes(events, reports)


@lru_cache(maxsize=1)
def _load_agg():
    try:
        return M.load("aggregator_lr.pkl")
    except FileNotFoundError:
        return None


def _run_role(role: str, query: str, ticker: str) -> dict:
    idx = _load_indexes()[role]
    top = F.retrieve(idx, query, ticker, k=5)
    if role == "analyst":
        view, conf, rationale = F.analyst_view(top)
    elif role == "risk":
        view, conf, rationale = F.risk_view(top)
    else:
        view, conf, rationale = F.compliance_view(top)
    return dict(
        role=role,
        view=view,
        confidence=conf,
        rationale=rationale,
        sources=[
            dict(id=str(r.id) if hasattr(r, "id") else "", ticker=str(r.ticker), score=float(r.score),
                 text=str(r.text)[:200])
            for r in top.itertuples()
        ],
    )


def _aggregate(views: dict[str, dict]) -> tuple[str, str]:
    """Return (final_call, reason). Compliance veto is hard."""
    c = views["compliance"]
    if c["view"] == "block":
        return ("block", f"Compliance veto: {c['rationale']}")

    weights = {"analyst": 1.0, "risk": 0.6, "compliance": 0.4}
    score = {"buy": 0.0, "hold": 0.0, "trim": 0.0}
    for role, info in views.items():
        v = info["view"]
        if role == "analyst":
            if v in score:
                score[v] += weights[role] * info["confidence"]
        elif role == "risk":
            if v == "block":
                score["trim"] += weights[role] * info["confidence"]
            elif v == "warn":
                score["hold"] += weights[role] * info["confidence"] * 0.5
        elif role == "compliance":
            if v == "review":
                score["hold"] += weights[role] * info["confidence"]
    final = max(score, key=score.get)
    return (final, f"Aggregated via weighted vote: {score}")


def research_call(question: str, ticker: str) -> dict:
    debate_trace: list[dict] = []
    views = {role: _run_role(role, question, ticker) for role in F.ROLES}
    debate_trace.append(dict(round=0, views={k: {kk: v[kk] for kk in ("view", "confidence", "rationale")} for k, v in views.items()}))

    rounds = 1
    while rounds < MAX_ROUNDS and views["analyst"]["view"] == "buy" and views["risk"]["view"] == "block":
        # Inject the other agent's top sources as additional query context
        extra = " ".join(s["text"] for s in views["risk"]["sources"][:2])
        a_again = _run_role("analyst", question + " " + extra, ticker)
        r_again = _run_role("risk", question + " " + " ".join(s["text"] for s in views["analyst"]["sources"][:2]), ticker)
        views["analyst"] = a_again
        views["risk"] = r_again
        debate_trace.append(dict(round=rounds, views={k: {kk: v[kk] for kk in ("view", "confidence", "rationale")} for k, v in views.items()}))
        rounds += 1

    final, reason = _aggregate(views)

    agg = _load_agg()
    if agg is not None and final != "block":
        feats = M.encode_views(
            (views["analyst"]["view"], views["analyst"]["confidence"]),
            (views["risk"]["view"], views["risk"]["confidence"]),
            (views["compliance"]["view"], views["compliance"]["confidence"]),
        )
        df = pd.DataFrame([feats])[M.AGGREGATOR_FEATURES]
        learned = str(agg.predict(df)[0])
        if learned != final:
            reason += f" | learned aggregator suggested: {learned}"
            final = learned if learned != "block" else final

    return dict(
        analyst_view=views["analyst"],
        risk_view=views["risk"],
        compliance_check=views["compliance"],
        final_call=final,
        final_reason=reason,
        debate_trace=debate_trace,
        audit_id=str(uuid.uuid4()),
        ticker=ticker,
        question=question,
    )
