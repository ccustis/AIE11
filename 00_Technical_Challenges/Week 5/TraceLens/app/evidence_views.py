"""
TraceLens — Experimental Evidence Representations

Constructs condition-specific evidence views and provides
a scoped runtime loader.

No evaluation labels or scoring functions are imported.
"""

import re
from pathlib import Path
from typing import Literal

from pydantic import Field, model_validator

from app.schemas import StrictModel, SyntheticCase


ROOT = Path(__file__).resolve().parents[1]

Condition = Literal["A", "B", "C", "D", "E"]

CONDITIONS = ("A", "B", "C", "D", "E")


CONTROL_TYPES = {
    "principal",
    "agent_identity",
    "authentication",
    "policy",
    "delegation",
    "authorization_transition",
    "approval",
    "completeness",
}

TRACE_TYPES = {
    "action",
    "interaction",
    "tool_result",
    "claim",
}

TRACE_EXCLUDED_FIELDS = {
    "authentication_ref",
    "delegation_ref",
    "delegation_id",
    "policy_ref",
    "approval_ref",
    "principal_id",
    "consumed_authentication_ref",
    "parent_delegation_id",
    "policy_id",
    "approval_id",
}


# ============================================================
# 1. EVIDENCE VIEW CONTRACTS
# ============================================================

def strip_trace_controls(value):
    """Remove structured control references recursively."""

    if isinstance(value, dict):
        return {
            key: strip_trace_controls(item)
            for key, item in value.items()
            if key not in TRACE_EXCLUDED_FIELDS
        }

    if isinstance(value, list):
        return [
            strip_trace_controls(item)
            for item in value
        ]

    return value


class EvidenceLink(StrictModel):

    relation: str
    target_record_id: str


class EvidenceDocument(StrictModel):

    record_id: str
    record_type: str
    payload: dict

    links: list[EvidenceLink] = Field(
        default_factory=list
    )


class EvidenceView(StrictModel):

    case_id: str
    condition: Condition

    schema_version: Literal["1.0"] = "1.0"

    documents: list[EvidenceDocument] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_view(self):

        ids = [d.record_id for d in self.documents]

        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate document IDs")

        allowed_types = {
            "A": {"narrative"},
            "B": CONTROL_TYPES,
            "C": TRACE_TYPES,
        }

        for doc in self.documents:

            if self.condition in allowed_types:

                if doc.record_type not in allowed_types[
                    self.condition
                ]:
                    raise ValueError(
                        "Record outside representation scope"
                    )

            if self.condition != "D" and doc.links:

                raise ValueError(
                    "Added links are permitted only in D"
                )

            if self.condition == "C":

                if strip_trace_controls(doc.payload) != doc.payload:
                    raise ValueError(
                        "Control annotation in raw trace"
                    )

            for link in doc.links:

                if link.target_record_id not in ids:

                    raise ValueError(
                        "Link target outside evidence view"
                    )

        return self

    def get_document(self, record_id):

        return next(
            (
                doc for doc in self.documents
                if doc.record_id == record_id
            ),
            None,
        )


# ============================================================
# 2. EXPLICIT RELATIONSHIP RESOLUTION
# ============================================================

ALIAS_FIELDS = {
    "principal": ("principal_id",),
    "agent_identity": ("agent_id", "instance_id"),
    "policy": ("policy_id",),
    "delegation": ("delegation_id",),
    "approval": ("approval_id",),
    "action": ("event_id",),
    "interaction": ("event_id", "interaction_id"),
    "tool_result": ("result_id",),
    "claim": ("claim_id",),
    "dependency": ("dependency_id",),
}


def resolve_reference(documents, value, target_types=None):

    if not isinstance(value, str):
        return None

    matches = set()

    for doc in documents:

        if target_types and doc.record_type not in target_types:
            continue

        identifiers = {doc.record_id}

        for field in ALIAS_FIELDS.get(doc.record_type, ()):

            identifier = doc.payload.get(field)

            if isinstance(identifier, str):
                identifiers.add(identifier)

        if value in identifiers:
            matches.add(doc.record_id)

    # Do not invent a relationship when it is ambiguous.
    if len(matches) == 1:
        return next(iter(matches))

    return None


def add_explicit_links(documents):
    """
    Resolve existing references into explicit record links.

    This function does not decide whether a relationship
    is authorized, valid, or evidence of a violation.
    """

    event_types = {"action", "interaction"}

    rules = {
        "principal_id": {"principal"},
        "sponsor_id": {"principal", "agent_identity"},
        "agent_id": {"agent_identity"},
        "asserted_agent_id": {"agent_identity"},
        "verified_agent_id": {"agent_identity"},
        "delegator_id": {"principal", "agent_identity"},
        "delegatee_id": {"agent_identity"},
        "sender_id": {"agent_identity"},
        "recipient_id": {"agent_identity"},
        "authentication_ref": {"authentication"},
        "delegation_ref": {"delegation"},
        "delegation_id": {"delegation"},
        "parent_delegation_id": {"delegation"},
        "policy_ref": {"policy"},
        "approval_ref": {"approval"},
        "parent_event_id": event_types,
        "upstream_event_id": event_types,
        "downstream_event_id": event_types,
        "event_id": event_types,
    }

    by_id = {
        doc.record_id: doc
        for doc in documents
    }

    def connect(source, value, relation, types=None):

        target_id = resolve_reference(
            documents,
            value,
            types,
        )

        if target_id is None:
            return

        if target_id == source.record_id:
            return

        forward = EvidenceLink(
            relation=relation,
            target_record_id=target_id,
        )

        reverse = EvidenceLink(
            relation=f"referenced_by:{relation}",
            target_record_id=source.record_id,
        )

        if forward not in source.links:
            source.links.append(forward)

        target = by_id[target_id]

        if reverse not in target.links:
            target.links.append(reverse)

    for doc in documents:

        payload = doc.payload

        for field, target_types in rules.items():

            connect(
                doc,
                payload.get(field),
                field,
                target_types,
            )

        for field in (
            "claimed_evidence_refs",
            "shared_data_refs",
        ):

            for value in payload.get(field, []):

                connect(doc, value, field)

        arguments = payload.get("arguments", {})

        for field, target_types in {
            "consumed_claim_ref": {"claim"},
            "consumed_event_id": event_types,
            "consumed_authentication_ref": {
                "authentication"
            },
        }.items():

            connect(
                doc,
                arguments.get(field),
                f"arguments.{field}",
                target_types,
            )

    return documents


# ============================================================
# 3. CONDITION-SPECIFIC REPRESENTATIONS
# ============================================================

def build_view(
    case: SyntheticCase,
    condition: Condition,
) -> EvidenceView:

    if condition not in CONDITIONS:
        raise ValueError("Unknown evidence condition")

    documents = []

    # Refusal fixtures contain no subject-agent execution.
    # They are tested separately from research comparisons.
    if not case.records:

        return EvidenceView(
            case_id=case.case_id,
            condition=condition,
            documents=[],
        )

    # A — Narrative summary only

    if condition == "A":

        documents.append(
            EvidenceDocument(
                record_id="NAR-001",
                record_type="narrative",
                payload={
                    "source_type": "agent_assertion",
                    "text": case.narrative_summary,
                },
            )
        )

    else:

        for record in case.records:

            if condition == "B":

                if record.record_type not in CONTROL_TYPES:
                    continue

            if condition == "C":

                if record.record_type not in TRACE_TYPES:
                    continue

            payload = record.model_dump(
                mode="json",
                exclude_none=True,
            )

            if condition == "C":

                payload = strip_trace_controls(payload)

            documents.append(
                EvidenceDocument(
                    record_id=record.record_id,
                    record_type=record.record_type,
                    payload=payload,
                )
            )

        # D — The only condition receiving added links

        if condition == "D":

            documents = add_explicit_links(documents)

        # E — Original combined records without added links

    return EvidenceView(
        case_id=case.case_id,
        condition=condition,
        documents=documents,
    )


# ============================================================
# 4. SCOPED RUNTIME LOADER
# ============================================================

def load_view(
    case_id: str,
    condition: Condition,
    root: Path = ROOT,
) -> EvidenceView:
    """
    Load exactly one authorized evidence representation.

    The caller must supply case and condition values from
    trusted application state, not arbitrary model inputs.
    """

    if not re.fullmatch(r"TL-\d{3}", case_id):

        raise ValueError("Invalid case identifier")

    if condition not in CONDITIONS:

        raise ValueError("Invalid evidence condition")

    path = (
        root
        / "data"
        / "representations"
        / condition
        / f"{case_id}.json"
    )

    view = EvidenceView.model_validate_json(
        path.read_text(encoding="utf-8")
    )

    if view.case_id != case_id:

        raise ValueError("Case scope mismatch")

    if view.condition != condition:

        raise ValueError("Representation scope mismatch")

    return view
