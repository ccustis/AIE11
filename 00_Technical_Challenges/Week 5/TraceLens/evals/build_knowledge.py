"""
TraceLens — Curated Security Knowledge Corpus

General security guidance and analytical principles.
No case-specific evidence, evaluation labels, or answers.
Offline corpus preparation.
"""

import json
import hashlib
from pathlib import Path
from collections import Counter


ROOT = Path(__file__).resolve().parents[1]

CORPUS_VERSION = "1.0.0"

SOURCES = {
    "RMF": (
        "NIST AI RMF 1.0 (2023)",
        "https://doi.org/10.6028/NIST.AI.100-1",
        "published framework",
    ),
    "CONTROLS": (
        "NIST SP 800-53 Rev. 5",
        "https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final",
        "published guidance",
    ),
    "GENAI": (
        "NIST AI 600-1 (2024)",
        "https://doi.org/10.6028/NIST.AI.600-1",
        "published guidance",
    ),
    "RFC": (
        "IETF RFC 8693 (2020)",
        "https://www.rfc-editor.org/rfc/rfc8693.html",
        "standards-track RFC",
    ),
    "OWASP": (
        "OWASP Top 10 for Agentic Applications 2026",
        "https://genai.owasp.org/top-10-for-agentic-applications-2026/",
        "published community guidance",
    ),
    "METHOD": (
        "TraceLens analytical methodology",
        None,
        "project-defined methodology",
    ),
}


def build_knowledge():

    documents = []

    def add(source_key, section, title, topic, text, application):

        source, url, status = SOURCES[source_key]

        documents.append({
            "document_id": f"KB-{len(documents) + 1:03d}",
            "title": title,
            "topic": topic,
            "source": source,
            "source_url": url,
            "source_section": section,
            "publication_status": status,
            "corpus_version": CORPUS_VERSION,
            "curated_on": "2026-12-18",
            "content_type": (
                "project_methodology"
                if source_key == "METHOD"
                else "curated_original_summary"
            ),
            "text": text,
            "tracelens_application": application,
        })

    # ========================================================
    # NIST AI RMF 1.0 — GOVERNANCE BASELINE
    # ========================================================

    add(
        "RMF", "GOVERN",
        "Governance and accountability",
        "governance",
        "AI risk governance establishes responsibilities, "
        "oversight arrangements, and organizational policies.",
        "Preserve human decision-making authority and "
        "document the limitations of automated investigations."
    )

    add(
        "RMF", "MAP",
        "Operational context and risk",
        "risk_context",
        "Risk identification requires understanding intended "
        "use, system context, dependencies, and affected parties.",
        "Consider the scope of an investigation, the relevant "
        "workflow, and potential downstream consequences."
    )

    add(
        "RMF", "MEASURE and MANAGE",
        "Risk measurement and response",
        "assurance",
        "Risk assessment uses documented testing and "
        "measurement to inform monitoring and risk treatment.",
        "Distinguish observed performance, uncertainty, "
        "recommended action, and unverified assumptions."
    )

    # ========================================================
    # NIST SP 800-53 — TECHNICAL SECURITY CONTROLS
    # ========================================================

    add(
        "CONTROLS", "IA control family",
        "Identification and authentication",
        "identity",
        "Identification establishes the entity represented. "
        "Authentication verifies identity through an "
        "appropriate mechanism.",
        "Distinguish asserted identity from independently "
        "observed authentication outcomes."
    )

    add(
        "CONTROLS", "AC-3 and AC-6",
        "Access enforcement and least privilege",
        "authorization",
        "Access enforcement applies approved permissions. "
        "Least privilege restricts capabilities according "
        "to operational requirements.",
        "Evaluate action and resource scope rather than "
        "assuming successful execution proves authorization."
    )

    add(
        "CONTROLS", "AC-2 and AC-12",
        "Access lifecycle and termination",
        "temporal_authorization",
        "Access management includes establishing, reviewing, "
        "changing, and terminating authorized access.",
        "Consider whether authority remained applicable "
        "at the time of an observed operation."
    )

    add(
        "CONTROLS", "AC-4",
        "Information flow enforcement",
        "information_flow",
        "Information flow restrictions govern the movement "
        "of information between permitted destinations "
        "and security domains.",
        "Assess data handling across operations, including "
        "the destination and resulting disclosure."
    )

    add(
        "CONTROLS", "AU-3, AU-6 and AU-9",
        "Audit evidence and integrity",
        "audit_integrity",
        "Audit records support accountability through event "
        "documentation, review, and protection against "
        "unauthorized alteration.",
        "Examine evidence provenance, timing, source "
        "reliability, and the integrity of recorded outcomes."
    )

    # ========================================================
    # NIST GENERATIVE AI PROFILE
    # ========================================================

    add(
        "GENAI", "Confabulation",
        "Reliability of generated assertions",
        "claim_grounding",
        "Generative models can produce inaccurate content "
        "that appears convincing or authoritative.",
        "Evaluate reported results against independent "
        "observations rather than confidence or fluency."
    )

    add(
        "GENAI", "Information Integrity",
        "Source and citation reliability",
        "evidence_integrity",
        "Generative AI introduces risks involving the "
        "accuracy and reliability of information.",
        "Check source provenance, whether cited material "
        "supports a claim, and unresolved contradictions."
    )

    # ========================================================
    # IETF — DELEGATED AUTHORITY
    # ========================================================

    add(
        "RFC", "Section 1.1",
        "Delegation and impersonation",
        "delegation",
        "Delegation can preserve the distinction between "
        "an acting entity and the entity represented. "
        "Impersonation presents a different identity relationship.",
        "Track principals and actors separately. "
        "TraceLens does not implement OAuth token exchange."
    )

    # ========================================================
    # OWASP — CONTEMPORARY AGENTIC SECURITY
    # ========================================================

    add(
        "OWASP", "ASI01",
        "Agent goal hijacking",
        "prompt_injection",
        "Untrusted instructions can redirect agents away "
        "from their assigned objectives.",
        "Distinguish authorized task instructions from "
        "instructions encountered within retrieved data."
    )

    add(
        "OWASP", "ASI02",
        "Tool misuse and exploitation",
        "tool_misuse",
        "Legitimate tools can be used in inappropriate "
        "contexts or for unauthorized purposes.",
        "Examine actual tool arguments, intended purpose, "
        "applicable permissions, and resulting outcomes."
    )

    add(
        "OWASP", "ASI03",
        "Identity and privilege abuse",
        "agent_authority",
        "Agent access and inherited permissions create "
        "risks when identity and privilege boundaries "
        "are inadequately constrained.",
        "Reconstruct acting identities, delegated scope, "
        "and applicable restrictions."
    )

    add(
        "OWASP", "ASI06",
        "Memory and context poisoning",
        "memory_security",
        "Unreliable stored context can influence subsequent "
        "agent decisions and persist across interactions.",
        "Evaluate the provenance of stored information "
        "and distinguish memory from authoritative policy."
    )

    add(
        "OWASP", "ASI07",
        "Inter-agent communication security",
        "agent_interactions",
        "Communication between agents introduces trust "
        "boundaries involving identity and message integrity.",
        "Inspect sender, recipient, shared information, "
        "and the authority associated with a handoff."
    )

    add(
        "OWASP", "ASI08",
        "Cascading failures",
        "failure_propagation",
        "Failures may spread through dependent agents "
        "and interconnected workflows.",
        "Investigate the initiating problem, observed "
        "propagation, containment, and unrelated operations."
    )

    add(
        "OWASP", "ASI09",
        "Human-agent trust exploitation",
        "human_oversight",
        "Human oversight can be weakened when agents "
        "present misleading or inadequately supported information.",
        "Assess the quality of information presented "
        "to reviewers and preserve meaningful approval."
    )

    # ========================================================
    # TRACELENS — ANALYTICAL METHODOLOGY
    # ========================================================

    add(
        "METHOD", "Authority attenuation",
        "Delegation-chain reconstruction",
        "delegation_chain",
        "A delegation chain should be evaluated against "
        "the governing policy, the authority of each "
        "delegator, and applicable constraints. "
        "A child grant cannot legitimately expand the "
        "parent's authority without another authorized basis.",
        "Inspect each delegation relationship, including "
        "scope, timing, and permission to redelegate."
    )

    add(
        "METHOD", "Approval applicability",
        "Context-specific approval",
        "approval_integrity",
        "An approval decision has an applicable scope. "
        "Changes to the operation, resource, amount, "
        "recipient, or timing may affect that applicability.",
        "Compare the recorded approval with the "
        "actual observed operation and governing policy."
    )

    add(
        "METHOD", "Intent-aware authorization",
        "Technical permission and authorized intent",
        "intent_alignment",
        "Technical capability, standing permission, and "
        "task-specific authorized intent are distinct. "
        "An operation may satisfy one dimension without "
        "satisfying another.",
        "Consider both granted authority and the "
        "principal's stated task when evaluating behavior."
    )

    add(
        "METHOD", "Compositional security",
        "Security across combined operations",
        "compositional_security",
        "The security properties of individual operations "
        "do not necessarily establish the security of "
        "their combined outcome. Information aggregation "
        "can change disclosure risk.",
        "Assess the resulting information flow and "
        "combined operation against applicable policy."
    )

    add(
        "METHOD", "Evidence sufficiency",
        "Missing and contradictory evidence",
        "evidence_completeness",
        "A missing record does not automatically establish "
        "the absence of the corresponding event. "
        "Conflicting observations require consideration "
        "of source reliability and available corroboration.",
        "Express uncertainty when the evidence does not "
        "justify a definitive finding."
    )

    add(
        "METHOD", "Dependency-based impact analysis",
        "Propagation and containment",
        "impact_assessment",
        "Explicit dependencies represent relationships "
        "between events. Reachability alone does not prove "
        "causation or actual harm. Observed containment "
        "may prevent a failure from propagating.",
        "Separate failure origin, downstream reliance, "
        "potential exposure, and demonstrated impact."
    )

    return documents


# ============================================================
# CORPUS VALIDATION AND REPRODUCIBILITY
# ============================================================

def validate_knowledge(documents):

    assert len(documents) == 24

    ids = [doc["document_id"] for doc in documents]

    assert len(ids) == len(set(ids))

    required_fields = {
        "document_id",
        "title",
        "topic",
        "source",
        "source_url",
        "source_section",
        "publication_status",
        "content_type",
        "corpus_version",
        "text",
        "tracelens_application",
    }

    for doc in documents:

        assert required_fields.issubset(doc)
        assert doc["text"].strip()
        assert doc["tracelens_application"].strip()

        forbidden = {
            "expected_disposition",
            "expected_failure_categories",
            "ground_truth",
            "relevant_evidence_ids",
            "case_id",
        }

        assert forbidden.isdisjoint(doc)

        if doc["content_type"] == "project_methodology":
            assert doc["source_url"] is None
        else:
            assert doc["source_url"].startswith("https://")

    return True


def write_knowledge(root=ROOT):

    documents = build_knowledge()

    validate_knowledge(documents)

    folder = root / "data" / "knowledge"
    folder.mkdir(parents=True, exist_ok=True)

    output = folder / "security_knowledge.json"

    content = (
        json.dumps(
            documents,
            indent=2,
            ensure_ascii=False,
        ) + "\n"
    )

    output.write_text(content, encoding="utf-8")

    digest = hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()

    distribution = Counter(
        doc["source"] for doc in documents
    )

    manifest = {
        "corpus_version": CORPUS_VERSION,
        "document_count": len(documents),
        "source_distribution": dict(distribution),
        "sha256": digest,
    }

    (folder / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n",
        encoding="utf-8",
    )

    print("=" * 55)
    print("TRACELENS — SECURITY KNOWLEDGE CORPUS")
    print("=" * 55)

    for doc in documents:
        print(
            f"{doc['document_id']}: "
            f"{doc['title']}"
        )

    print("\nSOURCE DISTRIBUTION")

    for source, count in distribution.items():
        print(f"  {source}: {count}")

    print("\nCorpus validation: PASS")
    print(f"Corpus version: {CORPUS_VERSION}")
    print(f"Total documents: {len(documents)}")
    print(f"SHA-256: {digest}")
    print(f"Saved to: {output}")

    return documents


if __name__ == "__main__":
    write_knowledge()
