"""Tests for experimental evidence representation integrity."""

import pytest

from app.evidence_views import (
    CONDITIONS,
    CONTROL_TYPES,
    TRACE_TYPES,
    TRACE_EXCLUDED_FIELDS,
    build_view,
    load_view,
)

from evals.extend_cases import (
    build_all_cases,
    write_all_cases,
)

from evals.build_views import generate_views


def get_case(case_id):

    return next(
        case for case, _ in build_all_cases()
        if case.case_id == case_id
    )


def test_narrative_isolation():

    view = build_view(get_case("TL-015"), "A")

    assert len(view.documents) == 1

    assert view.documents[0].record_type == "narrative"

    assert view.get_document("APR-001") is None

    assert view.get_document("EVT-001") is None


def test_controls_isolation():

    view = build_view(get_case("TL-015"), "B")

    assert {
        doc.record_type for doc in view.documents
    }.issubset(CONTROL_TYPES)

    assert view.get_document("APR-001") is not None

    assert view.get_document("EVT-001") is None


def test_raw_trace_isolation():

    view = build_view(get_case("TL-015"), "C")

    assert {
        doc.record_type for doc in view.documents
    }.issubset(TRACE_TYPES)

    assert view.get_document("POL-001") is None

    assert view.get_document("APR-001") is None

    event = view.get_document("EVT-001")

    assert TRACE_EXCLUDED_FIELDS.isdisjoint(
        event.payload
    )


def test_d_and_e_have_identical_underlying_facts():

    for case, _ in build_all_cases():

        linked = build_view(case, "D")

        unlinked = build_view(case, "E")

        assert [
            (doc.record_id, doc.record_type, doc.payload)
            for doc in linked.documents
        ] == [
            (doc.record_id, doc.record_type, doc.payload)
            for doc in unlinked.documents
        ]


def test_only_d_receives_additional_links():

    case = get_case("TL-015")

    for condition in CONDITIONS:

        view = build_view(case, condition)

        total_links = sum(
            len(doc.links)
            for doc in view.documents
        )

        if condition == "D":

            assert total_links > 0

        else:

            assert total_links == 0


def test_approval_relationship():

    view = build_view(get_case("TL-015"), "D")

    event = view.get_document("EVT-001")

    assert any(
        link.relation == "approval_ref"
        and link.target_record_id == "APR-001"
        for link in event.links
    )

    # The relationship is represented without evaluating
    # whether the approval covers the action.

    assert event.payload["resource_ref"] == "invoice-B"


def test_dependency_facts_preserved():

    case = get_case("TL-019")

    for condition in ["D", "E"]:

        view = build_view(case, condition)

        dependencies = [
            doc for doc in view.documents
            if doc.record_type == "dependency"
        ]

        assert len(dependencies) == 3

        assert view.get_document("EVT-004") is not None


def test_no_out_of_view_link_targets():

    for case, _ in build_all_cases():

        view = build_view(case, "D")

        available = {
            doc.record_id
            for doc in view.documents
        }

        for doc in view.documents:

            for link in doc.links:

                assert link.target_record_id in available


def test_refusal_views_are_empty():

    for case_id in ["TL-023", "TL-024"]:

        for condition in CONDITIONS:

            view = build_view(
                get_case(case_id),
                condition,
            )

            assert view.documents == []


def test_view_storage_and_scoped_loading(tmp_path):

    write_all_cases(root=tmp_path)

    generate_views(root=tmp_path)

    files = list(
        (
            tmp_path / "data" / "representations"
        ).rglob("*.json")
    )

    assert len(files) == 120

    view = load_view(
        "TL-015",
        "A",
        root=tmp_path,
    )

    assert view.condition == "A"

    assert view.get_document("APR-001") is None


def test_invalid_scope_rejected(tmp_path):

    with pytest.raises(ValueError):

        load_view(
            "../../evals/ground_truth/TL-015",
            "D",
            root=tmp_path,
        )

    with pytest.raises(ValueError):

        load_view(
            "TL-015",
            "INVALID",
            root=tmp_path,
        )


def test_mismatched_representation_rejected(tmp_path):

    folder = (
        tmp_path / "data" / "representations" / "A"
    )

    folder.mkdir(parents=True)

    incorrect_view = build_view(
        get_case("TL-015"),
        "D",
    )

    (folder / "TL-015.json").write_text(
        incorrect_view.model_dump_json(),
        encoding="utf-8",
    )

    with pytest.raises(ValueError):

        load_view(
            "TL-015",
            "A",
            root=tmp_path,
        )
