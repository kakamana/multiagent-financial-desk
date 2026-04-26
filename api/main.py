"""FastAPI for the Multi-Agent Financial Research Desk.

Endpoints:
    GET  /health
    POST /research    - run analyst + risk + compliance with debate loop
"""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="Multi-Agent Financial Research Desk", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DISCLAIMER = (
    "This research output is a decision aid for portfolio teams. It is not "
    "investment advice. Always consult licensed professionals before trading."
)


class ResearchRequest(BaseModel):
    question: str = Field(min_length=4, max_length=400)
    ticker: str = Field(min_length=1, max_length=8)


class AgentView(BaseModel):
    role: str
    view: str
    confidence: float
    rationale: str
    sources: list[dict[str, Any]]


class DebateRound(BaseModel):
    round: int
    views: dict[str, dict[str, Any]]


class ResearchResponse(BaseModel):
    analyst_view: AgentView
    risk_view: AgentView
    compliance_check: AgentView
    final_call: str
    final_reason: str
    debate_trace: list[DebateRound]
    audit_id: str
    ticker: str
    question: str
    decision_aid_disclaimer: str = DISCLAIMER


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/research", response_model=ResearchResponse)
def research(req: ResearchRequest) -> ResearchResponse:
    try:
        from multiagent_finance.serve import research_call
        out = research_call(req.question, req.ticker.upper())
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail="Corpus not built. Run `python -m multiagent_finance.data` first.",
        ) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc))
    return ResearchResponse(**out)
