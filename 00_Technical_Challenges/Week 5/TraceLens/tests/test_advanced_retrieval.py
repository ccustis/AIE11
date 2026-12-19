import copy
import pytest

from app.advanced_retrieval import expand_related_records


def document(record_id, record_type, targets=()):

    return {
        "record_id": record_id,
        "record_type": record_type,
        "payload": {},
        "links": [
            {
                "relation": "references",
                "target_record_id": target,
            }
            for target in targets
        ],
    }


def test_outgoing_link_expansion():

    documents = [
        document("EVT-001", "event", ["POL-001"]),
        document("POL-001", "policy"),
    ]

    result = expand_related_records(
        documents, ["EVT-001"]
    )

    assert len(result) == 1
    assert result[0]["record_id"] == "POL-001"

    assert result[0]["link_provenance"][0][
        "direction"
    ] == "outgoing"


def test_incoming_link_expansion():

    documents = [
        document("EVT-001", "event", ["POL-001"]),
        document("POL-001", "policy"),
    ]

    result = expand_related_records(
        documents, ["POL-001"]
    )

    assert result[0]["record_id"] == "EVT-001"

    assert result[0]["link_provenance"][0][
        "direction"
    ] == "incoming"


def test_unlinked_view_returns_no_expansion():

    documents = [
        document("EVT-001", "event"),
        document("POL-001", "policy"),
    ]

    assert expand_related_records(
        documents, ["EVT-001"]
    ) == []


def test_duplicate_links_and_seeds():

    documents = [
        document(
            "EVT-001",
            "event",
            ["POL-001", "POL-001", "AUTH-001"],
        ),
        document("AUTH-001", "authentication"),
        document("POL-001", "policy"),
    ]

    result = expand_related_records(
        documents,
        ["EVT-001", "AUTH-001", "EVT-001"],
    )

    assert len(result) == 1
    assert result[0]["record_id"] == "POL-001"
    assert len(result[0]["link_provenance"]) == 1


def test_out_of_scope_link_is_excluded():

    documents = [
        document(
            "EVT-001",
            "event",
            ["UNAVAILABLE-001"],
        ),
    ]

    assert expand_related_records(
        documents, ["EVT-001"]
    ) == []


def test_unknown_seed_fails_closed():

    documents = [
        document("EVT-001", "event"),
    ]

    with pytest.raises(ValueError):

        expand_related_records(
            documents, ["UNAUTHORIZED-001"]
        )


def test_new_record_type_is_prioritized():

    documents = [
        document(
            "EVT-001",
            "event",
            ["EVT-002", "POL-001"],
        ),
        document("EVT-002", "event"),
        document("POL-001", "policy"),
    ]

    result = expand_related_records(
        documents, ["EVT-001"], limit=1
    )

    assert result[0]["record_id"] == "POL-001"
    assert result[0]["new_record_type"] is True


def test_bounded_deterministic_expansion():

    documents = [
        document(
            "EVT-001",
            "event",
            ["POL-002", "POL-001"],
        ),
        document("POL-002", "policy"),
        document("POL-001", "policy"),
    ]

    first = expand_related_records(
        documents, ["EVT-001"], limit=1
    )

    second = expand_related_records(
        list(reversed(documents)),
        ["EVT-001"],
        limit=1,
    )

    assert first == second
    assert first[0]["record_id"] == "POL-001"


def test_duplicate_documents_rejected():

    documents = [
        document("EVT-001", "event"),
        document("EVT-001", "event"),
    ]

    with pytest.raises(ValueError):

        expand_related_records(
            documents, ["EVT-001"]
        )


def test_input_not_modified():

    documents = [
        document("EVT-001", "event", ["POL-001"]),
        document("POL-001", "policy"),
    ]

    original = copy.deepcopy(documents)

    expand_related_records(
        documents, ["EVT-001"]
    )

    assert documents == original


def test_invalid_limit_rejected():

    with pytest.raises(ValueError):

        expand_related_records([], [], limit=11)
