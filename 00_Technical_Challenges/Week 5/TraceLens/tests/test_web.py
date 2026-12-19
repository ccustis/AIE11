"""Offline regression and security tests for the TraceLENS web API."""

import asyncio
import json

from copy import deepcopy
from types import SimpleNamespace

import pytest

from fastapi.testclient import TestClient

from app import web


TEST_TOKEN = "synthetic-test-token-not-a-secret"

HEADERS = {
    "X-TraceLENS-Token": TEST_TOKEN,
}

REQUEST = {
    "case_id": "TL-009",
    "condition": "D",
}


@pytest.fixture
def harness(monkeypatch):

    monkeypatch.setenv(
        "TRACELENS_DEMO_ENABLE_LIVE", "0"
    )
    monkeypatch.setenv(
        "TRACELENS_DEMO_TOKEN", TEST_TOKEN
    )
    monkeypatch.setenv(
        "TRACELENS_DEMO_MAX_LIVE_RUNS", "1"
    )
    monkeypatch.setenv(
        "OPENAI_API_KEY", "synthetic-test-key"
    )

    monkeypatch.setattr(web, "live_runs", 0)
    monkeypatch.setattr(web, "live_lock", asyncio.Lock())
    monkeypatch.setattr(
        web, "get_retriever", lambda: object()
    )

    calls = []

    result = deepcopy(
        web.REPLAYS[("TL-009", "D")]
    )
    result["status"] = "validated"

    async def mock_investigation(**kwargs):
        calls.append(kwargs)
        return deepcopy(result)

    monkeypatch.setattr(
        web,
        "run_investigation",
        mock_investigation,
    )

    with TestClient(web.app) as client:

        yield SimpleNamespace(
            client=client,
            calls=calls,
            result=result,
        )


def stream_events(response):

    return [
        json.loads(line)
        for line in response.text.splitlines()
        if line.strip()
    ]


def enable_live(monkeypatch):

    monkeypatch.setenv(
        "TRACELENS_DEMO_ENABLE_LIVE", "1"
    )


def test_health_and_safe_default(harness):

    response = harness.client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["environment"] == "synthetic_demo"
    assert data["live_enabled"] is False
    assert data["human_review_required"] is True
    assert data["recorded_investigations"] == 8


def test_catalog_ground_truth_request_alignment(harness):

    response = harness.client.get("/api/cases")

    assert response.status_code == 200

    data = response.json()

    assert len(data["cases"]) == 4

    for case in data["cases"]:

        path = (
            web.ROOT
            / "evals"
            / "ground_truth"
            / f'{case["case_id"]}.json'
        )

        truth = json.loads(path.read_text())

        assert (
            case["live_question"]
            == truth["investigation_request"]
        )

    assert {
        item["id"] for item in data["conditions"]
    } == {"D", "E"}


@pytest.mark.parametrize("case_id", [
    "TL-001", "TL-009", "TL-037", "TL-039"
])
@pytest.mark.parametrize("condition", ["D", "E"])
def test_recorded_investigation(
    harness, case_id, condition
):

    response = harness.client.get(
        f"/api/recorded/{case_id}/{condition}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["case_id"] == case_id
    assert data["condition"] == condition
    assert data["execution"] == "recorded"
    assert data["response"] is not None
    assert harness.calls == []


def test_recorded_comparison(harness):

    response = harness.client.get(
        "/api/compare/TL-009"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["execution"] == "recorded"
    assert data["D"]["condition"] == "D"
    assert data["E"]["condition"] == "E"
    assert harness.calls == []


def test_live_disabled_by_default(harness):

    response = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=HEADERS,
    )

    assert response.status_code == 503
    assert harness.calls == []
    assert web.live_runs == 0


@pytest.mark.parametrize("headers", [
    {},
    {"X-TraceLENS-Token": "invalid-test-token"},
])
def test_live_rejects_unauthorized_requests(
    harness, monkeypatch, headers
):

    enable_live(monkeypatch)

    response = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=headers,
    )

    assert response.status_code == 403
    assert harness.calls == []
    assert web.live_runs == 0


@pytest.mark.parametrize("payload", [
    {"case_id": "TL-999", "condition": "D"},
    {"case_id": "TL-009", "condition": "A"},
    {
        "case_id": "TL-009",
        "condition": "D",
        "question": "Unapproved request",
    },
])
def test_live_rejects_invalid_scope(
    harness, monkeypatch, payload
):

    enable_live(monkeypatch)

    response = harness.client.post(
        "/api/live",
        json=payload,
        headers=HEADERS,
    )

    assert response.status_code == 422
    assert harness.calls == []
    assert web.live_runs == 0


def test_live_mocked_success(harness, monkeypatch):

    enable_live(monkeypatch)

    response = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=HEADERS,
    )

    assert response.status_code == 200

    events = stream_events(response)

    stages = [
        item["stage"] for item in events
        if item["event"] == "stage"
    ]

    assert stages == [
        "scope",
        "prepare",
        "investigate",
        "validate",
        "review",
    ]

    results = [
        item["result"] for item in events
        if item["event"] == "result"
    ]

    assert len(results) == 1
    assert results[0]["execution"] == "live"
    assert results[0]["status"] == "validated"

    assert len(harness.calls) == 1

    call = harness.calls[0]

    assert call["case_id"] == "TL-009"
    assert call["condition"] == "D"
    assert call["mode"] == "research"

    assert call["question"] == (
        web.CASES["TL-009"]["question"]
    )

    assert call["limits"].max_public_searches == 0


def test_live_budget_enforcement(harness, monkeypatch):

    enable_live(monkeypatch)

    first = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=HEADERS,
    )

    assert first.status_code == 200
    assert len(harness.calls) == 1

    second = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=HEADERS,
    )

    events = stream_events(second)

    assert any(
        item["event"] == "error"
        and "budget exhausted" in item["message"].lower()
        for item in events
    )

    assert not any(
        item["event"] == "result"
        for item in events
    )

    assert len(harness.calls) == 1
    assert web.live_runs == 1


def test_unvalidated_result_withheld(
    harness, monkeypatch
):

    enable_live(monkeypatch)

    harness.result["status"] = "failed"
    harness.result["response"] = None

    response = harness.client.post(
        "/api/live",
        json=REQUEST,
        headers=HEADERS,
    )

    events = stream_events(response)

    assert any(
        item["event"] == "error"
        for item in events
    )

    assert not any(
        item["event"] == "result"
        for item in events
    )


def test_evidence_inspection_scope(harness):

    response = harness.client.get(
        "/api/evidence/TL-009/D/AUTH-001"
    )

    assert response.status_code == 200
    assert response.json()["scope_verified"] is True

    for path in [
        "/api/evidence/TL-999/D/AUTH-001",
        "/api/evidence/TL-009/A/AUTH-001",
        "/api/evidence/TL-009/D/DOES-NOT-EXIST",
    ]:

        assert harness.client.get(
            path
        ).status_code == 404


def test_frontend_progress_function(harness):

    response = harness.client.get("/app.js")

    assert response.status_code == 200

    assert "function resetProgress()" in response.text
    assert "resetProgress();" in response.text

