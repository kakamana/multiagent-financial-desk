from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_research_endpoint_shape():
    r = client.post("/research", json={"question": "Should we buy ACM?", "ticker": "ACM"})
    assert r.status_code in (200, 503)
    if r.status_code == 200:
        body = r.json()
        for key in ("analyst_view", "risk_view", "compliance_check", "final_call", "debate_trace", "audit_id"):
            assert key in body
        assert body["final_call"] in ("buy", "hold", "trim", "block")


def test_aggregate_block_overrides_buy():
    from multiagent_finance.serve import _aggregate

    views = {
        "analyst": {"view": "buy", "confidence": 0.9, "rationale": ""},
        "risk":    {"view": "ok",  "confidence": 0.5, "rationale": ""},
        "compliance": {"view": "block", "confidence": 0.9, "rationale": "veto"},
    }
    final, reason = _aggregate(views)
    assert final == "block"
    assert "veto" in reason.lower()
