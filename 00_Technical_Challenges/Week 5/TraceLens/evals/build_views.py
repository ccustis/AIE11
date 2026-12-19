"""
TraceLens — Generate experimental evidence views.

Offline preparation script.
Reads canonical evidence, not evaluation ground truth.
"""

from pathlib import Path

from app.schemas import SyntheticCase

from app.evidence_views import (
    CONDITIONS,
    build_view,
)


ROOT = Path(__file__).resolve().parents[1]


def generate_views(root=ROOT):

    source = root / "data" / "cases"

    destination = (
        root / "data" / "representations"
    )

    counts = {
        condition: {
            "views": 0,
            "documents": 0,
            "links": 0,
        }
        for condition in CONDITIONS
    }

    for path in sorted(source.glob("TL-*.json")):

        case = SyntheticCase.model_validate_json(
            path.read_text(encoding="utf-8")
        )

        for condition in CONDITIONS:

            view = build_view(case, condition)

            folder = destination / condition

            folder.mkdir(
                parents=True,
                exist_ok=True,
            )

            output = folder / f"{case.case_id}.json"

            output.write_text(
                view.model_dump_json(indent=2) + "\n",
                encoding="utf-8",
            )

            counts[condition]["views"] += 1

            counts[condition]["documents"] += len(
                view.documents
            )

            counts[condition]["links"] += sum(
                len(doc.links)
                for doc in view.documents
            )

    print("=" * 60)
    print("TRACELENS — EXPERIMENTAL EVIDENCE VIEWS")
    print("=" * 60)

    for condition, values in counts.items():

        print(
            f"Condition {condition}: "
            f"{values['views']} views | "
            f"{values['documents']} documents | "
            f"{values['links']} added links"
        )

    print("-" * 60)

    print(
        "Total evidence views:",
        sum(v["views"] for v in counts.values()),
    )

    return counts


if __name__ == "__main__":

    generate_views()
