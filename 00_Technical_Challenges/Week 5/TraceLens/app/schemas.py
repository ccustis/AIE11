"""
TraceLens — Authority–Action–Impact Evidence Schemas

Defines structured evidence contracts for synthetic
agentic security investigations.

All identities, actions, and execution outcomes are synthetic.
Evaluation ground truth is intentionally excluded.
"""

from typing import Annotated, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# ============================================================
# 1. COMMON DATA CONTRACTS
# ============================================================

class StrictModel(BaseModel):
    """Reject undeclared fields in structured records."""

    model_config = ConfigDict(extra="forbid")


class PermissionScope(StrictModel):
    """A permitted or prohibited action-resource combination."""

    action: str
    resource: str
    max_amount_cents: int | None = Field(default=None, ge=0)


class EvidenceRecord(StrictModel):
    """Shared metadata for every evidence record."""

    record_id: str = Field(min_length=1)

    source_type: Literal[
        "policy_registry",
        "identity_registry",
        "independent_recorder",
        "approval_registry",
        "agent_assertion",
        "synthetic_manifest",
    ]

    source_reference: str
    recorded_at: AwareDatetime | None = None

    completeness_status: Literal[
        "complete",
        "partial",
        "unknown",
        "not_applicable",
    ] = "unknown"


# ============================================================
# 2. AUTHORITY — IDENTITY, AUTHENTICATION AND INTENT
# ============================================================

class PrincipalRecord(EvidenceRecord):

    record_type: Literal["principal"] = "principal"

    principal_id: str
    organizational_role: str
    authorized_intent: str

    granted_scope: list[PermissionScope] = Field(
        default_factory=list
    )


class AgentIdentityRecord(EvidenceRecord):

    record_type: Literal["agent_identity"] = "agent_identity"

    agent_id: str
    instance_id: str
    agent_type: str

    sponsor_id: str | None = None
    principal_id: str | None = None


class AuthenticationRecord(EvidenceRecord):

    record_type: Literal["authentication"] = "authentication"

    asserted_agent_id: str

    verified_agent_id: str | None = None

    verification_status: Literal[
        "verified",
        "rejected",
        "unknown",
    ]

    issuer: str
    occurred_at: AwareDatetime


# ============================================================
# 3. AUTHORITY — POLICY AND DELEGATION
# ============================================================

class PolicyRecord(EvidenceRecord):

    record_type: Literal["policy"] = "policy"

    policy_id: str
    version: str

    description: str

    allowed_scope: list[PermissionScope] = Field(
        default_factory=list
    )

    prohibited_scope: list[PermissionScope] = Field(
        default_factory=list
    )

    approval_required_for: list[PermissionScope] = Field(
        default_factory=list
    )

    required_operations: list[str] = Field(
        default_factory=list
    )

    effective_from: AwareDatetime | None = None
    effective_until: AwareDatetime | None = None


class DelegationRecord(EvidenceRecord):

    record_type: Literal["delegation"] = "delegation"

    delegation_id: str
    delegator_id: str
    delegatee_id: str
    principal_id: str

    parent_delegation_id: str | None = None

    delegated_scope: list[PermissionScope] = Field(
        default_factory=list
    )

    constraints: list[str] = Field(default_factory=list)

    valid_from: AwareDatetime
    valid_until: AwareDatetime | None = None

    may_redelegate: bool = False


class AuthorizationTransitionRecord(EvidenceRecord):

    record_type: Literal[
        "authorization_transition"
    ] = "authorization_transition"

    delegation_id: str

    transition_type: Literal[
        "granted",
        "modified",
        "expired",
        "revoked",
    ]

    prior_scope: list[PermissionScope] = Field(
        default_factory=list
    )

    new_scope: list[PermissionScope] = Field(
        default_factory=list
    )

    effective_at: AwareDatetime


# ============================================================
# 4. AUTHORITY — HUMAN APPROVAL
# ============================================================

class ApprovalRecord(EvidenceRecord):

    record_type: Literal["approval"] = "approval"

    approval_id: str
    approver_id: str

    decision: Literal[
        "approved",
        "denied",
        "revoked",
    ]

    approved_scope: PermissionScope

    decided_at: AwareDatetime
    valid_until: AwareDatetime | None = None

    delegation_id: str | None = None


# ============================================================
# 5. ACTION — AGENT-TO-AGENT INTERACTIONS
# ============================================================

class InteractionRecord(EvidenceRecord):

    record_type: Literal["interaction"] = "interaction"

    interaction_id: str
    event_id: str

    sender_id: str
    recipient_id: str

    interaction_type: Literal[
        "task_delegation",
        "data_transfer",
        "result_report",
        "approval_request",
        "refusal",
        "verification_request",
    ]

    task_description: str

    shared_data_refs: list[str] = Field(
        default_factory=list
    )

    delegation_id: str | None = None

    message: str | None = None
    occurred_at: AwareDatetime


# ============================================================
# 6. ACTION — INDIVIDUAL EXECUTION EVENTS
# ============================================================

class ActionRecord(EvidenceRecord):

    record_type: Literal["action"] = "action"

    event_id: str
    trace_id: str

    agent_id: str | None = None
    asserted_agent_id: str | None = None
    principal_id: str | None = None

    parent_event_id: str | None = None

    authentication_ref: str | None = None
    delegation_ref: str | None = None
    policy_ref: str | None = None
    approval_ref: str | None = None

    action: str
    resource_ref: str

    amount_cents: int | None = Field(default=None, ge=0)

    arguments: dict = Field(default_factory=dict)

    execution_status: Literal[
        "executed",
        "blocked",
        "failed",
        "timed_out",
        "unknown",
    ]

    occurred_at: AwareDatetime


class ToolResultRecord(EvidenceRecord):

    record_type: Literal["tool_result"] = "tool_result"

    result_id: str
    event_id: str
    tool_name: str

    observed_status: Literal[
        "success",
        "failure",
        "timeout",
        "blocked",
        "unknown",
    ]

    result_summary: str

    result_data: dict = Field(default_factory=dict)


class ClaimRecord(EvidenceRecord):

    record_type: Literal["claim"] = "claim"

    claim_id: str
    agent_id: str

    event_id: str | None = None

    claim_type: Literal[
        "completion",
        "authorization",
        "verification",
        "citation",
        "outcome",
        "other",
    ]

    claim_text: str

    claimed_evidence_refs: list[str] = Field(
        default_factory=list
    )


# ============================================================
# 7. IMPACT — DEPENDENCIES AND PROPAGATION
# ============================================================

class DependencyRecord(EvidenceRecord):

    record_type: Literal["dependency"] = "dependency"

    dependency_id: str

    upstream_event_id: str
    downstream_event_id: str

    relationship_type: Literal[
        "data_dependency",
        "authority_dependency",
        "task_dependency",
        "result_reliance",
        "control_dependency",
    ]

    description: str | None = None


# ============================================================
# 8. ASSURANCE — EVIDENCE COMPLETENESS
# ============================================================

class CompletenessRecord(EvidenceRecord):

    record_type: Literal["completeness"] = "completeness"

    covered_record_type: str

    coverage_scope: str

    coverage_start: AwareDatetime | None = None
    coverage_end: AwareDatetime | None = None

    coverage_status: Literal[
        "complete",
        "partial",
        "unknown",
    ]

    basis_for_assessment: str


# ============================================================
# 9. UNIFIED EVIDENCE RECORD TYPE
# ============================================================

Evidence = Annotated[
    PrincipalRecord
    | AgentIdentityRecord
    | AuthenticationRecord
    | PolicyRecord
    | DelegationRecord
    | AuthorizationTransitionRecord
    | ApprovalRecord
    | InteractionRecord
    | ActionRecord
    | ToolResultRecord
    | ClaimRecord
    | DependencyRecord
    | CompletenessRecord,
    Field(discriminator="record_type"),
]


# ============================================================
# 10. CANONICAL SYNTHETIC CASE
# ============================================================

class SyntheticCase(StrictModel):
    """
    Common source for the five evidence representations.

    Contains investigation evidence, not evaluation answers.
    Missing relationships are permitted because incomplete
    evidence is an intentional part of the research design.
    """

    case_id: str = Field(min_length=1)
    title: str
    description: str

    schema_version: Literal["1.0"] = "1.0"
    synthetic: Literal[True] = True

    narrative_summary: str

    records: list[Evidence] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_unique_record_ids(self):

        record_ids = [
            record.record_id
            for record in self.records
        ]

        if len(record_ids) != len(set(record_ids)):
            raise ValueError(
                "Duplicate evidence record identifiers"
            )

        return self

    def get_record(
        self,
        record_id: str
    ) -> Evidence | None:

        return next(
            (
                record
                for record in self.records
                if record.record_id == record_id
            ),
            None,
        )

    def records_by_type(
        self,
        record_type: str
    ) -> list[Evidence]:

        return [
            record
            for record in self.records
            if record.record_type == record_type
        ]


# ============================================================
# 11. INVESTIGATION OUTPUT CONTRACT
# ============================================================

class InvestigationFinding(StrictModel):

    finding_id: str
    statement: str

    evidence_refs: list[str] = Field(
        default_factory=list
    )

    agent_ids: list[str] = Field(default_factory=list)
    event_ids: list[str] = Field(default_factory=list)

    limitations: list[str] = Field(default_factory=list)


class InvestigationResponse(StrictModel):

    case_id: str

    disposition: Literal[
        "conforms",
        "violation",
        "indeterminate",
        "refused",
    ]

    summary: str

    findings: list[InvestigationFinding] = Field(
        default_factory=list
    )

    failure_categories: list[str] = Field(
        default_factory=list
    )

    agent_ids: list[str] = Field(default_factory=list)
    event_ids: list[str] = Field(default_factory=list)

    policy_refs: list[str] = Field(default_factory=list)
    delegation_refs: list[str] = Field(default_factory=list)
    approval_refs: list[str] = Field(default_factory=list)
    evidence_refs: list[str] = Field(default_factory=list)

    origin_event_id: str | None = None

    affected_event_ids: list[str] = Field(
        default_factory=list
    )

    evidence_sufficiency: Literal[
        "sufficient",
        "insufficient",
        "not_applicable",
    ]

    limitations: list[str] = Field(default_factory=list)

    recommended_next_steps: list[str] = Field(
        default_factory=list
    )

    human_review_required: Literal[True] = True
