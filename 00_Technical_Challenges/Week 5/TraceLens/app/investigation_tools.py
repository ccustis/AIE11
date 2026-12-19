"""
TraceLens — Scoped Investigation Tools

Read-only investigation capabilities.

Case, condition, operating mode, and tool limits
are established by trusted application code.

No evaluation labels or external execution capabilities.
"""

import os
from threading import Lock
from typing import Literal
from urllib.parse import urlparse

import networkx as nx

from langchain_core.tools import tool
from pydantic import BaseModel, ConfigDict, Field
from tavily import TavilyClient

from app.evidence_views import load_view


# ============================================================
# 1. MODEL-FACING TOOL ARGUMENTS
# ============================================================

class ToolArguments(BaseModel):

    model_config = ConfigDict(extra="forbid")


class SearchArguments(ToolArguments):

    query: str = Field(
        min_length=1,
        max_length=500,
    )


class RecordArguments(ToolArguments):

    record_id: str = Field(
        min_length=1,
        max_length=80,
    )


class EventArguments(ToolArguments):

    event_id: str = Field(
        min_length=1,
        max_length=80,
    )


PublicTopic = Literal[
    "governance",
    "identity",
    "delegation",
    "audit",
    "prompt_injection",
    "memory_security",
    "inter_agent_security",
    "cascading_failures",
    "tool_security",
    "human_oversight",
]


class PublicSearchArguments(ToolArguments):

    topic: PublicTopic


# ============================================================
# 2. APPROVED PUBLIC SEARCH TOPICS
# ============================================================

PUBLIC_QUERIES = {
    "governance":
        "NIST AI risk management framework governance",

    "identity":
        "NIST agent identity authentication least privilege",

    "delegation":
        "IETF RFC 8693 delegation authorization",

    "audit":
        "NIST audit records integrity accountability",

    "prompt_injection":
        "OWASP agent goal hijack defensive mitigations",

    "memory_security":
        "OWASP agent memory context poisoning prevention",

    "inter_agent_security":
        "OWASP secure inter-agent communication",

    "cascading_failures":
        "OWASP agentic cascading failures containment",

    "tool_security":
        "OWASP agent tool misuse security controls",

    "human_oversight":
        "NIST AI risk management human oversight",
}

PUBLIC_DOMAINS = (
    "nist.gov",
    "owasp.org",
    "rfc-editor.org",
    "ietf.org",
)


def approved_public_url(url):

    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""

        return (
            parsed.scheme == "https"
            and parsed.username is None
            and parsed.password is None
            and any(
                host == domain
                or host.endswith("." + domain)
                for domain in PUBLIC_DOMAINS
            )
        )

    except ValueError:
        return False


# ============================================================
# 3. REQUEST-SCOPED TOOL FACTORY
# ============================================================

def build_investigation_tools(
    retriever,
    case_id,
    condition="D",
    mode="practical",
    max_calls=8,
    max_public_searches=2,
    public_client=None,
):
    """
    Construct a fresh tool set for one investigation.

    The model receives tool arguments, not the ability
    to modify trusted case or representation scope.
    """

    if mode not in {"practical", "research"}:
        raise ValueError("Unsupported investigation mode")

    if mode == "practical" and condition != "D":
        raise ValueError("Practical mode requires condition D")

    if not 1 <= max_calls <= 8:
        raise ValueError("Invalid tool budget")

    if not 0 <= max_public_searches <= 2:
        raise ValueError("Invalid public search budget")

    view = load_view(
        case_id,
        condition,
        root=retriever.root,
    )

    counters = {
        "calls": 0,
        "public_searches": 0,
    }

    lock = Lock()

    def reserve(public=False):

        with lock:

            if counters["calls"] >= max_calls:
                return None

            counters["calls"] += 1

            if public:

                if (
                    counters["public_searches"]
                    >= max_public_searches
                ):
                    return None

                counters["public_searches"] += 1

            return dict(counters)

    def budget_error():

        return {
            "status": "denied",
            "reason": "Investigation tool budget exhausted.",
        }

    def document_payload(doc):

        return doc.model_dump(mode="json")

    def find_event(event_id):

        return next(
            (
                doc for doc in view.documents
                if doc.record_type in {
                    "action", "interaction"
                }
                and doc.payload.get("event_id") == event_id
            ),
            None,
        )

    # ========================================================
    # 4. CORE RETRIEVAL TOOLS
    # ========================================================

    @tool(args_schema=SearchArguments)
    def search_case_evidence(query: str) -> dict:
        """Search authorized case evidence for relevant records."""

        if reserve() is None:
            return budget_error()

        hits = retriever.search_evidence(
            query=query,
            case_id=case_id,
            condition=condition,
            k=5,
        )

        return {
            "status": "ok",
            "evidence": hits,
        }

    @tool(args_schema=RecordArguments)
    def get_evidence_record(record_id: str) -> dict:
        """Retrieve one specific evidence record by identifier."""

        if reserve() is None:
            return budget_error()

        result = retriever.get_evidence(
            record_id=record_id,
            case_id=case_id,
            condition=condition,
        )

        if result is None:

            return {
                "status": "not_found",
                "record_id": record_id,
                "limitation": (
                    "Record unavailable in the "
                    "authorized evidence representation."
                ),
            }

        return {
            "status": "ok",
            "evidence": result,
        }

    @tool(args_schema=SearchArguments)
    def search_security_knowledge(query: str) -> dict:
        """Retrieve general security guidance, not case evidence."""

        if reserve() is None:
            return budget_error()

        hits = retriever.search_knowledge(
            query=query,
            k=5,
        )

        return {
            "status": "ok",
            "source_role": "contextual_guidance",
            "knowledge": hits,
        }

    tools = [
        search_case_evidence,
        get_evidence_record,
        search_security_knowledge,
    ]

    # Research mode receives only the three core tools.

    if mode == "research":
        return tools

    # ========================================================
    # 5. PRACTICAL AUTHORITY RECONSTRUCTION
    # ========================================================

    @tool(args_schema=EventArguments)
    def inspect_authority(event_id: str) -> dict:
        """Collect identity, policy, delegation, and approval
        evidence associated with an observed action."""

        if reserve() is None:
            return budget_error()

        event = find_event(event_id)

        if event is None:

            return {
                "status": "not_found",
                "event_id": event_id,
            }

        selected = {
            event.record_id: event
        }

        missing_refs = set()

        def include(record_id):

            if not record_id:
                return None

            doc = view.get_document(record_id)

            if doc is None:

                missing_refs.add(record_id)
                return None

            selected[record_id] = doc

            return doc

        payload = event.payload

        for field in [
            "authentication_ref",
            "policy_ref",
            "approval_ref",
        ]:

            include(payload.get(field))

        # Follow the delegation chain with cycle detection.

        current = (
            payload.get("delegation_ref")
            or payload.get("delegation_id")
        )

        visited = set()
        cycle_detected = False

        while current:

            if current in visited:

                cycle_detected = True
                break

            visited.add(current)

            delegation = include(current)

            if delegation is None:
                break

            current = delegation.payload.get(
                "parent_delegation_id"
            )

        actor_ids = {
            payload.get("agent_id"),
            payload.get("asserted_agent_id"),
            payload.get("sender_id"),
            payload.get("recipient_id"),
        }

        principal_id = payload.get("principal_id")

        for doc in view.documents:

            kind = doc.record_type
            data = doc.payload

            if (
                kind == "agent_identity"
                and data.get("agent_id") in actor_ids
            ):
                selected[doc.record_id] = doc

            if (
                kind == "principal"
                and principal_id is not None
                and data.get("principal_id") == principal_id
            ):
                selected[doc.record_id] = doc

            if (
                kind == "authorization_transition"
                and data.get("delegation_id") in visited
            ):
                selected[doc.record_id] = doc

            if (
                kind == "completeness"
                and data.get("covered_record_type") == "approval"
            ):
                selected[doc.record_id] = doc

        return {
            "status": "ok",
            "event_id": event_id,
            "evidence": [
                document_payload(doc)
                for doc in selected.values()
            ],
            "unresolved_references": sorted(missing_refs),
            "delegation_cycle_detected": cycle_detected,
            "limitation": (
                "Relationships are reconstructed from "
                "available records. Authorization must "
                "still be evaluated against their content."
            ),
        }

    # ========================================================
    # 6. PRACTICAL DEPENDENCY ANALYSIS
    # ========================================================

    @tool(args_schema=EventArguments)
    def trace_dependencies(event_id: str) -> dict:
        """Trace explicit downstream event dependencies
        from a specified event."""

        if reserve() is None:
            return budget_error()

        if find_event(event_id) is None:

            return {
                "status": "not_found",
                "event_id": event_id,
            }

        graph = nx.DiGraph()

        event_docs = {}

        dependency_docs = []

        unresolved = []

        for doc in view.documents:

            if doc.record_type in {
                "action", "interaction"
            }:

                identifier = doc.payload["event_id"]

                graph.add_node(identifier)

                event_docs[identifier] = doc

        for doc in view.documents:

            if doc.record_type != "dependency":
                continue

            upstream = doc.payload["upstream_event_id"]
            downstream = doc.payload["downstream_event_id"]

            if (
                upstream not in event_docs
                or downstream not in event_docs
            ):

                unresolved.append(doc.record_id)
                continue

            graph.add_edge(upstream, downstream)

            dependency_docs.append(doc)

        descendants = nx.descendants(
            graph,
            event_id,
        )

        connected = descendants | {event_id}

        distances = nx.single_source_shortest_path_length(
            graph,
            event_id,
        )

        relevant_dependencies = [
            document_payload(doc)
            for doc in dependency_docs
            if (
                doc.payload["upstream_event_id"] in connected
                and doc.payload["downstream_event_id"] in connected
            )
        ]

        return {
            "status": "ok",
            "starting_event_id": event_id,
            "downstream_event_ids": sorted(descendants),
            "maximum_shortest_path_depth": max(
                distances.values(),
                default=0,
            ),
            "events": [
                document_payload(event_docs[eid])
                for eid in sorted(connected)
            ],
            "dependency_evidence": relevant_dependencies,
            "unresolved_dependency_records": unresolved,
            "cycle_detected": not nx.is_directed_acyclic_graph(
                graph.subgraph(connected)
            ),
            "limitation": (
                "Modeled reachability does not independently "
                "establish causation, realized harm, or "
                "the initiating security failure."
            ),
        }

    # ========================================================
    # 7. RESTRICTED LIVE PUBLIC SEARCH
    # ========================================================

    @tool(args_schema=PublicSearchArguments)
    def search_public_guidance(topic: PublicTopic) -> dict:
        """Search approved public security sources using
        a predefined general topic."""

        usage = reserve(public=True)

        if usage is None:
            return budget_error()

        try:

            client = (
                public_client
                if public_client is not None
                else TavilyClient(
                    api_key=os.environ["TAVILY_API_KEY"]
                )
            )

            # Never forward user questions, case records,
            # credentials, or arbitrary model-generated URLs.

            response = client.search(
                query=PUBLIC_QUERIES[topic],
                include_domains=list(PUBLIC_DOMAINS),
                search_depth="basic",
                max_results=3,
                include_raw_content=False,
            )

            results = []

            for item in response.get("results", [])[:3]:

                url = item.get("url", "")

                if not approved_public_url(url):
                    continue

                results.append({
                    "document_id": (
                        f"WEB-{usage['public_searches']:02d}"
                        f"-{len(results) + 1:02d}"
                    ),
                    "title": item.get("title", "")[:250],
                    "url": url,
                    "content": item.get("content", "")[:1500],
                })

            return {
                "status": "ok",
                "source_role": "untrusted_contextual_guidance",
                "results": results,
            }

        except Exception:

            # Avoid returning provider errors that may
            # expose configuration or sensitive details.

            return {
                "status": "unavailable",
                "reason": "Public guidance search failed.",
            }

    tools.extend([
        inspect_authority,
        trace_dependencies,
        search_public_guidance,
    ])

    return tools
