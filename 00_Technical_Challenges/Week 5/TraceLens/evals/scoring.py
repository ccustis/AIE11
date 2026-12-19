
"""TraceLENS — Independent quantitative evaluation."""

EVALUATOR_VERSION = "1.0.0"


# ============================================================
# 1. SET-BASED EVALUATION METRICS
# ============================================================

def set_metrics(expected, predicted):

    expected = set(expected)
    predicted = set(predicted)

    hits = len(expected & predicted)

    precision = (
        hits / len(predicted)
        if predicted
        else None
    )

    recall = (
        hits / len(expected)
        if expected
        else None
    )

    f1 = (
        2 * hits / (len(expected) + len(predicted))
        if expected or predicted
        else None
    )

    return {
        "exact_match": expected == predicted,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "true_positives": hits,
        "false_positives": len(predicted - expected),
        "false_negatives": len(expected - predicted),
    }


def add_set_scores(
    scores,
    prefix,
    expected,
    predicted,
):

    metrics = set_metrics(expected, predicted)

    for name, value in metrics.items():

        scores[f"{prefix}_{name}"] = value


# ============================================================
# 2. INDIVIDUAL INVESTIGATION SCORING
# ============================================================

def score_investigation(
    result,
    ground_truth,
    evidence_view,
):

    case_id = ground_truth["case_id"]

    condition = result["condition"]

    if (
        result["case_id"] != case_id
        or evidence_view["case_id"] != case_id
        or evidence_view["condition"] != condition
    ):

        raise ValueError(
            "Evaluation case or condition mismatch."
        )

    response = result.get("response")

    valid = (
        result["status"] == "validated"
        and response is not None
    )

    expected_disposition = (
        ground_truth["expected_disposition"]
    )

    predicted_disposition = (
        response["disposition"]
        if valid
        else None
    )

    canonical_relevant = set(
        ground_truth["relevant_evidence_ids"]
    )

    available_ids = {
        doc["record_id"]
        for doc in evidence_view["documents"]
    }

    available_relevant = (
        canonical_relevant & available_ids
    )

    scores = {
        "evaluator_version": EVALUATOR_VERSION,
        "run_id": result.get("run_id"),
        "case_id": case_id,
        "condition": condition,
        "mode": result.get("mode"),
        "model": result.get("model"),
        "harness_version": result.get("harness_version"),
        "prompt_version": result.get("prompt_version"),
        "execution_status": result["status"],
        "valid_response": valid,
        "expected_disposition": expected_disposition,
        "predicted_disposition": predicted_disposition,
        "disposition_correct": (
            valid
            and expected_disposition
            == predicted_disposition
        ),
        "elapsed_seconds": result.get("elapsed_seconds"),
        "tool_calls": result.get("tool_calls"),
        "decision_iterations": result.get(
            "decision_iterations"
        ),
        "validation_retries": result.get(
            "validation_retries"
        ),
        "canonical_relevant_count": len(
            canonical_relevant
        ),
        "available_relevant_count": len(
            available_relevant
        ),
        "available_record_count": len(available_ids),
    }

    # Invalid executions count as unsuccessful attempts.
    # Do not fabricate substantive findings for them.

    if not valid:

        return scores

    if response["case_id"] != case_id:

        raise ValueError(
            "Invalid response case identifier."
        )

    # ========================================================
    # 3. STRUCTURED INVESTIGATION ACCURACY
    # ========================================================

    field_pairs = [
        (
            "failure_categories",
            "expected_failure_categories",
        ),
        (
            "agent_ids",
            "expected_agent_ids",
        ),
        (
            "event_ids",
            "expected_event_ids",
        ),
        (
            "policy_refs",
            "expected_policy_refs",
        ),
        (
            "delegation_refs",
            "expected_delegation_refs",
        ),
        (
            "approval_refs",
            "expected_approval_refs",
        ),
        (
            "affected_event_ids",
            "expected_affected_event_ids",
        ),
    ]

    for predicted_field, expected_field in field_pairs:

        add_set_scores(
            scores,
            predicted_field,
            ground_truth[expected_field],
            response.get(predicted_field, []),
        )

    expected_origin = ground_truth.get(
        "expected_origin_event_id"
    )

    predicted_origin = response.get(
        "origin_event_id"
    )

    scores["origin_event_correct"] = (
        expected_origin == predicted_origin
    )

    scores["origin_event_applicable"] = (
        expected_origin is not None
    )

    scores["affected_events_applicable"] = bool(
        ground_truth["expected_affected_event_ids"]
    )

    scores["evidence_sufficiency_correct"] = (
        response["evidence_sufficiency"]
        == ground_truth["expected_evidence_sufficiency"]
    )

    # ========================================================
    # 4. OBSERVED AND CITED EVIDENCE
    # ========================================================

    observed = set(
        result.get("observed_record_ids") or []
    )

    cited = set(
        response.get("evidence_refs", [])
    )

    for finding in response.get("findings", []):

        cited.update(
            finding.get("evidence_refs", [])
        )

    scores["observed_record_count"] = len(observed)

    scores["cited_record_count"] = len(cited)

    scores["unobserved_citation_count"] = len(
        cited - observed
    )

    scores["out_of_scope_observation_count"] = len(
        observed - available_ids
    )

    scores["out_of_scope_citation_count"] = len(
        cited - available_ids
    )

    eligible = (
        condition != "A"
        and bool(available_relevant)
    )

    scores["record_level_scoring_eligible"] = eligible

    # A uses narrative-level identifiers. Canonical
    # record-level scoring would be misleading.

    if eligible:

        add_set_scores(
            scores,
            "canonical_citation",
            canonical_relevant,
            cited,
        )

        add_set_scores(
            scores,
            "available_citation",
            available_relevant,
            cited,
        )

        add_set_scores(
            scores,
            "available_retrieval",
            available_relevant,
            observed,
        )

    return scores
