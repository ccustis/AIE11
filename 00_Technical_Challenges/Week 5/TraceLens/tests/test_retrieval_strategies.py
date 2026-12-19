import copy
import json

from pathlib import Path
from types import SimpleNamespace

import pytest

from app import retrieval

from app.retrieval_strategies import StrategyRetriever


class FakeDocument:

    def __init__(self, data):

        self.data = data

    def model_dump(self, mode="json"):

        return copy.deepcopy(self.data)


class FakeDenseRetriever:

    def __init__(self, documents):

        self.documents = documents

        self.root = Path("synthetic-runtime")

        self.search_calls = []

        self.closed = False

    def search_evidence(
        self, query, case_id, condition, k=5
    ):

        self.search_calls.append(
            (query, case_id, condition, k)
        )

        return [
            {
                "document_id": doc["record_id"],
                "record_type": doc["record_type"],
                "content": copy.deepcopy(doc),
                "score": 1.0 - n * 0.1,
            }
            for n, doc in enumerate(
                self.documents[:k]
            )
        ]

    def get_evidence(
        self, record_id, case_id, condition
    ):

        return {
            "record_id": record_id,
            "case_id": case_id,
            "condition": condition,
        }

    def search_knowledge(self, query, k=5):

        return {"query": query, "k": k}

    def collection_counts(self):

        return {"case_evidence": len(self.documents)}

    def close(self):

        self.closed = True


def make_documents(linked=True):

    documents = [
        {
            "record_id": record_id,
            "record_type": record_type,
            "payload": {"text": record_type},
        }
        for record_id, record_type in [
            ("EVT-001", "event"),
            ("CLM-001", "claim"),
            ("RES-001", "result"),
            ("DEL-001", "delegation"),
            ("ID-001", "identity"),
            ("POL-001", "policy"),
        ]
    ]

    if linked:

        documents[0]["links"] = [{
            "relation": "references",
            "target_record_id": "POL-001",
        }]

    return documents


def install_view(
    monkeypatch,
    dense,
    scope_override=None,
):

    def fake_load_view(
        case_id, condition, root
    ):

        assert root == dense.root

        return SimpleNamespace(
            case_id=scope_override or case_id,
            condition=condition,
            documents=[
                FakeDocument(doc)
                for doc in dense.documents
            ],
        )

    monkeypatch.setattr(
        retrieval, "load_view", fake_load_view
    )


def ids(hits):

    return [
        hit["document_id"]
        for hit in hits
    ]


def test_dense_passthrough(monkeypatch):

    dense = FakeDenseRetriever(
        make_documents()
    )

    def forbidden_loader(*args, **kwargs):

        raise AssertionError("Unexpected view loading")

    monkeypatch.setattr(
        retrieval, "load_view", forbidden_loader
    )

    adapter = StrategyRetriever(dense)

    expected = dense.search_evidence(
        "policy", "TL-001", "D"
    )

    actual = adapter.search_evidence(
        "policy", "TL-001", "D"
    )

    assert actual == expected


def test_relationship_strategy(monkeypatch):

    dense = FakeDenseRetriever(
        make_documents()
    )

    install_view(monkeypatch, dense)

    adapter = StrategyRetriever(
        dense, "dense_relationship"
    )

    hits = adapter.search_evidence(
        "policy", "TL-001", "D"
    )

    assert len(hits) == 5
    assert "POL-001" in ids(hits)

    assert len(dense.search_calls) == 1

    policy = next(
        hit for hit in hits
        if hit["document_id"] == "POL-001"
    )

    assert policy["score"] is None
    assert policy["link_provenance"]

    json.dumps(hits)


def test_unlinked_relationship_neutrality(
    monkeypatch,
):

    dense = FakeDenseRetriever(
        make_documents(linked=False)
    )

    install_view(monkeypatch, dense)

    adapter = StrategyRetriever(
        dense, "dense_relationship"
    )

    results = adapter.search_evidence(
        "policy", "TL-001", "E"
    )

    assert ids(results) == [
        doc["record_id"]
        for doc in dense.documents[:5]
    ]


def test_hybrid_strategy(monkeypatch):

    dense = FakeDenseRetriever(
        make_documents()
    )

    install_view(monkeypatch, dense)

    adapter = StrategyRetriever(
        dense, "hybrid"
    )

    hits = adapter.search_evidence(
        "POL-001", "TL-001", "D"
    )

    assert hits[0]["document_id"] == "POL-001"
    assert hits[0]["exact_identifier_match"]


def test_hybrid_relationship_neutrality(
    monkeypatch,
):

    dense = FakeDenseRetriever(
        make_documents(linked=False)
    )

    install_view(monkeypatch, dense)

    hybrid = StrategyRetriever(
        dense, "hybrid"
    )

    combined = StrategyRetriever(
        dense, "hybrid_relationship"
    )

    assert ids(hybrid.search_evidence(
        "policy", "TL-001", "E"
    )) == ids(combined.search_evidence(
        "policy", "TL-001", "E"
    ))


def test_reduced_budget(monkeypatch):

    dense = FakeDenseRetriever(
        make_documents()
    )

    install_view(monkeypatch, dense)

    adapter = StrategyRetriever(
        dense, "dense_relationship"
    )

    assert len(adapter.search_evidence(
        "policy", "TL-001", "D", k=2
    )) == 2


def test_wrong_scope_rejected(monkeypatch):

    dense = FakeDenseRetriever(
        make_documents()
    )

    install_view(
        monkeypatch,
        dense,
        scope_override="TL-OTHER",
    )

    adapter = StrategyRetriever(
        dense, "dense_relationship"
    )

    with pytest.raises(ValueError):

        adapter.search_evidence(
            "policy", "TL-001", "D"
        )


def test_empty_view(monkeypatch):

    dense = FakeDenseRetriever([])

    install_view(monkeypatch, dense)

    adapter = StrategyRetriever(
        dense, "dense_relationship"
    )

    assert adapter.search_evidence(
        "policy", "TL-001", "D"
    ) == []


def test_delegated_compatibility():

    dense = FakeDenseRetriever(
        make_documents()
    )

    adapter = StrategyRetriever(dense)

    assert adapter.root == dense.root

    assert adapter.get_evidence(
        "POL-001", "TL-001", "D"
    ) == {
        "record_id": "POL-001",
        "case_id": "TL-001",
        "condition": "D",
    }

    assert adapter.search_knowledge(
        "authorization", k=3
    ) == {
        "query": "authorization",
        "k": 3,
    }

    assert adapter.collection_counts() == (
        dense.collection_counts()
    )

    adapter.close()

    assert dense.closed


def test_unknown_strategy_rejected():

    with pytest.raises(ValueError):

        StrategyRetriever(
            FakeDenseRetriever([]),
            "not_a_strategy",
        )
