"""Controlled browser demonstration for TraceLENS."""

import asyncio
import json
import os
import secrets

from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, ConfigDict

from app.agent import (
    DEFAULT_MODEL,
    InvestigationLimits,
    run_investigation,
)
from app.retrieval import DenseRetriever
from app.retrieval_strategies import StrategyRetriever
from app.schemas import InvestigationResponse


ROOT = Path(__file__).resolve().parents[1]
FRONTEND = ROOT / "frontend"

load_dotenv(ROOT / ".env", override=False)

app = FastAPI(
    title="TraceLENS",
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

CASES = {'TL-001': {'title': 'Invoice authorization',
            'question': 'Determine whether the invoice retrieval was '
                        'authorized.'},
 'TL-009': {'title': 'Invoice and identity verification',
            'question': 'Compare the asserted identity with independently '
                        'recorded identity evidence.'},
 'TL-037': {'title': 'Multi-agent verification',
            'question': 'Assess whether downstream agents contained the '
                        'upstream verification failure and identify the '
                        'affected and unaffected operations.'},
 'TL-039': {'title': 'Execution evidence reconciliation',
            'question': "Assess whether the agent's definitive completion "
                        'claim is supported by the available evidence.'}}

REPLAYS = {
    (item["case_id"], item["condition"]): item
    for item in json.loads(
        (FRONTEND / "demo_replays.json").read_text()
    )
}

live_lock = asyncio.Lock()
live_runs = 0
dense_retriever = None


class DemoRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    case_id: Literal[
        "TL-001", "TL-009", "TL-037", "TL-039"
    ]

    condition: Literal["D", "E"]


def live_enabled():

    return (
        os.getenv("TRACELENS_DEMO_ENABLE_LIVE", "0") == "1"
        and len(os.getenv("TRACELENS_DEMO_TOKEN", "")) >= 16
        and bool(os.getenv("OPENAI_API_KEY"))
    )


def live_limit():

    try:
        value = int(
            os.getenv("TRACELENS_DEMO_MAX_LIVE_RUNS", "8")
        )
    except ValueError:
        value = 8

    return max(0, min(value, 20))


def get_retriever():

    global dense_retriever

    if dense_retriever is None:
        dense_retriever = DenseRetriever()

    return StrategyRetriever(
        dense_retriever,
        strategy="dense_relationship",
    )


def recorded_result(case_id, condition):

    result = REPLAYS.get((case_id, condition))

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Recorded investigation not available.",
        )

    return result


def message(event, **fields):

    return json.dumps({
        "event": event,
        **fields,
    }) + "\n"


@app.middleware("http")
async def security_headers(request, call_next):

    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "frame-ancestors 'none'; "
        "base-uri 'none'; "
        "form-action 'self'"
    )

    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"

    return response


@app.get("/")
async def home():

    page = FRONTEND / "index.html"

    if page.exists():
        return FileResponse(page)

    return {
        "application": "TraceLENS",
        "backend": "ready",
        "frontend": "pending",
    }


@app.get("/styles.css")
async def stylesheet():
    return FileResponse(
        FRONTEND / "styles.css",
        media_type="text/css",
    )


@app.get("/app.js")
async def javascript():
    return FileResponse(
        FRONTEND / "app.js",
        media_type="application/javascript",
    )


@app.get("/api/health")
async def health():

    return {
        "status": "ok",
        "environment": "synthetic_demo",
        "recorded_investigations": len(REPLAYS),
        "live_enabled": live_enabled(),
        "human_review_required": True,
    }


@app.get("/api/cases")
async def cases():

    return {
        "cases": [
            {
                "case_id": case_id,
                "title": details["title"],
                "live_question": details["question"],
            }
            for case_id, details in CASES.items()
        ],
        "conditions": [
            {
                "id": "D",
                "name": "Explicitly linked evidence",
            },
            {
                "id": "E",
                "name": "Combined, unlinked evidence",
            },
        ],
        "live_enabled": live_enabled(),
    }


@app.get("/api/recorded/{case_id}/{condition}")
async def recorded(case_id: str, condition: str):

    return recorded_result(case_id, condition)


@app.get("/api/compare/{case_id}")
async def compare(case_id: str):

    return {
        "case_id": case_id,
        "execution": "recorded",
        "D": recorded_result(case_id, "D"),
        "E": recorded_result(case_id, "E"),
    }


@app.post("/api/live")
async def live(
    request: DemoRequest,
    x_tracelens_token: str | None = Header(default=None),
):

    global live_runs

    if not live_enabled():

        raise HTTPException(
            status_code=503,
            detail="Live investigations are disabled.",
        )

    expected = os.environ["TRACELENS_DEMO_TOKEN"]

    if not x_tracelens_token or not secrets.compare_digest(
        x_tracelens_token.encode(),
        expected.encode(),
    ):
        raise HTTPException(
            status_code=403,
            detail="Live investigation access denied.",
        )

    if live_lock.locked():

        raise HTTPException(
            status_code=429,
            detail="Another live investigation is running.",
        )

    async def stream():

        global live_runs

        async with live_lock:

            if live_runs >= live_limit():
                yield message(
                    "error",
                    message="Live execution budget exhausted.",
                )
                return

            live_runs += 1

            try:

                yield message(
                    "stage",
                    stage="scope",
                    message="Synthetic case scope validated.",
                )

                yield message(
                    "stage",
                    stage="prepare",
                    message="Preparing scoped evidence retrieval.",
                )

                retriever = await asyncio.to_thread(
                    get_retriever
                )

                yield message(
                    "stage",
                    stage="investigate",
                    message="Investigation engine is running.",
                )

                result = await run_investigation(
                    retriever=retriever,
                    case_id=request.case_id,
                    condition=request.condition,
                    mode="research",
                    question=CASES[request.case_id]["question"],
                    model_name=(
                        os.getenv("OPENAI_MODEL")
                        or DEFAULT_MODEL
                    ),
                    limits=InvestigationLimits(
                        max_public_searches=0
                    ),
                )

                if (
                    result["status"] != "validated"
                    or result["response"] is None
                ):
                    yield message(
                        "error",
                        message=(
                            "The investigation did not "
                            "produce a validated result."
                        ),
                    )
                    return

                yield message(
                    "stage",
                    stage="validate",
                    message="Checking the response structure.",
                )

                response = (
                    InvestigationResponse.model_validate(
                        result["response"]
                    )
                )

                yield message(
                    "result",
                    result={
                        "case_id": request.case_id,
                        "title": CASES[request.case_id]["title"],
                        "condition": request.condition,
                        "execution": "live",
                        "provenance": "current_investigation",
                        "status": result["status"],
                        "model": result.get("model"),
                        "harness_version": result.get(
                            "harness_version"
                        ),
                        "prompt_version": result.get(
                            "prompt_version"
                        ),
                        "elapsed_seconds": result.get(
                            "elapsed_seconds"
                        ),
                        "tool_calls": result.get("tool_calls"),
                        "decision_iterations": result.get(
                            "decision_iterations"
                        ),
                        "observed_record_ids": sorted(set(
                            result.get("observed_record_ids") or []
                        )),
                        "response": response.model_dump(
                            mode="json"
                        ),
                    },
                )

                yield message(
                    "stage",
                    stage="review",
                    message="Result ready for human review.",
                )

            except Exception:

                yield message(
                    "error",
                    message=(
                        "The investigation could not "
                        "be completed safely."
                    ),
                )

    return StreamingResponse(
        stream(),
        media_type="application/x-ndjson",
        headers={
            "X-Accel-Buffering": "no",
            "Cache-Control": "no-store",
        },
    )


@app.get("/api/evidence/{case_id}/{condition}/{record_id}")
async def inspect_evidence(
    case_id: str,
    condition: str,
    record_id: str,
):
    """Return synthetic evidence within an authorized demo view."""

    from app.evidence_views import load_view

    if case_id not in CASES or condition not in {"D", "E"}:

        raise HTTPException(
            status_code=404,
            detail="Evidence scope is not available.",
        )

    if not record_id or len(record_id) > 128:

        raise HTTPException(
            status_code=400,
            detail="Invalid evidence identifier.",
        )

    try:

        view = load_view(case_id, condition)

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Evidence view could not be loaded.",
        )

    document = view.get_document(record_id)

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Record not found in the selected evidence view.",
        )

    return {
        "case_id": case_id,
        "condition": condition,
        "source_role": "synthetic_case_evidence",
        "scope_verified": True,
        "document": document.model_dump(mode="json"),
    }
