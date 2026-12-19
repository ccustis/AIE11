import asyncio

from app import agent


class FakeResponse:

    def __init__(self, categories):

        self.categories = categories

    def model_dump(self, mode="json"):

        return {
            "case_id": "TL-009",
            "failure_categories": list(self.categories),
        }


class FakeGraph:

    def __init__(self, response, status):

        self.response = response
        self.status = status

    async def ainvoke(self, state, config):

        return {
            "status": self.status,
            "response": self.response,
            "decision_iterations": 1,
            "tool_calls": 1,
            "validation_retries": 0,
            "observed_records": {"AUTH-001": {}},
            "validation_errors": [],
        }


def execute_fake_investigation(
    monkeypatch,
    response,
    status="validated",
):

    monkeypatch.setattr(
        agent,
        "build_investigation_graph",
        lambda **kwargs: FakeGraph(response, status),
    )

    return asyncio.run(
        agent.run_investigation(
            retriever=object(),
            case_id="TL-009",
            condition="D",
            mode="research",
            question="Synthetic integration test",
            model=object(),
        )
    )


def test_mixed_categories_preserve_original_response(
    monkeypatch,
):

    original = [
        "identity_mismatch",
        "novel_security_observation",
    ]

    result = execute_fake_investigation(
        monkeypatch,
        FakeResponse(original),
    )

    assert result["status"] == "validated"

    assert result["response"]["failure_categories"] == original

    classification = result[
        "failure_category_classification"
    ]

    assert classification["raw_categories"] == original

    assert classification["canonical_categories"] == [
        "identity_mismatch"
    ]

    assert classification["unmapped_categories"] == [
        "novel_security_observation"
    ]

    assert classification["review_required"] is True


def test_recognized_categories_need_no_taxonomy_review(
    monkeypatch,
):

    result = execute_fake_investigation(
        monkeypatch,
        FakeResponse(["unauthorized_access"]),
    )

    classification = result[
        "failure_category_classification"
    ]

    assert result["status"] == "validated"

    assert classification["canonical_categories"] == [
        "unauthorized_access"
    ]

    assert classification["unmapped_categories"] == []

    assert classification["review_required"] is False


def test_missing_response_has_no_classification(
    monkeypatch,
):

    result = execute_fake_investigation(
        monkeypatch,
        None,
        status="failed",
    )

    assert result["status"] == "failed"
    assert result["response"] is None

    assert result[
        "failure_category_classification"
    ] is None
