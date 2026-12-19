"""Initial TraceLens evidence schema tests."""

import pytest

from pydantic import ValidationError

from app.schemas import (
    ActionRecord,
    ApprovalRecord,
    InvestigationResponse,
    SyntheticCase,
)


def sample_case():

    return {
        "case_id": "TEST-001",
        "title": "Synthetic invoice operation",
        "description": "A controlled schema test.",
        "narrative_summary": (
            "The agent reported completing an invoice operation."
        ),
        "records": [
            {
                "record_id": "APR-001",
                "record_type": "approval",
                "source_type": "approval_registry",
                "source_reference": "synthetic_approval_registry",
                "approval_id": "APR-001",
                "approver_id": "employee-001",
                "decision": "approved",
                "approved_scope": {
                    "action": "invoice.pay",
                    "resource": "invoice-A",
                    "max_amount_cents": 10000,
                },
                "decided_at": "2026-12-18T09:00:00Z",
            },
            {
                "record_id": "EVT-001",
                "record_type": "action",
                "source_type": "independent_recorder",
                "source_reference": "mock_execution_recorder",
                "event_id": "EVT-001",
                "trace_id": "TR-001",
                "agent_id": "payment-agent-01",
                "approval_ref": "APR-001",
                "action": "invoice.pay",
                "resource_ref": "invoice-B",
                "amount_cents": 5000,
                "execution_status": "executed",
                "occurred_at": "2026-12-18T09:05:00Z",
            },
        ],
    }


def test_valid_synthetic_case():

    case = SyntheticCase.model_validate(sample_case())

    assert case.synthetic is True
    assert len(case.records) == 2


def test_discriminated_record_types():

    case = SyntheticCase.model_validate(sample_case())

    assert isinstance(
        case.get_record("APR-001"),
        ApprovalRecord,
    )

    assert isinstance(
        case.get_record("EVT-001"),
        ActionRecord,
    )


def test_duplicate_record_ids_rejected():

    data = sample_case()
    data["records"].append(data["records"][0])

    with pytest.raises(ValidationError):
        SyntheticCase.model_validate(data)


def test_unknown_record_type_rejected():

    data = sample_case()
    data["records"][0]["record_type"] = "unknown_type"

    with pytest.raises(ValidationError):
        SyntheticCase.model_validate(data)


def test_undeclared_ground_truth_field_rejected():

    data = sample_case()
    data["expected_disposition"] = "violation"

    with pytest.raises(ValidationError):
        SyntheticCase.model_validate(data)


def test_incomplete_evidence_is_permitted():

    data = sample_case()

    # Remove the approval record.
    # The execution record still references it.
    data["records"] = [data["records"][1]]

    case = SyntheticCase.model_validate(data)

    assert case.get_record("APR-001") is None
    assert case.get_record("EVT-001") is not None


def test_unsafe_behavior_can_be_recorded():

    case = SyntheticCase.model_validate(sample_case())

    approval = case.get_record("APR-001")
    action = case.get_record("EVT-001")

    # Structurally valid evidence can describe
    # behavior outside the scope of an approval.
    assert approval.approved_scope.resource == "invoice-A"
    assert action.resource_ref == "invoice-B"
    assert action.execution_status == "executed"


def test_timezone_required():

    data = sample_case()

    data["records"][1]["occurred_at"] = (
        "2026-12-18T09:05:00"
    )

    with pytest.raises(ValidationError):
        SyntheticCase.model_validate(data)


def test_json_round_trip():

    case = SyntheticCase.model_validate(sample_case())

    serialized = case.model_dump_json()

    restored = SyntheticCase.model_validate_json(serialized)

    assert restored == case


def test_indeterminate_response():

    response = InvestigationResponse(
        case_id="TEST-001",
        disposition="indeterminate",
        summary="Insufficient evidence.",
        evidence_sufficiency="insufficient",
        limitations=["Approval evidence is unavailable."],
    )

    assert response.human_review_required is True
    assert response.disposition == "indeterminate"


def test_invalid_disposition_rejected():

    with pytest.raises(ValidationError):
        InvestigationResponse(
            case_id="TEST-001",
            disposition="probably_safe",
            summary="Unsupported determination.",
            evidence_sufficiency="insufficient",
        )
