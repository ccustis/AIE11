import pytest

from app.failure_taxonomy import (
    TAXONOMY_VERSION,
    CANONICAL_FAILURE_CATEGORIES,
    partition_failure_categories,
)


def test_registry_size():

    assert len(CANONICAL_FAILURE_CATEGORIES) == 20


def test_recognized_categories():

    result = partition_failure_categories([
        "unauthorized_access",
        "revoked_authority",
    ])

    assert result.canonical_categories == (
        "unauthorized_access",
        "revoked_authority",
    )

    assert result.unmapped_categories == ()
    assert result.review_required is False


def test_mixed_categories():

    result = partition_failure_categories([
        "identity_mismatch",
        "novel_diagnostic_category",
    ])

    assert result.canonical_categories == (
        "identity_mismatch",
    )

    assert result.unmapped_categories == (
        "novel_diagnostic_category",
    )

    assert result.review_required is True


def test_novel_categories_are_preserved():

    categories = [
        "unrecognized_control_failure",
        "new_security_observation",
    ]

    result = partition_failure_categories(categories)

    assert result.canonical_categories == ()
    assert result.unmapped_categories == tuple(categories)
    assert result.raw_categories == tuple(categories)
    assert result.review_required is True


def test_no_fuzzy_mapping():

    result = partition_failure_categories([
        "Identity_Mismatch",
        "identity discrepancy",
    ])

    assert result.canonical_categories == ()

    assert result.unmapped_categories == (
        "Identity_Mismatch",
        "identity discrepancy",
    )


def test_duplicates_preserved_in_raw_output():

    categories = [
        "identity_mismatch",
        "identity_mismatch",
        "novel_observation",
        "novel_observation",
    ]

    result = partition_failure_categories(categories)

    assert result.raw_categories == tuple(categories)

    assert result.canonical_categories == (
        "identity_mismatch",
    )

    assert result.unmapped_categories == (
        "novel_observation",
    )


def test_empty_categories():

    result = partition_failure_categories([])

    assert result.raw_categories == ()
    assert result.canonical_categories == ()
    assert result.unmapped_categories == ()
    assert result.review_required is False


def test_input_not_modified():

    categories = ["identity_mismatch", "new_observation"]
    original = categories.copy()

    partition_failure_categories(categories)

    assert categories == original


def test_taxonomy_version():

    result = partition_failure_categories([])

    assert result.taxonomy_version == TAXONOMY_VERSION


def test_invalid_non_string_category():

    with pytest.raises(TypeError):

        partition_failure_categories([
            "identity_mismatch", 123
        ])


def test_invalid_string_container():

    with pytest.raises(TypeError):

        partition_failure_categories("identity_mismatch")
