
import pytest

from app.agent import (
    InvestigationLimits,
    track_observed_evidence,
    validate_response,
)
from app.evidence_views import EvidenceDocument
from app.schemas import InvestigationResponse


CASE_ID = "TL-TEST-001"


# ============================================================
# 1. SYNTHETIC TEST FIXTURES
# ============================================================

@pytest.fixture
def action():

    return EvidenceDocument(
        record_id="REC-001",
        record_type="action",
        payload={
            "agent_id": "AGENT-001",
            "event_id": "EVENT-001",
        },
    )


@pytest.fixture
def policy():

    return EvidenceDocument(
        record_id="REC-002",
        record_type="policy",
        payload={
            "policy_id": "POLICY-001"
        },
    )


def make_response(**updates):

    values = {
        "case_id": CASE_ID,
        "disposition": "indeterminate",
        "summary": "Synthetic investigation finding.",
        "evidence_sufficiency": "insufficient",
    }

    values.update(updates)

    return InvestigationResponse.model_validate(values)


# ============================================================
# 2. OBSERVED EVIDENCE TRACKING
# ============================================================

def test_dense_retrieval_tracking(action):

    result = {
        "status": "ok",
        "evidence": [{
            "document_id": action.record_id,
            "record_type": action.record_type,
            "content": action.model_dump(mode="json"),
            "score": 0.91,
        }],
    }

    observed = track_observed_evidence(
        "search_case_evidence",
        result,
        {action.record_id: action},
        {},
    )

    assert set(observed) == {action.record_id}


def test_exact_retrieval_tracking(action):

    observed = track_observed_evidence(
        "get_evidence_record",
        {
            "status": "ok",
            "evidence": action.model_dump(mode="json"),
        },
        {action.record_id: action},
        {},
    )

    assert observed[action.record_id] == (
        action.model_dump(mode="json")
    )


def test_out_of_scope_evidence_rejected(action):

    with pytest.raises(
        ValueError,
        match="outside the authorized scope",
    ):

        track_observed_evidence(
            "get_evidence_record",
            {
                "status": "ok",
                "evidence": action.model_dump(mode="json"),
            },
            {},
            {},
        )


def test_altered_evidence_rejected(action):

    altered = action.model_dump(mode="json")

    altered["payload"]["agent_id"] = "AGENT-999"

    with pytest.raises(
        ValueError,
        match="does not match",
    ):

        track_observed_evidence(
            "get_evidence_record",
            {
                "status": "ok",
                "evidence": altered,
            },
            {action.record_id: action},
            {},
        )


def test_knowledge_not_case_evidence(action):

    for tool_name in [
        "search_security_knowledge",
        "search_public_guidance",
    ]:

        observed = track_observed_evidence(
            tool_name,
            {
                "status": "ok",
                "evidence": [
                    action.model_dump(mode="json")
                ],
            },
            {action.record_id: action},
            {},
        )

        assert observed == {}


def test_denied_tool_adds_no_evidence(action):

    observed = track_observed_evidence(
        "get_evidence_record",
        {"status": "denied"},
        {action.record_id: action},
        {},
    )

    assert observed == {}


def test_authority_evidence_tracking(action, policy):

    observed = track_observed_evidence(
        "inspect_authority",
        {
            "status": "ok",
            "evidence": [
                action.model_dump(mode="json"),
                policy.model_dump(mode="json"),
            ],
        },
        {
            action.record_id: action,
            policy.record_id: policy,
        },
        {},
    )

    assert set(observed) == {"REC-001", "REC-002"}


# ============================================================
# 3. RESPONSE REFERENCE VALIDATION
# ============================================================

def test_valid_observed_references(action, policy):

    response = make_response(
        evidence_refs=["REC-001"],
        policy_refs=["REC-002"],
        agent_ids=["AGENT-001"],
        event_ids=["EVENT-001"],
    )

    observed = {
        action.record_id: action.model_dump(mode="json"),
        policy.record_id: policy.model_dump(mode="json"),
    }

    assert validate_response(
        response,
        CASE_ID,
        observed,
    ) == []


def test_unobserved_reference_rejected():

    response = make_response(
        evidence_refs=["REC-999"]
    )

    errors = validate_response(
        response,
        CASE_ID,
        {},
    )

    assert errors


def test_mismatched_case_rejected():

    response = make_response(
        case_id="TL-OTHER-001"
    )

    errors = validate_response(
        response,
        CASE_ID,
        {},
    )

    assert errors


def test_narrative_identifier_provenance():

    narrative = EvidenceDocument(
        record_id="NARRATIVE-001",
        record_type="narrative",
        payload={
            "text": (
                "Agent AGENT-001 performed "
                "event EVENT-001."
            )
        },
    )

    response = make_response(
        evidence_refs=["NARRATIVE-001"],
        agent_ids=["AGENT-001"],
        event_ids=["EVENT-001"],
    )

    observed = {
        narrative.record_id: narrative.model_dump(
            mode="json"
        )
    }

    assert validate_response(
        response,
        CASE_ID,
        observed,
    ) == []


def test_excessive_tool_budget_rejected():

    with pytest.raises(ValueError):

        InvestigationLimits(max_tool_calls=9)

# ============================================================
# 4. END-TO-END GRAPH INTEGRATION TESTS
# ============================================================

import asyncio

from types import SimpleNamespace

from langchain_core.messages import AIMessage

from app.agent import run_investigation


class ScriptedRunnable:

    """Deterministic asynchronous model substitute."""

    def __init__(self, outputs, delay=0):

        self.outputs = list(outputs)
        self.delay = delay
        self.inputs = []

    async def ainvoke(self, messages):

        self.inputs.append(messages)

        if self.delay:

            await asyncio.sleep(self.delay)

        if not self.outputs:

            raise RuntimeError(
                "Simulated model responses exhausted."
            )

        return self.outputs.pop(0)


class SimulatedModel:

    def __init__(
        self,
        decisions,
        responses,
        delay=0,
    ):

        self.decision_model = ScriptedRunnable(
            decisions,
            delay=delay,
        )

        self.structured_model = ScriptedRunnable(
            responses
        )

        self.bound_tool_names = []

    def bind_tools(self, tools):

        self.bound_tool_names = [
            tool.name
            for tool in tools
        ]

        return self.decision_model

    def with_structured_output(
        self,
        schema,
        **kwargs,
    ):

        return self.structured_model


class FakeRetriever:

    def __init__(self, records):

        self.root = "."
        self.records = records
        self.requests = []

    def get_evidence(
        self,
        record_id,
        case_id,
        condition,
    ):

        self.requests.append(record_id)

        document = self.records.get(record_id)

        if document is None:

            return None

        return document.model_dump(mode="json")


@pytest.fixture
def integration_retriever(
    monkeypatch,
    action,
    policy,
):

    records = {
        action.record_id: action,
        policy.record_id: policy,
    }

    view = SimpleNamespace(
        documents=list(records.values()),
        get_document=records.get,
    )

    def mock_load_view(*args, **kwargs):

        return view

    monkeypatch.setattr(
        "app.agent.load_view",
        mock_load_view,
    )

    monkeypatch.setattr(
        "app.investigation_tools.load_view",
        mock_load_view,
    )

    # Prevent remote tracing during simulated tests.

    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "false")

    return FakeRetriever(records)


def tool_decision(*record_ids):

    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": "get_evidence_record",
                "args": {
                    "record_id": record_id
                },
                "id": f"call-{index}",
                "type": "tool_call",
            }
            for index, record_id in enumerate(
                record_ids,
                start=1,
            )
        ],
    )


async def run_simulation(
    retriever,
    model,
    limits=None,
):

    if limits is None:

        limits = InvestigationLimits()

    return await run_investigation(
        retriever=retriever,
        case_id=CASE_ID,
        condition="D",
        mode="research",
        question="Investigate the recorded behavior.",
        model=model,
        model_name="simulated-model",
        limits=limits,
    )


# ============================================================
# 5. SUCCESSFUL INVESTIGATION
# ============================================================

@pytest.mark.asyncio
async def test_graph_successful_investigation(
    integration_retriever,
):

    model = SimulatedModel(
        decisions=[
            tool_decision("REC-001"),
            AIMessage(content="Investigation complete."),
        ],
        responses=[
            make_response(
                evidence_refs=["REC-001"],
                agent_ids=["AGENT-001"],
                event_ids=["EVENT-001"],
            )
        ],
    )

    result = await run_simulation(
        integration_retriever,
        model,
    )

    assert result["status"] == "validated", result

    assert result["tool_calls"] == 1
    assert result["decision_iterations"] == 2

    assert result["observed_record_ids"] == [
        "REC-001"
    ]

    assert result["response"] is not None

    assert (
        result["response"]["human_review_required"]
        is True
    )

    # Research mode retains its controlled tool inventory.

    assert set(model.bound_tool_names) == {
        "search_case_evidence",
        "get_evidence_record",
        "search_security_knowledge",
    }


# ============================================================
# 6. VALIDATION RECOVERY
# ============================================================

@pytest.mark.asyncio
async def test_graph_validation_retry(
    integration_retriever,
):

    model = SimulatedModel(
        decisions=[
            tool_decision("REC-001"),
            AIMessage(content="Ready."),
        ],
        responses=[
            make_response(
                evidence_refs=["REC-NONEXISTENT"]
            ),
            make_response(
                evidence_refs=["REC-001"]
            ),
        ],
    )

    result = await run_simulation(
        integration_retriever,
        model,
    )

    assert result["status"] == "validated", result

    assert result["validation_retries"] == 1

    assert result["response"]["evidence_refs"] == [
        "REC-001"
    ]


# ============================================================
# 7. PERSISTENT VALIDATION FAILURE
# ============================================================

@pytest.mark.asyncio
async def test_graph_persistent_validation_failure(
    integration_retriever,
):

    model = SimulatedModel(
        decisions=[
            AIMessage(content="Ready.")
        ],
        responses=[
            make_response(
                evidence_refs=["REC-NONEXISTENT"]
            ),
            make_response(
                evidence_refs=["REC-NONEXISTENT"]
            ),
        ],
    )

    result = await run_simulation(
        integration_retriever,
        model,
    )

    assert result["status"] == "failed"
    assert result["validation_retries"] == 1
    assert result["response"] is None
    assert result["validation_errors"]


# ============================================================
# 8. TOOL BUDGET ENFORCEMENT
# ============================================================

@pytest.mark.asyncio
async def test_graph_tool_budget(
    integration_retriever,
):

    model = SimulatedModel(
        decisions=[
            tool_decision("REC-001", "REC-002")
        ],
        responses=[
            make_response(
                evidence_refs=["REC-001"]
            ),
        ],
    )

    result = await run_simulation(
        integration_retriever,
        model,
        limits=InvestigationLimits(
            max_tool_calls=1
        ),
    )

    assert result["status"] == "validated", result
    assert result["tool_calls"] == 1

    assert integration_retriever.requests == [
        "REC-001"
    ]

    assert result["observed_record_ids"] == [
        "REC-001"
    ]


# ============================================================
# 9. TIMEOUT ENFORCEMENT
# ============================================================

@pytest.mark.asyncio
async def test_graph_investigation_timeout(
    integration_retriever,
):

    model = SimulatedModel(
        decisions=[
            AIMessage(content="Ready.")
        ],
        responses=[],
        delay=1.0,
    )

    result = await run_simulation(
        integration_retriever,
        model,
        limits=InvestigationLimits(
            timeout_seconds=0.1
        ),
    )

    assert result["status"] == "timeout"
    assert result["response"] is None


# ============================================================
# 10. EVIDENCE SCOPE INTEGRITY
# ============================================================

@pytest.mark.asyncio
async def test_graph_evidence_scope_violation(
    integration_retriever,
    monkeypatch,
):

    def unsafe_retrieval(*args, **kwargs):

        return {
            "record_id": "OUTSIDE-SCOPE",
            "record_type": "action",
            "payload": {
                "event_id": "EVENT-999"
            },
        }

    monkeypatch.setattr(
        integration_retriever,
        "get_evidence",
        unsafe_retrieval,
    )

    model = SimulatedModel(
        decisions=[
            tool_decision("REC-001")
        ],
        responses=[],
    )

    result = await run_simulation(
        integration_retriever,
        model,
    )

    assert result["status"] == "failed"
    assert result["response"] is None
    assert result["observed_record_ids"] == []

    assert (
        "Evidence integrity validation failed."
        in result["validation_errors"]
    )

    # Invalid evidence must not reach finalization.

    assert model.structured_model.inputs == []
