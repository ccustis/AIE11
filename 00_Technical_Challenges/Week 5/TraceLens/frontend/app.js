"use strict";

const $ = id => document.getElementById(id);

const state = {
    cases: new Map(),
    liveAvailable: false,
    busy: false,
    currentResult: null,
    evidenceSequence: 0,
    evidenceOpener: null
};

const stageOrder = [
    "scope", "prepare", "investigate", "validate", "review"
];

function element(tag, text, className) {
    const node = document.createElement(tag);

    if (text !== undefined && text !== null) {
        node.textContent = String(text);
    }

    if (className) node.className = className;

    return node;
}

function unique(values) {
    return [...new Set(
        Array.isArray(values)
            ? values.filter(value => typeof value === "string")
            : []
    )];
}

function readable(value) {
    return String(value ?? "Not reported")
        .replaceAll("_", " ")
        .replace(/^\w/, character => character.toUpperCase());
}

function status(message) {
    $("app-status").textContent = message;
}

function clearError() {
    $("error-message").hidden = true;
    $("error-message").textContent = "";
}

function showError(message) {
    $("error-message").textContent = message;
    $("error-message").hidden = false;
    status("The requested operation did not complete.");
}

async function responseError(response) {
    try {
        const body = await response.json();

        if (typeof body.detail === "string") {
            return body.detail;
        }
    } catch {
        // Do not expose internal error responses.
    }

    return `Request failed (${response.status}).`;
}

async function getJSON(url) {
    const response = await fetch(url, {
        headers: { Accept: "application/json" },
        credentials: "same-origin"
    });

    if (!response.ok) {
        throw new Error(await responseError(response));
    }

    return response.json();
}

function executionMode() {
    return $("live-mode").checked ? "live" : "recorded";
}

function updateControls() {

    const live = executionMode() === "live";

    $("token-wrap").hidden = !live;
    $("live-token").required = live;

    $("run-button").textContent = live
        ? "Run live investigation"
        : "Load recorded investigation";

    $("mode-help").textContent = live
        ? "Live execution requires a valid access token and available budget."
        : "Uses original benchmark results without making model calls.";

    $("compare-button").textContent =
        "Compare recorded Conditions D and E";

    const selectedCase = state.cases.get(
        $("case-select").value
    );

    $("case-question").textContent = live && selectedCase
        ? `Live request: ${selectedCase.live_question}`
        : "";

    $("case-select").disabled = state.busy;
    $("condition-select").disabled = state.busy;
    $("recorded-mode").disabled = state.busy;
    $("live-mode").disabled =
        state.busy || !state.liveAvailable;

    $("live-token").disabled = state.busy;

    $("run-button").disabled =
        state.busy || !selectedCase;

    $("compare-button").disabled =
        state.busy || !selectedCase;
}

function setBusy(value) {
    state.busy = value;

    document.querySelector(".investigation-content")
        .setAttribute("aria-busy", String(value));

    updateControls();
}

function showPanel(id) {

    for (const name of [
        "empty-panel", "result-panel", "comparison-panel"
    ]) {
        $(name).hidden = name !== id;
    }
}

function focusHeading(id) {
    const heading = $(id);
    heading.tabIndex = -1;
    heading.focus({ preventScroll: false });
}

function citedReferences(result) {

    const response = result.response || {};

    return unique([
        ...(response.evidence_refs || []),
        ...(response.findings || []).flatMap(
            finding => finding.evidence_refs || []
        )
    ]);
}

function duration(result) {

    const value = result.elapsed_seconds;

    return typeof value === "number"
        && Number.isFinite(value)
        ? `${value.toFixed(2)}s`
        : "—";
}

function resultMetrics(result) {
    return [
        ["Evidence observed",
            unique(result.observed_record_ids).length],
        ["Evidence cited",
            citedReferences(result).length],
        ["Findings",
            (result.response.findings || []).length],
        ["Tool calls",
            result.tool_calls ?? "—"],
        [result.execution === "recorded" ? "Original run time" : "Execution time",
            duration(result)]
    ];
}

function dispositionBadge(value) {

    const badge = element(
        "span", readable(value), "disposition"
    );

    badge.dataset.disposition = value;

    return badge;
}

function recordButton(id, result) {

    const button = element(
        "button", id, "reference-button"
    );

    button.type = "button";

    button.setAttribute(
        "aria-label",
        `Inspect evidence ${id}, Condition ${result.condition}`
    );

    button.addEventListener("click", event => {
        openEvidence(id, result, event.currentTarget);
    });

    return button;
}

function referenceList(container, ids, result) {

    container.replaceChildren();

    const records = unique(ids);

    if (!records.length) {
        container.append(
            element("p", "No records referenced.", "muted")
        );
        return;
    }

    for (const id of records) {
        container.append(recordButton(id, result));
    }
}

function field(container, label, values) {

    const group = element("div", null, "field-block");

    group.append(
        element("div", label, "section-label")
    );

    const output = Array.isArray(values)
        ? unique(values).join(", ")
        : values;

    group.append(
        element("p", output ?? "Not reported")
    );

    container.append(group);
}

function bulletList(container, values, fallback) {

    container.replaceChildren();

    const entries = unique(values);

    for (const item of entries.length ? entries : [fallback]) {
        container.append(element("li", item));
    }
}

function renderMetrics(result) {

    $("metrics").replaceChildren();

    for (const [label, value] of resultMetrics(result)) {

        const card = element("div", null, "metric");

        card.append(
            element("dt", label),
            element("dd", value)
        );

        $("metrics").append(card);
    }
}

function renderAnalysis(result) {

    const response = result.response;

    const authority = $("authority-content");
    const action = $("action-content");
    const impact = $("impact-content");

    authority.replaceChildren();
    action.replaceChildren();
    impact.replaceChildren();

    field(authority, "Agent identities", response.agent_ids);
    field(authority, "Policy references", response.policy_refs);
    field(authority, "Delegation references", response.delegation_refs);
    field(authority, "Approval references", response.approval_refs);

    field(action, "Relevant events", response.event_ids);
    field(action, "Failure categories", response.failure_categories);

    field(impact, "Initiating event", response.origin_event_id);
    field(impact, "Affected events", response.affected_event_ids);
}

function renderFindings(result) {

    const container = $("findings");
    container.replaceChildren();

    const findings = result.response.findings || [];

    if (!findings.length) {
        container.append(
            element("p", "No findings were reported.", "muted")
        );
        return;
    }

    for (const finding of findings) {

        const article = element("article", null, "finding");

        article.append(
            element("h3", finding.finding_id),
            element("p", finding.statement)
        );

        article.append(
            element("p", "Supporting evidence", "section-label")
        );

        const references = element(
            "div", null, "reference-list"
        );

        referenceList(
            references,
            finding.evidence_refs,
            result
        );

        article.append(references);

        if ((finding.limitations || []).length) {

            article.append(
                element("p", "Finding limitations", "section-label")
            );

            const list = element("ul");

            bulletList(
                list,
                finding.limitations,
                "No limitations reported."
            );

            article.append(list);
        }

        container.append(article);
    }
}

function renderResult(result) {

    if (!result.response) {
        throw new Error("No validated investigation response was returned.");
    }

    state.currentResult = result;

    const response = result.response;

    $("result-title").textContent =
        `${result.case_id} — ${result.title}`;

    $("result-subtitle").textContent =
        `Condition ${result.condition} · ${
            result.execution === "live"
                ? "Live investigation"
                : "Original recorded benchmark"
        }`;

    $("disposition").textContent =
        readable(response.disposition);

    $("disposition").dataset.disposition =
        response.disposition;

    $("sufficiency").textContent =
        readable(response.evidence_sufficiency);

    $("summary").textContent =
        response.summary || "No summary reported.";

    renderMetrics(result);
    renderAnalysis(result);
    renderFindings(result);

    bulletList(
        $("limitations"),
        response.limitations,
        "No additional limitations were reported."
    );

    bulletList(
        $("next-steps"),
        response.recommended_next_steps,
        "No additional next steps were reported."
    );

    const technical = $("technical");
    technical.replaceChildren();

    field(technical, "Model", result.model);
    field(technical, "Harness version", result.harness_version);
    field(technical, "Prompt version", result.prompt_version);
    field(
        technical,
        "Decision iterations",
        String(result.decision_iterations ?? "Not reported")
    );
    field(technical, "Provenance", readable(result.provenance));

    referenceList(
        $("observed-records"),
        result.observed_record_ids,
        result
    );

    showPanel("result-panel");
}

function resetProgress() {

    for (const item of document.querySelectorAll(
        "#progress-list li"
    )) {
        item.classList.remove("is-active", "is-complete");
        item.removeAttribute("aria-current");
        item.querySelector(".stage-status").textContent =
            "Pending";
    }
}

function updateProgress(stage, message) {

    const activeIndex = stageOrder.indexOf(stage);

    if (activeIndex < 0) return;

    $("progress-panel").hidden = false;

    for (const item of document.querySelectorAll(
        "#progress-list li"
    )) {

        const index = stageOrder.indexOf(item.dataset.stage);

        item.classList.toggle("is-complete", index < activeIndex);
        item.classList.toggle("is-active", index === activeIndex);

        const label = item.querySelector(".stage-status");

        if (index < activeIndex) {
            label.textContent = "Complete";
        } else if (index === activeIndex) {
            label.textContent =
                stage === "review" ? "Required" : "In progress";
        } else {
            label.textContent = "Pending";
        }

        if (index === activeIndex) {
            item.setAttribute("aria-current", "step");
        } else {
            item.removeAttribute("aria-current");
        }
    }

    status(message);
}

async function loadRecorded(caseId, condition) {

    $("progress-panel").hidden = true;

    status("Loading recorded investigation...");

    const result = await getJSON(
        `/api/recorded/${encodeURIComponent(caseId)}/${
            encodeURIComponent(condition)
        }`
    );

    renderResult(result);

    status("Recorded investigation ready for human review.");

    focusHeading("result-title");
}

async function runLive(caseId, condition) {

    resetProgress();

    $("progress-panel").hidden = false;

    status("Requesting live investigation...");

    const response = await fetch("/api/live", {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "X-TraceLENS-Token": $("live-token").value
        },
        body: JSON.stringify({
            case_id: caseId,
            condition
        }),
        credentials: "same-origin"
    });

    if (!response.ok) {
        throw new Error(await responseError(response));
    }

    let deliveredResult = false;

    function processLine(line) {

        if (!line.trim()) return;

        const event = JSON.parse(line);

        if (event.event === "stage") {
            updateProgress(event.stage, event.message);
        }

        if (event.event === "result") {
            renderResult(event.result);
            deliveredResult = true;
        }

        if (event.event === "error") {
            throw new Error(event.message);
        }
    }

    if (response.body && response.body.getReader) {

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        let buffer = "";

        try {

            while (true) {

                const { done, value } = await reader.read();

                if (done) break;

                buffer += decoder.decode(
                    value, { stream: true }
                );

                const lines = buffer.split("\n");

                buffer = lines.pop() || "";

                for (const line of lines) {
                    processLine(line);
                }
            }

            buffer += decoder.decode();

            if (buffer.trim()) processLine(buffer);

        } finally {
            reader.releaseLock();
        }

    } else {

        const text = await response.text();

        for (const line of text.split("\n")) {
            processLine(line);
        }
    }

    if (!deliveredResult) {
        throw new Error(
            "No validated investigation result was received."
        );
    }

    status("Live investigation ready for human review.");

    focusHeading("result-title");
}


function renderComparisonMatrix(comparison) {

    const container = $("comparison-matrix");
    container.replaceChildren();

    const table = element("table", null, "comparison-table");

    table.setAttribute(
        "aria-label",
        "Comparison of recorded Conditions D and E"
    );

    const head = element("thead");
    const header = element("tr");

    for (const label of ["Measure", "D — Linked", "E — Unlinked"]) {
        const cell = element("th", label);
        cell.scope = "col";
        header.append(cell);
    }

    head.append(header);
    table.append(head);

    const body = element("tbody");

    const d = comparison.D;
    const e = comparison.E;

    const rows = [
        [
            "Disposition",
            d.response.disposition,
            e.response.disposition
        ],
        [
            "Evidence sufficiency",
            readable(d.response.evidence_sufficiency),
            readable(e.response.evidence_sufficiency)
        ],
        ...resultMetrics(d).map((item, index) => [
            item[0],
            item[1],
            resultMetrics(e)[index][1]
        ])
    ];

    for (const [label, left, right] of rows) {

        const row = element("tr");
        const heading = element("th", label);

        heading.scope = "row";
        row.append(heading);

        for (const value of [left, right]) {

            const cell = element("td");

            if (label === "Disposition") {
                cell.append(dispositionBadge(value));
            } else {
                cell.textContent = String(value);
            }

            row.append(cell);
        }

        body.append(row);
    }

    table.append(body);
    container.append(table);

    const shared = citedReferences(d).filter(
        id => citedReferences(e).includes(id)
    );

    const evidence = element(
        "details", null, "shared-evidence"
    );

    evidence.append(
        element(
            "summary",
            `Inspect shared cited evidence (${shared.length})`
        )
    );

    evidence.append(
        element(
            "p",
            "Open the same evidence identifier in both representations.",
            "muted"
        )
    );

    for (const id of shared) {

        const row = element(
            "div", null, "shared-reference-row"
        );

        const dButton = recordButton(id, d);
        const eButton = recordButton(id, e);

        dButton.textContent = "Condition D";
        eButton.textContent = "Condition E";

        row.append(
            element("strong", id),
            dButton,
            eButton
        );

        evidence.append(row);
    }

    container.append(evidence);
}

function renderComparison(comparison) {
    renderComparisonMatrix(comparison);

    const container = $("comparison-cards");

    container.replaceChildren();

    for (const condition of ["D", "E"]) {

        const result = comparison[condition];

        const card = element(
            "article", null, "comparison-card"
        );

        card.append(
            element(
                "h3",
                condition === "D"
                    ? "D — Explicitly linked"
                    : "E — Combined, unlinked"
            ),
            dispositionBadge(result.response.disposition)
        );


        const summaryDetails = element("details");

        summaryDetails.append(
            element("summary", "Read investigation summary"),
            element("p", result.response.summary)
        );

        card.append(summaryDetails);


        const button = element(
            "button", "Inspect full result", "button secondary"
        );

        button.type = "button";

        button.setAttribute(
            "aria-label",
            `Inspect full recorded Condition ${condition} result`
        );

        button.addEventListener("click", () => {

            $("condition-select").value = condition;
            $("recorded-mode").checked = true;

            updateControls();

            renderResult(result);

            status(
                `Recorded Condition ${condition} result loaded.`
            );

            focusHeading("result-title");
        });

        card.append(button);

        container.append(card);
    }

    showPanel("comparison-panel");
}

async function compareRecorded() {

    clearError();
    setBusy(true);
    $("progress-panel").hidden = true;

    try {

        const caseId = $("case-select").value;

        status("Loading paired recorded investigations...");

        const comparison = await getJSON(
            `/api/compare/${encodeURIComponent(caseId)}`
        );

        renderComparison(comparison);

        status(
            "Comparison ready. Both results are from the original benchmark."
        );

        focusHeading("comparison-title");

    } catch (error) {

        showError(error.message);

    } finally {
        setBusy(false);
    }
}


function renderReadablePayload(payload) {

    const container = $("evidence-readable");
    container.replaceChildren();

    const fields = element("dl", null, "record-fields");

    for (const [key, value] of Object.entries(payload || {})) {

        if (key === "record_id" || key === "record_type") {
            continue;
        }

        const row = element("div", null, "record-field");

        const displayed = value === null
            ? "Not recorded"
            : typeof value === "object"
                ? JSON.stringify(value, null, 2)
                : String(value);

        row.append(
            element("dt", readable(key)),
            element("dd", displayed)
        );

        fields.append(row);
    }

    container.append(fields);
}

async function openEvidence(recordId, result, opener) {

    const dialog = $("evidence-dialog");

    const sequence = ++state.evidenceSequence;

    if (!dialog.open) {

        state.evidenceOpener = opener;

        dialog.showModal();

        $("dialog-close").focus();
    }

    $("evidence-title").textContent = recordId;
    $("evidence-status").textContent = "Loading evidence...";
    $("evidence-details").replaceChildren();
    $("evidence-payload").textContent = "";
    $("evidence-readable").replaceChildren();
    $("raw-evidence").open = false;
    $("evidence-links").replaceChildren();

    try {

        const data = await getJSON(
            `/api/evidence/${
                encodeURIComponent(result.case_id)
            }/${
                encodeURIComponent(result.condition)
            }/${
                encodeURIComponent(recordId)
            }`
        );

        if (
            sequence !== state.evidenceSequence
            || !dialog.open
        ) return;

        const documentData = data.document;

        $("evidence-title").textContent =
            `${documentData.record_id} — ${
                readable(documentData.record_type)
            }`;

        const details = $("evidence-details");

        field(
            details,
            "Evidence representation",
            `Condition ${data.condition}`
        );

        field(
            details,
            "Observed in this investigation",
            unique(result.observed_record_ids).includes(recordId)
                ? "Yes" : "Not recorded"
        );

        field(
            details,
            "Cited in this investigation",
            citedReferences(result).includes(recordId)
                ? "Yes" : "No"
        );

        renderReadablePayload(documentData.payload);

        $("evidence-payload").textContent =
            JSON.stringify(documentData.payload, null, 2);

        const links = documentData.links || [];
        const linkContainer = $("evidence-links");

        if (!links.length) {

            linkContainer.append(
                element(
                    "p",
                    "No explicit relationship links in this record.",
                    "muted"
                )
            );

        } else {

            for (const link of links) {

                const group = element(
                    "div", null, "relationship"
                );

                group.append(
                    element(
                        "p",
                        readable(
                            link.relationship_type
                            || link.relation
                            || link.link_type
                            || link.relationship
                            || "Related evidence"
                        ),
                        "section-label"
                    )
                );

                if (link.target_record_id) {

                    group.append(
                        recordButton(
                            link.target_record_id,
                            result
                        )
                    );
                }

                linkContainer.append(group);
            }
        }

        $("evidence-status").textContent =
            "Scoped synthetic evidence record loaded.";

    } catch (error) {

        if (
            sequence === state.evidenceSequence
            && dialog.open
        ) {
            $("evidence-status").textContent = error.message;
        }
    }
}

$("dialog-close").addEventListener("click", () => {
    $("evidence-dialog").close();
});

$("evidence-dialog").addEventListener("close", () => {

    state.evidenceSequence++;

    if (
        state.evidenceOpener
        && state.evidenceOpener.isConnected
    ) {
        state.evidenceOpener.focus();
    }
});

$("investigation-form").addEventListener(
    "submit",
    async event => {

        event.preventDefault();

        if (state.busy) return;

        clearError();

        setBusy(true);

        const caseId = $("case-select").value;
        const condition = $("condition-select").value;

        showPanel("empty-panel");

        try {

            if (executionMode() === "live") {
                await runLive(caseId, condition);
            } else {
                await loadRecorded(caseId, condition);
            }

        } catch (error) {

            showError(error.message);

        } finally {

            setBusy(false);
        }
    }
);

$("compare-button").addEventListener(
    "click",
    compareRecorded
);

$("case-select").addEventListener("change", updateControls);
$("recorded-mode").addEventListener("change", updateControls);
$("live-mode").addEventListener("change", updateControls);

async function initialize() {

    setBusy(true);

    try {

        const data = await getJSON("/api/cases");

        state.liveAvailable = Boolean(data.live_enabled);

        const select = $("case-select");

        select.replaceChildren();

        for (const item of data.cases) {

            state.cases.set(item.case_id, item);

            const option = element(
                "option",
                `${item.case_id} — ${item.title}`
            );

            option.value = item.case_id;

            select.append(option);
        }

        status("Workspace ready. Select a synthetic case.");

    } catch (error) {

        showError("Unable to load the synthetic case catalog.");

    } finally {

        setBusy(false);
    }
}

initialize();
