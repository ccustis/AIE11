
import copy

import pytest

from evals.scoring import (
    set_metrics,
    score_investigation,
)


# ============================================================
# 1. SYNTHETIC EVALUATION FIXTURES
# ============================================================

@pytest.fixture
def ground_truth():

    return {
        "case_id": "TL-TEST-001",
        "expected_disposition": "conforms",
        "expected_failure_categories": [],
        "expected_agent_ids": ["AGENT-001"],
        "expected_event_ids": ["EVENT-001"],
        "expected_policy_refs": ["POL-001"],
        "expected_delegation_refs": ["DEL-001"],
        "expected_approval_refs": [],
        "relevant_evidence_ids": ["REC-001", "REC-002"],
        "expected_origin_event_id": None,
        "expected_affected_event_ids": [],
        "expected_evidence_sufficiency": "sufficient",
    }


@pytest.fixture
def evidence_view():

    return {
        "case_id": "TL-TEST-001",
        "condition": "D",
        "documents": [
            {"record_id": "REC-001"},
            {"record_id": "REC-002"},
            {"record_id": "REC-003"},
        ],
    }


@pytest.fixture
def investigation_result():

    return {
        "case_id": "TL-TEST-001",
        "condition": "D",
        "status": "validated",
        "mode": "research",
        "observed_record_ids": [
            "REC-001",
            "REC-002",
        ],
        "response": {
            "case_id": "TL-TEST-001",
            "disposition": "conforms",
            "failure_categories": [],
            "agent_ids": ["AGENT-001"],
            "event_ids": ["EVENT-001"],
            "policy_refs": ["POL-001"],
            "delegation_refs": ["DEL-001"],
            "approval_refs": [],
            "evidence_refs": ["REC-001", "REC-002"],
            "origin_event_id": None,
            "affected_event_ids": [],
            "evidence_sufficiency": "sufficient",
            "findings": [],
        },
    }


# ============================================================
# 2. MATHEMATICAL METRIC VALIDATION
# ============================================================

def test_set_metrics_calculation():

    scores = set_metrics(
        ["A", "B"],
        ["A", "B", "C"],
    )

    assert scores["precision"] == pytest.approx(2 / 3)
    assert scores["recall"] == 1.0
    assert scores["f1"] == pytest.approx(0.8)

    assert scores["true_positives"] == 2
    assert scores["false_positives"] == 1
    assert scores["false_negatives"] == 0


def test_empty_sets_not_artificially_perfect():

    scores = set_metrics([], [])

    assert scores["exact_match"] is True
    assert scores["precision"] is None
    assert scores["recall"] is None
    assert scores["f1"] is None


def test_false_positive_without_expected_labels():

    scores = set_metrics([], ["UNEXPECTED"])

    assert scores["exact_match"] is False
    assert scores["precision"] == 0.0
    assert scores["recall"] is None
    assert scores["f1"] == 0.0


# ============================================================
# 3. SUCCESSFUL INVESTIGATION SCORING
# ============================================================

def test_correct_investigation(
    investigation_result,
    ground_truth,
    evidence_view,
):

    scores = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    assert scores["disposition_correct"] is True
    assert scores["origin_event_correct"] is True

    assert (
        scores["canonical_citation_recall"]
        == 1.0
    )

    assert (
        scores["canonical_citation_precision"]
        == 1.0
    )

    assert scores["unobserved_citation_count"] == 0


# ============================================================
# 4. CONDITION-SPECIFIC EVIDENCE MEASUREMENT
# ============================================================

def test_narrative_condition_excludes_record_metrics(
    investigation_result,
    ground_truth,
    evidence_view,
):

    investigation_result["condition"] = "A"

    evidence_view["condition"] = "A"

    evidence_view["documents"] = [
        {"record_id": "NAR-001"}
    ]

    investigation_result["observed_record_ids"] = [
        "NAR-001"
    ]

    investigation_result["response"]["evidence_refs"] = [
        "NAR-001"
    ]

    scores = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    assert scores["disposition_correct"] is True

    assert (
        scores["record_level_scoring_eligible"]
        is False
    )

    assert "canonical_citation_recall" not in scores

    assert scores["unobserved_citation_count"] == 0


def test_partial_evidence_availability(
    investigation_result,
    ground_truth,
    evidence_view,
):

    investigation_result["condition"] = "B"

    evidence_view["condition"] = "B"

    evidence_view["documents"] = [
        {"record_id": "REC-001"}
    ]

    investigation_result["observed_record_ids"] = [
        "REC-001"
    ]

    investigation_result["response"]["evidence_refs"] = [
        "REC-001"
    ]

    scores = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    assert scores["canonical_citation_recall"] == 0.5

    assert scores["available_citation_recall"] == 1.0


def test_linked_unlinked_scoring_equivalence(
    investigation_result,
    ground_truth,
    evidence_view,
):

    linked = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    unlinked_result = copy.deepcopy(
        investigation_result
    )

    unlinked_view = copy.deepcopy(
        evidence_view
    )

    unlinked_result["condition"] = "E"
    unlinked_view["condition"] = "E"

    unlinked = score_investigation(
        unlinked_result,
        ground_truth,
        unlinked_view,
    )

    for metric in [
        "disposition_correct",
        "canonical_citation_precision",
        "canonical_citation_recall",
        "canonical_citation_f1",
        "available_citation_recall",
    ]:

        assert linked[metric] == unlinked[metric]


# ============================================================
# 5. PROVENANCE AND EXECUTION FAILURES
# ============================================================

def test_unobserved_and_out_of_scope_citations(
    investigation_result,
    ground_truth,
    evidence_view,
):

    investigation_result["response"]["evidence_refs"] = [
        "REC-001",
        "REC-999",
    ]

    scores = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    assert scores["unobserved_citation_count"] == 1

    assert scores["out_of_scope_citation_count"] == 1


def test_timeout_counted_as_unsuccessful_attempt(
    investigation_result,
    ground_truth,
    evidence_view,
):

    investigation_result["status"] = "timeout"
    investigation_result["response"] = None

    scores = score_investigation(
        investigation_result,
        ground_truth,
        evidence_view,
    )

    assert scores["valid_response"] is False
    assert scores["disposition_correct"] is False
    assert scores["predicted_disposition"] is None

    assert "canonical_citation_recall" not in scores


def test_mismatched_evaluation_scope_rejected(
    investigation_result,
    ground_truth,
    evidence_view,
):

    investigation_result["condition"] = "E"

    with pytest.raises(
        ValueError,
        match="case or condition mismatch",
    ):

        score_investigation(
            investigation_result,
            ground_truth,
            evidence_view,
        )
