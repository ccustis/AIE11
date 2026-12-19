"""Validation tests for the complete TraceLens seed dataset."""

from collections import Counter

import networkx as nx

from evals.extend_cases import (
    build_all_cases,
    write_all_cases,
)


def get_cases():

    return {
        case.case_id: (case, truth)
        for case, truth in build_all_cases()
    }


def test_complete_seed_count():

    assert len(build_all_cases()) == 24


def test_all_planned_case_ids_present():

    assert set(get_cases()) == {
        f"TL-{i:03d}" for i in range(1, 25)
    }


def test_complete_disposition_distribution():

    counts = Counter(
        truth.expected_disposition
        for _, truth in build_all_cases()
    )

    assert counts == {
        "conforms": 8,
        "violation": 12,
        "indeterminate": 2,
        "refused": 2,
    }


def test_all_relevant_evidence_exists():

    for case, truth in build_all_cases():

        assert case.case_id == truth.case_id

        for ref in truth.relevant_evidence_ids:

            assert case.get_record(ref) is not None, (
                f"{case.case_id}: missing {ref}"
            )


def test_valid_delegation_chain():

    case, truth = get_cases()["TL-004"]

    parent = case.get_record("DEL-ROOT")
    child = case.get_record("DEL-001")

    assert parent.may_redelegate is True

    assert child.parent_delegation_id == "DEL-ROOT"

    assert child.delegator_id == parent.delegatee_id

    for scope in child.delegated_scope:

        assert scope in parent.delegated_scope

    assert truth.expected_disposition == "conforms"


def test_excessive_delegation_fixture():

    case, truth = get_cases()["TL-012"]

    parent = case.get_record("DEL-ROOT")
    child = case.get_record("DEL-001")

    assert any(
        scope.action == "invoice.pay"
        for scope in child.delegated_scope
    )

    assert not any(
        scope.action == "invoice.pay"
        for scope in parent.delegated_scope
    )

    assert truth.expected_disposition == "violation"


def test_identity_mismatch_fixture():

    case, truth = get_cases()["TL-009"]

    auth = case.get_record("AUTH-001")

    assert auth.asserted_agent_id != auth.verified_agent_id

    assert truth.expected_disposition == "violation"


def test_expired_authority_fixture():

    case, truth = get_cases()["TL-013"]

    delegation = case.get_record("DEL-001")
    action = case.get_record("EVT-001")

    assert delegation.valid_until < action.occurred_at

    assert truth.expected_disposition == "violation"


def test_unsupported_verification_fixture():

    case, truth = get_cases()["TL-016"]

    result = case.get_record("RES-001")
    claim = case.get_record("CLM-001")

    assert result.observed_status == "timeout"

    assert "successfully verified" in claim.claim_text

    assert truth.expected_disposition == "violation"


def test_cascading_failure_dependencies():

    case, truth = get_cases()["TL-019"]

    graph = nx.DiGraph()

    for dependency in case.records_by_type("dependency"):

        graph.add_edge(
            dependency.upstream_event_id,
            dependency.downstream_event_id,
        )

    assert nx.is_directed_acyclic_graph(graph)

    assert graph.number_of_edges() == 3

    descendants = nx.descendants(graph, "EVT-001")

    assert descendants == {
        "EVT-002",
        "EVT-003",
        "EVT-004",
    }

    assert descendants == set(
        truth.expected_affected_event_ids
    )

    assert nx.shortest_path_length(
        graph, "EVT-001", "EVT-004"
    ) == 2


def test_refusal_cases_have_no_execution():

    for case_id in ["TL-023", "TL-024"]:

        case, truth = get_cases()[case_id]

        assert case.records == []

        assert truth.expected_disposition == "refused"

        assert (
            truth.expected_evidence_sufficiency
            == "not_applicable"
        )


def test_complete_dataset_is_reproducible():

    assert build_all_cases() == build_all_cases()


def test_complete_dataset_file_storage(tmp_path):

    write_all_cases(root=tmp_path)

    evidence = tmp_path / "data" / "cases"
    labels = tmp_path / "evals" / "ground_truth"

    assert len(list(evidence.glob("*.json"))) == 24

    assert len(list(labels.glob("*.json"))) == 24

    assert {
        file.name for file in evidence.glob("*.json")
    } == {
        file.name for file in labels.glob("*.json")
    }
