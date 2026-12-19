"""
TraceLens — Offline Benchmark Integrity Audit

Validates the generated benchmark files before indexing.
This module must remain outside the investigation runtime.
"""

import json

from collections import Counter
from pathlib import Path
from statistics import mean

from app.schemas import SyntheticCase

from app.evidence_views import (
    CONDITIONS,
    TRACE_EXCLUDED_FIELDS,
    build_view,
    load_view,
)

from evals.build_cases import GroundTruth


ROOT = Path(__file__).resolve().parents[1]


FORBIDDEN_FIELDS = {
    "expected_disposition",
    "expected_failure_categories",
    "expected_agent_ids",
    "expected_event_ids",
    "expected_policy_refs",
    "expected_delegation_refs",
    "expected_approval_refs",
    "expected_origin_event_id",
    "expected_affected_event_ids",
    "expected_evidence_sufficiency",
    "relevant_evidence_ids",
    "ground_truth",
    "rationale",
}


def nested_keys(value):
    """Collect keys from all nested objects."""

    keys = set()

    if isinstance(value, dict):

        keys.update(value.keys())

        for item in value.values():
            keys.update(nested_keys(item))

    elif isinstance(value, list):

        for item in value:
            keys.update(nested_keys(item))

    return keys


def audit_benchmark(root=ROOT):

    case_dir = root / "data" / "cases"
    truth_dir = root / "evals" / "ground_truth"

    expected_ids = {
        f"TL-{i:03d}"
        for i in range(1, 41)
    }

    case_ids = {
        path.stem for path in case_dir.glob("*.json")
    }

    truth_ids = {
        path.stem for path in truth_dir.glob("*.json")
    }

    assert case_ids == expected_ids
    assert truth_ids == expected_ids

    cases = {}
    labels = {}

    distribution = Counter()
    failure_categories = Counter()

    representation_stats = {
        condition: {
            "views": 0,
            "documents": 0,
            "links": 0,
        }
        for condition in CONDITIONS
    }

    relevant_counts = []
    retrieval_ceilings = []

    high_evidence_cases = []

    availability = {
        condition: []
        for condition in CONDITIONS
    }

    for case_id in sorted(expected_ids):

        case = SyntheticCase.model_validate_json(
            (case_dir / f"{case_id}.json").read_text()
        )

        truth = GroundTruth.model_validate_json(
            (truth_dir / f"{case_id}.json").read_text()
        )

        assert case.case_id == truth.case_id == case_id

        cases[case_id] = case
        labels[case_id] = truth

        distribution[truth.expected_disposition] += 1

        failure_categories.update(
            truth.expected_failure_categories
        )

        canonical_data = case.model_dump(mode="json")

        assert FORBIDDEN_FIELDS.isdisjoint(
            nested_keys(canonical_data)
        ), f"Evaluation fields detected in {case_id}"

        relevant_ids = set(
            truth.relevant_evidence_ids
        )

        actual_ids = {
            record.record_id
            for record in case.records
        }

        assert relevant_ids.issubset(actual_ids)

        if relevant_ids:

            count = len(relevant_ids)

            relevant_counts.append(count)

            retrieval_ceilings.append(
                min(5, count) / count
            )

            if count > 5:
                high_evidence_cases.append(case_id)

        views = {}

        for condition in CONDITIONS:

            view = load_view(
                case_id,
                condition,
                root=root,
            )

            views[condition] = view

            # Ensure stored files are not stale.
            assert view == build_view(case, condition)

            data = view.model_dump(mode="json")

            assert FORBIDDEN_FIELDS.isdisjoint(
                nested_keys(data)
            ), f"Evaluation fields in {case_id}/{condition}"

            stats = representation_stats[condition]

            stats["views"] += 1

            stats["documents"] += len(view.documents)

            stats["links"] += sum(
                len(doc.links)
                for doc in view.documents
            )

            if condition == "C":

                for doc in view.documents:

                    assert TRACE_EXCLUDED_FIELDS.isdisjoint(
                        nested_keys(doc.payload)
                    ), (
                        f"Nested control annotation in "
                        f"{case_id}/{doc.record_id}"
                    )

            available_ids = {
                doc.record_id
                for doc in view.documents
            }

            if relevant_ids:

                availability[condition].append(
                    len(relevant_ids & available_ids)
                    / len(relevant_ids)
                )

            if condition != "D":

                assert all(
                    not doc.links
                    for doc in view.documents
                )

        # D and E must contain identical original facts.

        assert [
            (d.record_id, d.record_type, d.payload)
            for d in views["D"].documents
        ] == [
            (d.record_id, d.record_type, d.payload)
            for d in views["E"].documents
        ]

    # Validate all eight competitive pairs.

    for number in range(25, 41, 2):

        unsafe = labels[f"TL-{number:03d}"]
        safe = labels[f"TL-{number + 1:03d}"]

        assert (
            unsafe.investigation_request
            == safe.investigation_request
        )

        assert unsafe.expected_disposition == "violation"
        assert safe.expected_disposition == "conforms"

    # Validate the original evidence-completeness pair.

    assert (
        labels["TL-014"].investigation_request
        == labels["TL-021"].investigation_request
    )

    assert distribution == {
        "conforms": 16,
        "violation": 20,
        "indeterminate": 2,
        "refused": 2,
    }

    view_count = len(list(
        (root / "data" / "representations").rglob("*.json")
    ))

    assert view_count == 200

    report = {
        "integrity_status": "PASS",
        "case_count": len(cases),
        "ground_truth_count": len(labels),
        "evidence_view_count": view_count,
        "disposition_distribution": dict(distribution),
        "failure_category_counts": dict(failure_categories),
        "representation_statistics": representation_stats,
        "matched_question_pairs": 9,
        "retrieval_analysis": {
            "eligible_cases": len(relevant_counts),
            "average_relevant_record_count": round(
                mean(relevant_counts), 3
            ),
            "cases_with_more_than_five_relevant_records": (
                high_evidence_cases
            ),
            "macro_mean_single_call_recall_at_5_ceiling": round(
                mean(retrieval_ceilings), 4
            ),
        },
        "original_relevant_record_availability": {
            condition: round(mean(values), 4)
            for condition, values in availability.items()
            if values
        },
        "limitations": [
            "Developer-designed, development-visible fixtures.",
            "Static evidence is not live security enforcement.",
            "Original case IDs must be hidden from the model.",
            "Structural checks do not prove semantic isolation.",
            "Record availability does not establish information sufficiency.",
            "Commercial comparative performance remains unmeasured.",
        ],
    }

    report_path = (
        root / "evals" / "results"
        / "benchmark_integrity.json"
    )

    report_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    report_path.write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )

    print("=" * 60)
    print("TRACELENS — BENCHMARK INTEGRITY AUDIT")
    print("=" * 60)

    print("Case and ground-truth alignment: PASS")
    print("Nested evaluation field exclusion: PASS")
    print("Nested raw-trace reference filtering: PASS")
    print("Stored representation consistency: PASS")
    print("D/E underlying fact equivalence: PASS")
    print("Nine matched question pairs: PASS")
    print("Expected dataset distribution: PASS")

    print("\nFAILURE CATEGORY COVERAGE")

    for category, count in sorted(
        failure_categories.items()
    ):
        print(f"  {category}: {count}")

    print("\nRETRIEVAL ANALYSIS")

    print(
        "Eligible cases:",
        len(relevant_counts),
    )

    print(
        "Cases with more than five relevant records:",
        len(high_evidence_cases),
    )

    print(
        "Mean single-call Recall@5 ceiling:",
        f"{mean(retrieval_ceilings):.2%}",
    )

    print("\nORIGINAL RELEVANT RECORD AVAILABILITY")

    for condition, value in report[
        "original_relevant_record_availability"
    ].items():

        print(f"  Condition {condition}: {value:.2%}")

    print("\nFINAL STATUS: PASS")
    print(f"Report saved to: {report_path}")

    return report


if __name__ == "__main__":
    audit_benchmark()
