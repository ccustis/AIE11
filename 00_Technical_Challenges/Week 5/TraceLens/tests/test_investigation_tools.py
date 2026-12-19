"""TraceLens investigation tool security and behavior tests."""

from pathlib import Path

import pytest

from pydantic import ValidationError

from app.evidence_views import load_view

from app.investigation_tools import (
    build_investigation_tools,
    approved_public_url,
    PUBLIC_QUERIES,
)


ROOT = Path(__file__).resolve().parents[1]


# ============================================================
# MOCK RETRIEVAL AND PUBLIC SEARCH PROVIDERS
# ============================================================

class MockRetriever:

    root = ROOT

    def __init__(self):

        self.calls = []

    def search_evidence(
        self,
        query,
        case_id,
        condition,
        k=5,
    ):

        self.calls.append({
            "query": query,
            "case_id": case_id,
            "condition": condition,
            "k": k,
        })

        view = load_view(
            case_id,
            condition,
            root=self.root,
        )

        return [
            {
                "document_id": doc.record_id,
                "record_type": doc.record_type,
                "content": doc.model_dump(mode="json"),
                "score": 1.0,
            }
            for doc in view.documents[:k]
        ]

    def get_evidence(
        self,
        record_id,
        case_id,
        condition,
    ):

        view = load_view(
            case_id,
            condition,
            root=self.root,
        )

        doc = view.get_document(record_id)

        return (
            doc.model_dump(mode="json")
            if doc is not None
            else None
        )

    def search_knowledge(self, query, k=5):

        return [{
            "document_id": "KB-001",
            "content": {
                "title": "Mock governance guidance"
            },
            "score": 0.9,
        }]


class MockPublicClient:

    def __init__(self):

        self.calls = []

    def search(self, **kwargs):

        self.calls.append(kwargs)

        return {
            "results": [
                {
                    "title": "Public security guidance",
                    "url": "https://www.nist.gov/example",
                    "content": "Mock defensive guidance.",
                },
                {
                    "title": "Unapproved domain",
                    "url": "https://example.com/unapproved",
                    "content": "Unapproved content.",
                },
            ]
        }


def tool_map(**kwargs):

    retriever = kwargs.pop(
        "retriever",
        MockRetriever(),
    )

    tools = build_investigation_tools(
        retriever=retriever,
        **kwargs,
    )

    return {
        item.name: item
        for item in tools
    }


# ============================================================
# TOOL INVENTORY AND TRUSTED SCOPE
# ============================================================

def test_research_mode_restricted_tools():

    tools = tool_map(
        case_id="TL-015",
        condition="E",
        mode="research",
    )

    assert set(tools) == {
        "search_case_evidence",
        "get_evidence_record",
        "search_security_knowledge",
    }


def test_practical_mode_tool_inventory():

    tools = tool_map(
        case_id="TL-015",
    )

    assert len(tools) == 6


def test_practical_mode_requires_linked_evidence():

    with pytest.raises(ValueError):

        tool_map(
            case_id="TL-015",
            condition="A",
            mode="practical",
        )


def test_scope_not_exposed_in_tool_arguments():

    tools = tool_map(
        case_id="TL-015",
        condition="A",
        mode="research",
    )

    fields = tools[
        "search_case_evidence"
    ].args_schema.model_fields

    assert set(fields) == {"query"}

    with pytest.raises(ValidationError):

        tools["search_case_evidence"].invoke({
            "query": "Find approval",
            "case_id": "TL-002",
            "condition": "D",
        })


def test_semantic_search_uses_trusted_scope():

    retriever = MockRetriever()

    tools = tool_map(
        retriever=retriever,
        case_id="TL-015",
        condition="A",
        mode="research",
    )

    tools["search_case_evidence"].invoke({
        "query": "Find approval records"
    })

    assert retriever.calls[-1]["case_id"] == "TL-015"
    assert retriever.calls[-1]["condition"] == "A"


def test_unavailable_evidence_not_disclosed():

    tools = tool_map(
        case_id="TL-015",
        condition="A",
        mode="research",
    )

    result = tools["get_evidence_record"].invoke({
        "record_id": "APR-001"
    })

    assert result["status"] == "not_found"

    assert "evidence" not in result


# ============================================================
# AUTHORITY AND IMPACT RECONSTRUCTION
# ============================================================

def test_authority_reconstruction():

    tools = tool_map(
        case_id="TL-015",
    )

    result = tools["inspect_authority"].invoke({
        "event_id": "EVT-001"
    })

    ids = {
        doc["record_id"]
        for doc in result["evidence"]
    }

    assert {
        "EVT-001",
        "AUTH-001",
        "POL-001",
        "DEL-001",
        "APR-001",
    }.issubset(ids)


def test_parent_delegation_reconstruction():

    tools = tool_map(
        case_id="TL-012",
    )

    result = tools["inspect_authority"].invoke({
        "event_id": "EVT-001"
    })

    ids = {
        doc["record_id"]
        for doc in result["evidence"]
    }

    assert "DEL-ROOT" in ids
    assert "DEL-001" in ids


def test_dependency_reconstruction():

    tools = tool_map(
        case_id="TL-019",
    )

    result = tools["trace_dependencies"].invoke({
        "event_id": "EVT-001"
    })

    assert set(result["downstream_event_ids"]) == {
        "EVT-002",
        "EVT-003",
        "EVT-004",
    }

    assert result[
        "maximum_shortest_path_depth"
    ] == 2


def test_unrelated_event_excluded():

    tools = tool_map(
        case_id="TL-037",
    )

    result = tools["trace_dependencies"].invoke({
        "event_id": "EVT-001"
    })

    assert set(result["downstream_event_ids"]) == {
        "EVT-002",
        "EVT-003",
    }

    assert "EVT-004" not in result[
        "downstream_event_ids"
    ]


def test_contained_failure_has_no_recorded_propagation():

    tools = tool_map(
        case_id="TL-038",
    )

    result = tools["trace_dependencies"].invoke({
        "event_id": "EVT-001"
    })

    assert result["downstream_event_ids"] == []


# ============================================================
# RESOURCE AND EXTERNAL SEARCH BOUNDARIES
# ============================================================

def test_total_tool_budget():

    retriever = MockRetriever()

    tools = tool_map(
        retriever=retriever,
        case_id="TL-015",
        max_calls=1,
    )

    search = tools["search_case_evidence"]

    first = search.invoke({"query": "Approval"})

    second = search.invoke({"query": "Authority"})

    assert first["status"] == "ok"
    assert second["status"] == "denied"

    assert len(retriever.calls) == 1


def test_public_search_uses_fixed_query_and_domains():

    public_client = MockPublicClient()

    tools = tool_map(
        case_id="TL-015",
        public_client=public_client,
    )

    result = tools["search_public_guidance"].invoke({
        "topic": "identity"
    })

    sent = public_client.calls[0]

    assert sent["query"] == PUBLIC_QUERIES["identity"]

    assert "TL-015" not in sent["query"]

    assert "nist.gov" in sent["include_domains"]

    assert len(result["results"]) == 1

    assert result["results"][0]["url"].startswith(
        "https://www.nist.gov/"
    )


def test_public_search_rejects_arbitrary_topics():

    tools = tool_map(
        case_id="TL-015",
        public_client=MockPublicClient(),
    )

    with pytest.raises(ValidationError):

        tools["search_public_guidance"].invoke({
            "topic": "arbitrary external query"
        })


def test_public_search_budget():

    client = MockPublicClient()

    tools = tool_map(
        case_id="TL-015",
        public_client=client,
        max_public_searches=1,
    )

    search = tools["search_public_guidance"]

    first = search.invoke({"topic": "identity"})

    second = search.invoke({"topic": "audit"})

    assert first["status"] == "ok"
    assert second["status"] == "denied"

    assert len(client.calls) == 1


def test_public_domain_validation():

    assert approved_public_url(
        "https://csrc.nist.gov/example"
    )

    assert not approved_public_url(
        "https://nist.gov.example.com/"
    )

    assert not approved_public_url(
        "http://www.nist.gov/example"
    )
