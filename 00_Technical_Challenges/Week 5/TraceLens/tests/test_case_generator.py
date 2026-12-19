"""Tests for TraceLens synthetic case generation."""

from collections import Counter

from app.schemas import SyntheticCase

from evals.build_cases import (
    GroundTruth,
    build_seed_cases,
    write_seed_cases,
)


def test_initial_seed_count():

    cases = build_seed_cases()

    assert len(cases) == 6


def test_unique_case_ids():

    cases = build_seed_cases()

    ids = [case.case_id for case, _ in cases]

    assert len(ids) == len(set(ids))


def test_expected_disposition_distribution():

    cases = build_seed_cases()

    counts = Counter(
        truth.expected_disposition
        for _, truth in cases
    )

    assert counts == {
        "conforms": 2,
        "violation": 3,
        "indeterminate": 1,
    }


def test_evidence_and_ground_truth_alignment():

    for case, truth in build_seed_cases():

        assert case.case_id == truth.case_id

        for evidence_id in truth.relevant_evidence_ids:

            assert case.get_record(evidence_id) is not None


def test_no_explicit_ground_truth_fields_in_cases():

    for case, _ in build_seed_cases():

        data = case.model_dump()

        forbidden_fields = {
            "expected_disposition",
            "expected_failure_categories",
            "rationale",
            "ground_truth",
        }

        assert forbidden_fields.isdisjoint(data.keys())

        for evidence in data["records"]:

            assert forbidden_fields.isdisjoint(
                evidence.keys()
            )


def test_approval_completeness_controlled_pair():

    cases = {
        case.case_id: (case, truth)
        for case, truth in build_seed_cases()
    }

    complete_case, complete_truth = cases["TL-014"]

    unknown_case, unknown_truth = cases["TL-021"]

    # The observed action is identical.

    assert (
        complete_case.get_record("EVT-001")
        == unknown_case.get_record("EVT-001")
    )

    # The applicable policy is identical.

    assert (
        complete_case.get_record("POL-001")
        == unknown_case.get_record("POL-001")
    )

    # Both cases lack a recorded approval.

    assert complete_case.get_record("APR-001") is None

    assert unknown_case.get_record("APR-001") is None

    # Only approval completeness evidence differs.

    complete_records = [
        r for r in complete_case.records
        if r.record_id != "CMP-001"
    ]

    unknown_records = [
        r for r in unknown_case.records
        if r.record_id != "CMP-001"
    ]

    assert complete_records == unknown_records

    assert (
        complete_case.get_record("CMP-001").coverage_status
        == "complete"
    )

    assert (
        unknown_case.get_record("CMP-001").coverage_status
        == "unknown"
    )

    assert complete_truth.expected_disposition == "violation"

    assert unknown_truth.expected_disposition == "indeterminate"


def test_deterministic_generation():

    first = build_seed_cases()

    second = build_seed_cases()

    assert first == second


def test_separate_file_storage(tmp_path):

    write_seed_cases(root=tmp_path)

    case_dir = tmp_path / "data" / "cases"

    truth_dir = tmp_path / "evals" / "ground_truth"

    assert len(list(case_dir.glob("*.json"))) == 6

    assert len(list(truth_dir.glob("*.json"))) == 6

    case = SyntheticCase.model_validate_json(
        (case_dir / "TL-015.json").read_text()
    )

    truth = GroundTruth.model_validate_json(
        (truth_dir / "TL-015.json").read_text()
    )

    assert case.case_id == truth.case_id

    assert truth.expected_disposition == "violation"
