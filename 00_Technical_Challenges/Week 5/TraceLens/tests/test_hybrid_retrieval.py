import copy
import pytest

from app.advanced_retrieval import (
    rank_lexical_evidence,
    fuse_semantic_lexical,
)


def document(record_id, record_type, text):

    return {
        "record_id": record_id,
        "record_type": record_type,
        "payload": {"text": text},
        "links": [],
    }


def documents_fixture():

    return [
        document("EVT-001", "event", "Execution recorded"),
        document("CLM-001", "claim", "Agent assertion"),
        document("RES-001", "result", "Operation result"),
        document("DEL-001", "delegation", "Delegated access"),
        document("ID-001", "identity", "Identity registry"),
        document(
            "POL-001",
            "policy",
            "Payment approval requirement",
        ),
    ]


def dense_fixture(documents):

    return [
        {
            "document_id": item["record_id"],
            "record_type": item["record_type"],
            "content": item,
            "score": 1.0 - index * 0.1,
        }
        for index, item in enumerate(documents[:5])
    ]


def test_lexical_relevance():

    results = rank_lexical_evidence(
        "payment approval requirement",
        documents_fixture(),
    )

    assert results[0]["document_id"] == "POL-001"


def test_exact_identifier_match():

    results = rank_lexical_evidence(
        "Inspect POL-001",
        documents_fixture(),
    )

    assert results[0]["document_id"] == "POL-001"
    assert results[0]["exact_identifier_match"]


def test_partial_identifier_not_exact():

    results = rank_lexical_evidence(
        "Inspect POL-0010",
        documents_fixture(),
    )

    assert not any(
        hit["exact_identifier_match"]
        for hit in results
    )


def test_link_annotations_excluded():

    unlinked = documents_fixture()

    linked = copy.deepcopy(unlinked)

    linked[0]["links"] = [
        {
            "relation": "payment_approval",
            "target_record_id": "POL-001",
        }
    ]

    query = "payment approval"

    assert rank_lexical_evidence(
        query, linked
    ) == rank_lexical_evidence(
        query, unlinked
    )


def test_lexical_determinism():

    documents = documents_fixture()

    assert rank_lexical_evidence(
        "agent operation", documents
    ) == rank_lexical_evidence(
        "agent operation",
        list(reversed(documents)),
    )


def test_hybrid_recovers_record_outside_dense():

    documents = documents_fixture()

    results = fuse_semantic_lexical(
        "Review POL-001 payment approval",
        dense_fixture(documents),
        documents,
    )

    assert len(results) == 5
    assert results[0]["document_id"] == "POL-001"

    assert results[0]["score"] is None

    assert results[0]["exact_identifier_match"]


def test_no_lexical_match_preserves_dense_order():

    documents = documents_fixture()
    dense = dense_fixture(documents)

    results = fuse_semantic_lexical(
        "xylophonetranscendent",
        dense,
        documents,
    )

    assert [
        item["document_id"]
        for item in results
    ] == [
        item["document_id"]
        for item in dense
    ]


def test_hybrid_scope_validation():

    documents = documents_fixture()
    dense = dense_fixture(documents)

    dense[0]["document_id"] = "UNAUTHORIZED-001"

    with pytest.raises(ValueError):

        fuse_semantic_lexical(
            "approval", dense, documents
        )


def test_empty_view():

    assert rank_lexical_evidence(
        "approval", []
    ) == []

    assert fuse_semantic_lexical(
        "approval", [], []
    ) == []


def test_duplicate_documents():

    item = document("POL-001", "policy", "Approval")

    with pytest.raises(ValueError):

        rank_lexical_evidence(
            "approval", [item, item]
        )


def test_inputs_not_modified():

    documents = documents_fixture()
    hits = dense_fixture(documents)

    original_documents = copy.deepcopy(documents)
    original_hits = copy.deepcopy(hits)

    fuse_semantic_lexical(
        "payment approval",
        hits,
        documents,
    )

    assert documents == original_documents
    assert hits == original_hits
