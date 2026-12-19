# TraceLENS Frontend Design System

## Design objective

Create an investigator-centered, accessible, responsive
security assurance workspace rather than a developer-only
observability dashboard.

Target a 3–5x improvement in usability relative to a
comparable raw trace-review workflow. Validate this objective
through measured user tasks before claiming achievement.

## Competitive design references

- LangSmith: execution tracing and observability.
- Arize Phoenix: evaluation and experiment comparison.
- Datadog: operational metrics and workflow visibility.
- Microsoft Sentinel: evidence-centered investigation.

Preserve useful interaction patterns while maintaining
an original TraceLENS visual identity.

## Color palette

| Token | Hex | Purpose |
|---|---|---|
| Deep ocean | #123B40 | Primary text |
| Marine teal | #006D68 | Primary actions |
| Pacific blue | #056A89 | Informational elements |
| Sea glass | #A5DFD0 | Highlights |
| Pearl mint | #F2FAF8 | Page backgund |
| Pure white | #FFFFFF | Work surfaces |
| Slate teal | #49656B | Secondary text |
| Conforms | #17634F | Supported conformity |
| Violation | #9B2941 | Identified violation |
| Indeterminate | #8A4B0C | Insufficient evidence |

## Information architecture

- Investigation configuration.
- Recorded and gated live execution modes.
- Evidence representation selection and comparison.
- Truthful investigation progress.
- Investigation disposition and evidence sufficiency.
- Authority, Action, and Impact analysis.
- Findings with evidence references.
- Evidence limitations and recommended next steps.
- Human review requirement.
- Expandable operational and technical details.

## Accessibility

- Target WCAG 2.2 AA.
- Semantic HTML and appropriate ARIA labels.
- Keyboard-accessible interaction.
- Visible focus indicators.
- Accessible status announcements.
- Minimum 4.5:1 normal-text contrast.
- Color-independent status communication.
- Reduced-motion support.
- Responsive mobile and laptop layouts.

## Usability acceptance objectives

- Reach an investigation result in three interactions or fewer.
- Access supporting evidence directly from findings.
- Compare equivalent evidence conditions efficiently.
- Show actual progress without invented percentages.
- Distinguish recorded and live investigation results.
- Preserve clear human decision authority.
- Provide understandable error messages.
- Avoid horizontal scrolling on mobile.
- Validate usability improvement through comparative testing.

## Safety constraints

- Curated synthetic investigation scenarios only.
- No arbitrary confidential data submission.
- Recorded investigations available without API consumption.
- Live execution restricted by access and resource controls.
- Evaluation ground truth excluded from investigation access.
- No autonomous consequential remediation.

