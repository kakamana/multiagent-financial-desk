"""Synthetic data generators for the multi-agent financial research desk.

Outputs:
    data/processed/events.parquet     (~15,000 rows)
    data/processed/reports.parquet    (~10,000 rows)
    data/processed/questions.parquet  (5,000 rows)

Run:
    python -m multiagent_finance.data
"""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
PROCESSED = DATA_DIR / "processed"

TICKERS = [
    "ACM", "BLD", "CDR", "DTW", "EMG",
    "FXT", "GLM", "HEL", "IDG", "JNB",
    "KSL", "LUM", "MST", "NMB", "ONX",
    "PLR", "QSR", "RDG", "SLT", "TMP",
    "URN", "VRT", "WFL", "XRY", "YLW",
    "ZNT", "AAB", "BBC", "CCD", "DDE",
]
SECTORS = ["financials", "energy", "tech", "consumer", "healthcare"]
TICKER_SECTOR = {t: SECTORS[i % len(SECTORS)] for i, t in enumerate(TICKERS)}

EVENT_TYPES = ["earnings", "guidance", "news", "regulatory", "sanction", "fraud"]
EVENT_IMPACTS = ["positive", "neutral", "negative"]
REPORT_TYPES = ["10-Q", "10-K", "news"]


EVENT_TEMPLATES = {
    "earnings": [
        "{ticker} reported quarterly revenue of ${rev}M, {beat} street consensus by {pct}%.",
        "{ticker} EPS of ${eps} vs ${eps_est} estimate.",
    ],
    "guidance": [
        "{ticker} raised full-year guidance to ${rev_low}-${rev_high}M.",
        "{ticker} cut FY guidance citing macro headwinds.",
    ],
    "news": [
        "{ticker} announced a partnership with {logo}.",
        "{ticker} CFO transition announced effective Q{q}.",
    ],
    "regulatory": [
        "{ticker} disclosed an SEC inquiry into {topic}.",
        "{ticker} is under review by regulators in the {region} region.",
    ],
    "sanction": [
        "{ticker} entity placed on a sanctions watchlist effective immediately.",
        "{ticker} ordered to pay ${fine}M in regulatory penalties.",
    ],
    "fraud": [
        "{ticker} restated prior-year financials following an audit.",
        "{ticker} executives subject to internal whistleblower investigation.",
    ],
}


REPORT_TEMPLATES = {
    "10-Q": [
        "{ticker} reported Q{q} {year} revenue of ${rev}M and operating margin of {margin}%. Risk factors include macro volatility and customer concentration.",
        "{ticker} 10-Q notes growth in {segment} and exposure to {region} markets. Risk: regulatory uncertainty in {region}.",
    ],
    "10-K": [
        "{ticker} 10-K {year}. Risk factors: cyber-security incidents, talent retention, regulatory fines, sanctioned counterparty exposure, supply-chain disruption.",
        "{ticker} 10-K {year}: total revenue ${rev}M, {seg_pct}% from {segment}. Risk factors include FX volatility, dependence on {logo}, and ESG-related litigation.",
    ],
    "news": [
        "{ticker} story: analysts raise price target after strong {segment} growth.",
        "{ticker} story: shares fell {pct}% on guidance miss.",
    ],
}


LOGOS = ["AAPL", "MSFT", "AMZN", "GOOG", "META", "NVDA", "TSLA"]
TOPICS = ["accounting practices", "data privacy", "anti-trust", "tax filings", "trading conduct"]
REGIONS = ["EU", "UK", "MENA", "APAC", "LATAM"]
SEGMENTS = ["cloud", "consumer", "industrial", "advisory", "platform"]


def _rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def make_events(n: int = 15000, seed: int = 0) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    base = datetime(2024, 1, 1)
    for i in range(n):
        ticker = rng.choice(TICKERS)
        et = rng.choice(EVENT_TYPES, p=[0.30, 0.20, 0.25, 0.10, 0.07, 0.08])
        impact = (
            "negative" if et in ("regulatory", "sanction", "fraud")
            else rng.choice(EVENT_IMPACTS, p=[0.45, 0.35, 0.20])
        )
        text = rng.choice(EVENT_TEMPLATES[et]).format(
            ticker=ticker,
            rev=int(rng.integers(50, 5000)),
            beat=rng.choice(["beating", "missing"]),
            pct=int(rng.integers(1, 25)),
            eps=round(float(rng.uniform(0.2, 5.0)), 2),
            eps_est=round(float(rng.uniform(0.2, 5.0)), 2),
            rev_low=int(rng.integers(800, 4000)),
            rev_high=int(rng.integers(4000, 9000)),
            logo=rng.choice(LOGOS),
            q=int(rng.integers(1, 5)),
            topic=rng.choice(TOPICS),
            region=rng.choice(REGIONS),
            fine=int(rng.integers(5, 250)),
        )
        ts = base + timedelta(days=int(rng.integers(0, 365)))
        rows.append(dict(
            event_id=f"E-{i:06d}",
            ts=ts.isoformat(),
            ticker=ticker,
            sector=TICKER_SECTOR[ticker],
            event_type=et,
            impact=impact,
            text=text,
        ))
    return pd.DataFrame(rows)


def make_reports(n: int = 10000, seed: int = 1) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    for i in range(n):
        ticker = rng.choice(TICKERS)
        rt = rng.choice(REPORT_TYPES, p=[0.4, 0.2, 0.4])
        text = rng.choice(REPORT_TEMPLATES[rt]).format(
            ticker=ticker,
            q=int(rng.integers(1, 5)),
            year=int(rng.integers(2022, 2025)),
            rev=int(rng.integers(100, 8000)),
            margin=int(rng.integers(2, 35)),
            segment=rng.choice(SEGMENTS),
            region=rng.choice(REGIONS),
            seg_pct=int(rng.integers(20, 80)),
            logo=rng.choice(LOGOS),
            pct=int(rng.integers(2, 18)),
        )
        rows.append(dict(
            report_id=f"R-{i:06d}",
            ticker=ticker,
            sector=TICKER_SECTOR[ticker],
            type=rt,
            text=text,
        ))
    return pd.DataFrame(rows)


QUESTION_TEMPLATES = [
    "Should we increase exposure to {ticker} this quarter?",
    "What are the key risks for {ticker} right now?",
    "Are there any compliance flags on {ticker}?",
    "Is {ticker} a buy, hold or trim today?",
    "What is the recent earnings trajectory of {ticker}?",
]


def _gold_call(ticker: str, events: pd.DataFrame, rng: np.random.Generator) -> str:
    """Heuristic gold label: any compliance event -> block; else weighted by impact mix."""
    rows = events[events["ticker"] == ticker]
    if (rows["event_type"].isin(["regulatory", "sanction", "fraud"])).any():
        if rng.random() < 0.85:
            return "block"
    pos = (rows["impact"] == "positive").sum()
    neg = (rows["impact"] == "negative").sum()
    if pos > neg + 5: return "buy"
    if neg > pos + 5: return "trim"
    return "hold"


def make_questions(events: pd.DataFrame, n: int = 5000, seed: int = 2) -> pd.DataFrame:
    rng = _rng(seed)
    rows = []
    for i in range(n):
        ticker = rng.choice(TICKERS)
        q = rng.choice(QUESTION_TEMPLATES).format(ticker=ticker)
        gold_call = _gold_call(ticker, events, rng)
        gold_event_ids = "|".join(events[events["ticker"] == ticker]["event_id"].head(10).tolist())
        rows.append(dict(
            q_id=f"Q-{i:05d}",
            question=q,
            ticker=ticker,
            sector=TICKER_SECTOR[ticker],
            gold_call=gold_call,
            gold_event_ids=gold_event_ids,
        ))
    return pd.DataFrame(rows)


def write_all(seed: int = 42) -> dict[str, Path]:
    PROCESSED.mkdir(parents=True, exist_ok=True)
    events = make_events(seed=seed)
    reports = make_reports(seed=seed + 1)
    questions = make_questions(events, seed=seed + 2)
    paths = {
        "events":    PROCESSED / "events.parquet",
        "reports":   PROCESSED / "reports.parquet",
        "questions": PROCESSED / "questions.parquet",
    }
    events.to_parquet(paths["events"], index=False)
    reports.to_parquet(paths["reports"], index=False)
    questions.to_parquet(paths["questions"], index=False)
    return paths


if __name__ == "__main__":
    paths = write_all()
    for name, p in paths.items():
        df = pd.read_parquet(p)
        print(f"wrote {len(df):,} {name} rows -> {p}")
