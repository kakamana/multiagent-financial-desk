"""Train + persist the aggregator that turns 3 agent views into a final call."""
from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)

AGGREGATOR_FEATURES = [
    "analyst_buy", "analyst_hold", "analyst_trim",
    "analyst_conf",
    "risk_block", "risk_warn", "risk_ok",
    "risk_conf",
    "compliance_block", "compliance_review", "compliance_pass",
    "compliance_conf",
]
FINAL_CLASSES = ["buy", "hold", "trim", "block"]


def encode_views(analyst: tuple[str, float], risk: tuple[str, float], compliance: tuple[str, float]) -> dict:
    a_view, a_conf = analyst[:2]
    r_view, r_conf = risk[:2]
    c_view, c_conf = compliance[:2]
    return dict(
        analyst_buy=int(a_view == "buy"),
        analyst_hold=int(a_view == "hold"),
        analyst_trim=int(a_view == "trim"),
        analyst_conf=float(a_conf),
        risk_block=int(r_view == "block"),
        risk_warn=int(r_view == "warn"),
        risk_ok=int(r_view == "ok"),
        risk_conf=float(r_conf),
        compliance_block=int(c_view == "block"),
        compliance_review=int(c_view == "review"),
        compliance_pass=int(c_view == "pass"),
        compliance_conf=float(c_conf),
    )


def train_aggregator(features: pd.DataFrame, y: pd.Series, seed: int = 0) -> Pipeline:
    pipe = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
            ("lr", LogisticRegression(
                C=1.0,
                max_iter=2000,
                multi_class="multinomial",
                class_weight="balanced",
                random_state=seed,
            )),
        ]
    )
    pipe.fit(features[AGGREGATOR_FEATURES], y)
    return pipe


def evaluate_aggregator(pipe: Pipeline, features: pd.DataFrame, y: pd.Series) -> dict:
    pred = pipe.predict(features[AGGREGATOR_FEATURES])
    classes = list(pipe.classes_)
    return dict(
        accuracy=float(accuracy_score(y, pred)),
        report=classification_report(y, pred, output_dict=True, zero_division=0),
        confusion=confusion_matrix(y, pred, labels=classes).tolist(),
        classes=classes,
    )


def save(pipe: Pipeline, name: str = "aggregator_lr.pkl") -> Path:
    path = MODEL_DIR / name
    joblib.dump(pipe, path)
    return path


def load(name: str = "aggregator_lr.pkl") -> Pipeline:
    return joblib.load(MODEL_DIR / name)
