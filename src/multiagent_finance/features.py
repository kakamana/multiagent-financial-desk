"""Per-role retrieval indexes + aggregator features."""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ROLES = ("analyst", "risk", "compliance")

POSITIVE_WORDS = {"raised", "beat", "growth", "strong", "expand", "partnership", "positive"}
NEGATIVE_WORDS = {"miss", "cut", "fell", "headwind", "fraud", "sanction", "inquiry", "investigation", "restated", "fine", "negative"}

VETO_EVENT_TYPES = {"regulatory", "sanction", "fraud"}
WATCHLIST_KEYWORDS = ("watchlist", "review", "inquiry", "investigation")


@dataclass
class RoleIndex:
    role: str
    rows: pd.DataFrame
    vectorizer: TfidfVectorizer
    matrix: csr_matrix


def _build(role: str, rows: pd.DataFrame, text_col: str = "text") -> RoleIndex:
    vec = TfidfVectorizer(min_df=2, max_features=20000, ngram_range=(1, 2))
    X = vec.fit_transform(rows[text_col].fillna("").tolist())
    return RoleIndex(role=role, rows=rows.reset_index(drop=True), vectorizer=vec, matrix=X)


def build_indexes(events: pd.DataFrame, reports: pd.DataFrame) -> dict[str, RoleIndex]:
    analyst_rows = reports.rename(columns={"report_id": "id"})[["id", "ticker", "text"]].copy()
    analyst_rows["text"] = analyst_rows["text"].fillna("")
    risk_rows = pd.concat([
        events.rename(columns={"event_id": "id"})[["id", "ticker", "text", "event_type", "impact"]],
        reports[reports["text"].str.contains("risk", case=False, na=False)]
            .rename(columns={"report_id": "id"})[["id", "ticker", "text"]]
            .assign(event_type="report", impact="neutral"),
    ], ignore_index=True)
    compliance_rows = pd.concat([
        events[events["event_type"].isin(VETO_EVENT_TYPES)]
            .rename(columns={"event_id": "id"})[["id", "ticker", "text", "event_type", "impact"]],
        reports[reports["type"] == "10-K"].rename(columns={"report_id": "id"})[["id", "ticker", "text"]]
            .assign(event_type="report", impact="neutral"),
    ], ignore_index=True)
    return dict(
        analyst=_build("analyst", analyst_rows),
        risk=_build("risk", risk_rows),
        compliance=_build("compliance", compliance_rows),
    )


def retrieve(idx: RoleIndex, query: str, ticker: str | None, k: int = 5) -> pd.DataFrame:
    q_vec = idx.vectorizer.transform([query])
    sims = cosine_similarity(q_vec, idx.matrix)[0]
    if ticker is not None and "ticker" in idx.rows.columns:
        company_mask = (idx.rows["ticker"].values == ticker).astype(float)
        sims = sims * (0.4 + 0.6 * company_mask)
    top = np.argsort(-sims)[:k]
    out = idx.rows.iloc[top].copy()
    out["score"] = sims[top]
    return out


def _word_count(text: str, words: set[str]) -> int:
    return sum(1 for w in re.findall(r"\w+", text.lower()) if w in words)


def analyst_view(top: pd.DataFrame) -> tuple[str, float, str]:
    text = " ".join(top["text"].astype(str).tolist())
    pos = _word_count(text, POSITIVE_WORDS)
    neg = _word_count(text, NEGATIVE_WORDS)
    if pos + neg == 0:
        return ("hold", 0.4, "Insufficient signal in retrieved reports.")
    pos_ratio = pos / (pos + neg)
    if pos_ratio >= 0.6:
        return ("buy", float(min(1.0, 0.5 + pos_ratio / 2)),
                f"Positive language outweighs negative ({pos} vs {neg}).")
    if pos_ratio <= 0.3:
        return ("trim", float(min(1.0, 0.5 + (1 - pos_ratio) / 2)),
                f"Negative language outweighs positive ({neg} vs {pos}).")
    return ("hold", 0.5, f"Mixed signal ({pos} positive vs {neg} negative).")


def risk_view(top: pd.DataFrame) -> tuple[str, float, str]:
    if "impact" not in top.columns:
        top = top.assign(impact="neutral")
    neg = int((top["impact"] == "negative").sum())
    if neg >= 3:
        return ("block", float(min(1.0, 0.5 + neg / 10)),
                f"{neg} negative-impact items in top retrieval.")
    if neg >= 1:
        return ("warn", 0.6, f"{neg} negative-impact items present.")
    return ("ok", 0.55, "No adverse risk signals in top retrieval.")


def compliance_view(top: pd.DataFrame) -> tuple[str, float, str]:
    if "event_type" not in top.columns:
        top = top.assign(event_type="report")
    veto_hits = int(top["event_type"].isin(VETO_EVENT_TYPES).sum())
    text = " ".join(top["text"].astype(str).tolist()).lower()
    watchlist_hit = any(kw in text for kw in WATCHLIST_KEYWORDS)
    if veto_hits > 0:
        return ("block", float(min(1.0, 0.6 + veto_hits / 10)),
                f"{veto_hits} compliance-flag events found.")
    if watchlist_hit:
        return ("review", 0.6, "Watchlist / inquiry language detected.")
    return ("pass", 0.55, "No compliance flags found in top retrieval.")
