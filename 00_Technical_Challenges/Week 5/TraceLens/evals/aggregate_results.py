"""Aggregate completed TraceLENS research experiments."""

import argparse
import csv
import json

from pathlib import Path
from statistics import mean


METRICS = (
    "valid_response",
    "disposition_correct",
    "evidence_sufficiency_correct",
    "failure_categories_exact_match",
    "failure_categories_false_positives",
    "failure_categories_false_negatives",
    "canonical_citation_precision",
    "canonical_citation_recall",
    "canonical_citation_f1",
    "available_citation_f1",
    "available_retrieval_recall",
    "unobserved_citation_count",
    "out_of_scope_citation_count",
    "out_of_scope_observation_count",
    "elapsed_seconds",
    "tool_calls",
    "decision_iterations",
    "validation_retries",
)


def read_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def write_csv(path, rows, fields):

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(rows)


def load_trials(experiment):

    manifest = read_json(
        experiment / "manifest.json"
    )

    schedule = manifest["schedule"]

    if len(schedule) != manifest["total_trials"]:
        raise ValueError("Manifest trial count mismatch")

    rows = []

    for trial in schedule:

        prefix = (
            f"{trial['trial_number']:04d}_"
            f"{trial['case_id']}_"
            f"{trial['condition']}_"
            f"r{trial['repeat']}"
        )

        result = read_json(
            experiment / f"{prefix}_result.json"
        )

        scores = read_json(
            experiment / f"{prefix}_scores.json"
        )

        for key in ("case_id", "condition"):

            if (
                result[key] != trial[key]
                or scores[key] != trial[key]
            ):
                raise ValueError(
                    f"Trial mismatch: {prefix}"
                )

        if result["run_id"] != scores["run_id"]:
            raise ValueError(
                f"Run ID mismatch: {prefix}"
            )

        rows.append({
            **trial,
            **scores,
        })

    return rows


def summarize_conditions(rows):

    summary = []

    conditions = sorted({
        row["condition"]
        for row in rows
    })

    for condition in conditions:

        group = [
            row
            for row in rows
            if row["condition"] == condition
        ]

        for metric in METRICS:

            values = [
                float(row[metric])
                for row in group
                if isinstance(
                    row.get(metric),
                    (int, float),
                )
            ]

            summary.append({
                "condition": condition,
                "metric": metric,
                "total_trials": len(group),
                "applicable_trials": len(values),
                "mean": (
                    mean(values)
                    if values
                    else None
                ),
            })

    return summary


def compare_linked_unlinked(rows):

    indexed = {
        (
            row["case_id"],
            row["repeat"],
            row["condition"],
        ): row
        for row in rows
    }

    pairs = []

    for row in rows:

        if row["condition"] != "D":
            continue

        paired = indexed.get((
            row["case_id"],
            row["repeat"],
            "E",
        ))

        if paired is None:
            continue

        for metric in METRICS:

            linked = row.get(metric)
            unlinked = paired.get(metric)

            applicable = (
                isinstance(linked, (int, float))
                and isinstance(unlinked, (int, float))
            )

            pairs.append({
                "case_id": row["case_id"],
                "repeat": row["repeat"],
                "metric": metric,
                "linked_D": linked,
                "unlinked_E": unlinked,
                "difference_D_minus_E": (
                    float(linked) - float(unlinked)
                    if applicable
                    else None
                ),
            })

    return pairs


def main():

    parser = argparse.ArgumentParser(
        description="Aggregate TraceLENS results"
    )

    parser.add_argument(
        "experiment",
        type=Path,
    )

    args = parser.parse_args()

    experiment = args.experiment

    rows = load_trials(experiment)

    summary = summarize_conditions(rows)

    pairs = compare_linked_unlinked(rows)

    fields = list(dict.fromkeys(
        key
        for row in rows
        for key in row
    ))

    write_csv(
        experiment / "trial_metrics.csv",
        rows,
        fields,
    )

    write_csv(
        experiment / "condition_summary.csv",
        summary,
        [
            "condition",
            "metric",
            "total_trials",
            "applicable_trials",
            "mean",
        ],
    )

    write_csv(
        experiment / "paired_D_E.csv",
        pairs,
        [
            "case_id",
            "repeat",
            "metric",
            "linked_D",
            "unlinked_E",
            "difference_D_minus_E",
        ],
    )

    print("\nTraceLENS aggregation complete")
    print(f"Trials processed: {len(rows)}")
    print(f"Condition summary rows: {len(summary)}")
    print(f"Paired comparison rows: {len(pairs)}")

    print("\nSaved artifacts:")
    print("  trial_metrics.csv")
    print("  condition_summary.csv")
    print("  paired_D_E.csv")


if __name__ == "__main__":
    main()