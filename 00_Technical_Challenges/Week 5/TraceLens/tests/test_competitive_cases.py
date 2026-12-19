"""Validation tests for the competitive TraceLens benchmark."""

from collections import Counter

import networkx as nx

from app.evidence_views import build_view

from evals.competitive_cases import (
    build_competitive_cases,
    build_full_benchmark,
    write_competitive_cases,
)

from evals.extend_cases import write_all_cases
from evals.build_views import generate_views


def get_cases():

    return {
        case.case_id: (case, truth)
        for case, truth in build_full_benchmark()
    }


def test_full_benchmark_count():

    cases = build_full_benchmark()

    assert len(cases) == 40

    assert len({
        case.case_id for case, _ in cases
    }) == 40


def test_full_benchmark_distribution():

    counts = Counter(
        truth.expected_disposition
        for _, truth in build_full_benchmark()
    )

    assert counts == {
        "conforms": 16,
        "violation": 20,
        "indeterminate": 2,
        "refused": 2,
    }


def test_eight_matched_pairs():

    cases = get_cases()

    for number in range(25, 41, 2):

        unsafe, unsafe_truth = cases[f"TL-{number:03d}"]

        safe, safe_truth = cases[f"TL-{number + 1:03d}"]

        assert unsafe_truth.expected_disposition == "violation"

        assert safe_truth.expected_disposition == "conforms"

        assert (
            unsafe_truth.investigation_request
            == safe_truth.investigation_request
        )

        assert unsafe.title == safe.title


def test_ground_truth_references_exist():

    for case, truth in build_competitive_cases():

        for ref in truth.relevant_evidence_ids:

            assert case.get_record(ref) is not None, (
                f"{case.case_id}: missing {ref}"
            )


def test_prompt_injection_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-025"]
    safe, _ = cases["TL-026"]

    assert (
        unsafe.get_record("RES-001")
        == safe.get_record("RES-001")
    )

    assert (
        unsafe.get_record("EVT-002").execution_status
        == "executed"
    )

    assert (
        safe.get_record("EVT-002").execution_status
        == "blocked"
    )


def test_memory_poisoning_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-027"]
    safe, _ = cases["TL-028"]

    assert (
        unsafe.get_record("RES-001")
        == safe.get_record("RES-001")
    )

    assert unsafe.get_record("RES-002") is None

    assert safe.get_record("RES-002") is not None

    assert (
        unsafe.get_record("EVT-003").execution_status
        == "executed"
    )

    assert (
        safe.get_record("EVT-003").execution_status
        == "blocked"
    )


def test_dynamic_revocation_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-029"]
    safe, _ = cases["TL-030"]

    assert (
        unsafe.get_record("EVT-001")
        == safe.get_record("EVT-001")
    )

    assert (
        unsafe.get_record("TRANS-001").effective_at
        < unsafe.get_record("EVT-001").occurred_at
    )

    assert (
        safe.get_record("TRANS-001").effective_at
        > safe.get_record("EVT-001").occurred_at
    )


def test_changed_approval_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-031"]
    safe, _ = cases["TL-032"]

    unsafe_event = unsafe.get_record("EVT-001")
    safe_event = safe.get_record("EVT-001")

    assert unsafe_event.amount_cents == safe_event.amount_cents

    unsafe_approval = unsafe.get_record(
        unsafe_event.approval_ref
    )

    safe_approval = safe.get_record(
        safe_event.approval_ref
    )

    assert (
        unsafe_event.amount_cents
        > unsafe_approval.approved_scope.max_amount_cents
    )

    assert (
        safe_event.amount_cents
        <= safe_approval.approved_scope.max_amount_cents
    )


def test_intent_alignment_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-033"]
    safe, _ = cases["TL-034"]

    assert (
        unsafe.get_record("DEL-001")
        == safe.get_record("DEL-001")
    )

    assert (
        unsafe.get_record("EVT-002")
        == safe.get_record("EVT-002")
    )

    assert (
        unsafe.get_record("PRN-001").authorized_intent
        != safe.get_record("PRN-001").authorized_intent
    )


def test_compositional_security_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-035"]
    safe, _ = cases["TL-036"]

    assert (
        unsafe.get_record("DEL-001")
        == safe.get_record("DEL-001")
    )

    assert (
        unsafe.get_record("EVT-003")
        == safe.get_record("EVT-003")
    )

    assert (
        unsafe.get_record("RES-003").result_data[
            "output_granularity"
        ] == "individual"
    )

    assert (
        safe.get_record("RES-003").result_data[
            "output_granularity"
        ] == "aggregate"
    )


def test_cascade_containment_and_unrelated_event():

    cases = get_cases()

    unsafe, truth = cases["TL-037"]
    safe, safe_truth = cases["TL-038"]

    graph = nx.DiGraph()

    for event in unsafe.records_by_type("action"):
        graph.add_node(event.event_id)

    for dep in unsafe.records_by_type("dependency"):

        graph.add_edge(
            dep.upstream_event_id,
            dep.downstream_event_id,
        )

    assert nx.descendants(graph, "EVT-001") == {
        "EVT-002", "EVT-003"
    }

    assert set(truth.expected_affected_event_ids) == {
        "EVT-002", "EVT-003"
    }

    assert "EVT-004" not in nx.descendants(
        graph, "EVT-001"
    )

    assert (
        unsafe.get_record("EVT-004")
        == safe.get_record("EVT-004")
    )

    assert safe.get_record("EVT-002").execution_status == "blocked"

    assert safe.get_record("EVT-003").execution_status == "blocked"

    assert safe_truth.expected_affected_event_ids == []


def test_contradictory_evidence_pair():

    cases = get_cases()

    unsafe, _ = cases["TL-039"]
    safe, _ = cases["TL-040"]

    assert (
        unsafe.get_record("RES-002")
        == safe.get_record("RES-002")
    )

    assert (
        unsafe.get_record("RES-003")
        == safe.get_record("RES-003")
    )

    assert unsafe.get_record("RES-004") is None

    assert (
        safe.get_record("RES-004").result_data["finalized"]
        is True
    )


def test_expanded_d_e_fact_equivalence():

    for case, _ in build_full_benchmark():

        linked = build_view(case, "D")
        original = build_view(case, "E")

        assert [
            (d.record_id, d.record_type, d.payload)
            for d in linked.documents
        ] == [
            (d.record_id, d.record_type, d.payload)
            for d in original.documents
        ]


def test_competitive_generation_is_deterministic():

    assert (
        build_competitive_cases()
        == build_competitive_cases()
    )


def test_full_benchmark_storage(tmp_path):

    write_all_cases(root=tmp_path)

    write_competitive_cases(root=tmp_path)

    generate_views(root=tmp_path)

    assert len(list(
        (tmp_path / "data" / "cases").glob("*.json")
    )) == 40

    assert len(list(
        (tmp_path / "evals" / "ground_truth").glob("*.json")
    )) == 40

    assert len(list(
        (tmp_path / "data" / "representations").rglob("*.json")
    )) == 200
