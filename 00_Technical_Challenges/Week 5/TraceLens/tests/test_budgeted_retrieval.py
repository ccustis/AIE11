import copy
import pytest

from app.advanced_retrieval import (
    select_budgeted_evidence,
)


def make_documents(link_targets=()):

    records = [
        ("EVT-001", "event"),
        ("CLM-001", "claim"),
        ("RES-001", "result"),
        ("DEL-001", "delegation"),
        ("PRN-001", "principal"),
        ("AUTH-001", "authentication"),
        ("POL-001", "policy"),
    ]

    documents = [
        {
            "record_id": record_id,
            "record_type": record_type,
            "payload": {},
            "links": [],
        }
        for record_id, record_type in records
    ]

    documents[0]["links"] = [
        {
            "relation": "references",
            "target_record_id": target,
        }
        for target in link_targets
    ]

    return documents


def make_dense_hits(documents):

    return [
        {
            "document_id": doc["record_id"],
            "record_type": doc["record_type"],
            "content": doc,
            "score": 1.0 - index * 0.1,
        }
        for index, doc in enumerate(documents[:5])
    ]


def ids(results):

    return [
        result["document_id"]
        for result in results
    ]


def test_equal_budget_relationship_expansion():

    documents = make_documents([
        "AUTH-001", "POL-001"
    ])

    hits = make_dense_hits(documents)

    results = select_budgeted_evidence(
        hits, documents
    )

    assert len(results) == 5

    assert ids(results) == [
        "EVT-001",
        "CLM-001",
        "RES-001",
        "AUTH-001",
        "POL-001",
    ]

    assert results[3]["retrieval_method"] == (
        "relationship_expansion"
    )

    assert results[3]["score"] is None

    assert results[3]["link_provenance"]


def test_unlinked_view_preserves_dense_order():

    documents = make_documents()
    hits = make_dense_hits(documents)

    results = select_budgeted_evidence(
        hits, documents
    )

    assert ids(results) == ids(hits)

    assert [
        item["score"]
        for item in results
    ] == [
        hit["score"]
        for hit in hits
    ]


def test_partial_expansion_dense_fallback():

    documents = make_documents(["POL-001"])

    results = select_budgeted_evidence(
        make_dense_hits(documents),
        documents,
    )

    assert ids(results) == [
        "EVT-001",
        "CLM-001",
        "RES-001",
        "POL-001",
        "DEL-001",
    ]

    assert results[-1]["retrieval_method"] == (
        "dense_fallback"
    )


def test_existing_dense_score_preserved():

    documents = make_documents(["DEL-001"])
    hits = make_dense_hits(documents)

    results = select_budgeted_evidence(
        hits, documents
    )

    assert len(ids(results)) == len(set(ids(results)))

    assert results[3]["score"] == hits[3]["score"]


def test_out_of_scope_dense_hit_rejected():

    documents = make_documents()
    hits = make_dense_hits(documents)

    hits[0]["document_id"] = "UNAUTHORIZED-001"

    with pytest.raises(ValueError):

        select_budgeted_evidence(
            hits, documents
        )


def test_duplicate_dense_hits_rejected():

    documents = make_documents()
    hits = make_dense_hits(documents)

    hits[1] = hits[0]

    with pytest.raises(ValueError):

        select_budgeted_evidence(
            hits, documents
        )


def test_incomplete_dense_ranking_rejected():

    documents = make_documents()

    with pytest.raises(ValueError):

        select_budgeted_evidence(
            make_dense_hits(documents)[:2],
            documents,
        )


def test_empty_view():

    assert select_budgeted_evidence(
        [], []
    ) == []


def test_small_view():

    documents = make_documents()[:2]

    results = select_budgeted_evidence(
        make_dense_hits(documents),
        documents,
    )

    assert len(results) == 2


def test_inputs_not_modified():

    documents = make_documents(["POL-001"])
    hits = make_dense_hits(documents)

    original_documents = copy.deepcopy(documents)
    original_hits = copy.deepcopy(hits)

    select_budgeted_evidence(
        hits, documents
    )

    assert documents == original_documents
    assert hits == original_hits


def test_invalid_budget_rejected():

    with pytest.raises(ValueError):

        select_budgeted_evidence(
            [], [], budget=2, seed_count=3
        )
