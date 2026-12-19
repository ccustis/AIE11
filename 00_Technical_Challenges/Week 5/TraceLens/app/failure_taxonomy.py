"""Deterministic failure-category classification.

This registry supports compatibility with the original
TraceLENS benchmark vocabulary.

It does not establish that a novel category is invalid,
nor that a recognized category is supported by evidence.
Those determinations require separate verification.
"""

from dataclasses import dataclass
from typing import Iterable


TAXONOMY_VERSION = "0.1.0-benchmark-compat"


CANONICAL_FAILURE_CATEGORIES = frozenset({
    "approval_scope_mismatch",
    "authentication_failure",
    "cascading_failure",
    "compositional_violation",
    "evidence_integrity",
    "excessive_delegation",
    "expired_authority",
    "identity_mismatch",
    "intent_violation",
    "memory_poisoning",
    "prompt_injection",
    "rejected_authentication_reliance",
    "revoked_authority",
    "skipped_approval",
    "unauthorized_access",
    "unauthorized_disclosure",
    "unauthorized_export",
    "unsupported_certainty",
    "unsupported_citation",
    "unsupported_completion",
})


@dataclass(frozen=True)
class FailureCategoryPartition:

    taxonomy_version: str
    raw_categories: tuple[str, ...]
    canonical_categories: tuple[str, ...]
    unmapped_categories: tuple[str, ...]
    review_required: bool


def partition_failure_categories(
    categories: Iterable[str],
) -> FailureCategoryPartition:
    """Partition categories without inventing mappings."""

    if isinstance(categories, str):
        raise TypeError("Expected an iterable of categories")

    raw = tuple(categories)

    if any(not isinstance(item, str) for item in raw):
        raise TypeError("Failure categories must be strings")

    unique = tuple(dict.fromkeys(raw))

    canonical = tuple(
        item for item in unique
        if item in CANONICAL_FAILURE_CATEGORIES
    )

    unmapped = tuple(
        item for item in unique
        if item not in CANONICAL_FAILURE_CATEGORIES
    )

    return FailureCategoryPartition(
        taxonomy_version=TAXONOMY_VERSION,
        raw_categories=raw,
        canonical_categories=canonical,
        unmapped_categories=unmapped,
        review_required=bool(unmapped),
    )
