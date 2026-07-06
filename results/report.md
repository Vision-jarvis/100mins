# Evaluation Report

**Overall system score: 93.3 / 100** (mean composite over 12 held-out test emails)

Mean reference similarity (secondary signal, not part of the score): 0.380

## Per-response scores

| id | category | composite | grounding | completeness | relevance | tone | facts | ref-sim |
|---|---|---|---|---|---|---|---|---|
| test-01 | billing | **93.8** | 5 | 5 | 5 | 5 | 75% | 0.285 |
| test-02 | refund | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.293 |
| test-03 | bug_report | **81.7** | 5 | 3 | 5 | 5 | 67% | 0.35 |
| test-04 | feature_request | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.281 |
| test-05 | account_access | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.526 |
| test-06 | cancellation | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.376 |
| test-07 | how_to | **76.2** | 2 | 4 | 5 | 5 | 100% | 0.508 |
| test-08 | pricing | **91.7** | 5 | 5 | 5 | 5 | 67% | 0.433 |
| test-09 | refund | **95.0** | 5 | 4 | 5 | 5 | 100% | 0.437 |
| test-10 | complaint | **90.0** | 5 | 3 | 5 | 5 | 100% | 0.253 |
| test-11 | how_to | **91.7** | 5 | 5 | 5 | 5 | 67% | 0.406 |
| test-12 | security | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.412 |

## By category

| category | mean composite | n |
|---|---|---|
| account_access | 100.0 | 1 |
| billing | 93.8 | 1 |
| bug_report | 81.7 | 1 |
| cancellation | 100.0 | 1 |
| complaint | 90.0 | 1 |
| feature_request | 100.0 | 1 |
| how_to | 84.0 | 2 |
| pricing | 91.7 | 1 |
| refund | 97.5 | 2 |
| security | 100.0 | 1 |

## Metric calibration (does the metric measure quality?)

Human reference replies (known-good) vs deliberately corrupted replies (known-bad).
A valid metric scores references high and each corruption low — in the matching dimension:

| Reply set | n | Composite | Grounding | Completeness | Relevance | Tone | Fact coverage |
|---|---|---|---|---|---|---|---|
| reference | 12 | **86.5** | 3.8 | 4.7 | 4.9 | 5.0 | 100% |
| wrong_facts | 3 | **53.3** | 1.7 | 4.0 | 2.7 | 4.0 | 67% |
| incomplete | 3 | **58.6** | 5.0 | 2.0 | 3.7 | 3.0 | 44% |
| rude | 3 | **65.4** | 2.3 | 4.7 | 4.7 | 1.0 | 100% |
| generic | 3 | **25.0** | 5.0 | 1.0 | 1.0 | 1.0 | 0% |

## Worst responses (diagnosis)

### test-07 (how_to) — 76.2

- **grounding 2/5** — Reply includes invented feature details: it claims automation rules can assign emails to specific agents and that Zapier can be used for round‑robin cycling. These actions are not described in the knowledge base, making the reply not fully consistent with ground truth.
- **completeness 4/5** — Addresses the customer's request for auto‑assignment, explains lack of built‑in round‑robin, provides steps for using automation rules, mentions plan upgrade, offers Zapier alternative, and requests needed details for follow‑up. All questions are covered.
- **relevance 5/5** — Reply is directly focused on the customer's need for automatic email assignment and does not contain generic filler or off‑topic content.
- **tone 5/5** — Warm, professional greeting, clear acknowledgment, concise steps, concrete next steps, and proper sign‑off as required.

### test-03 (bug_report) — 81.7

- **grounding 5/5** — All factual claims align with the knowledge base; no invented policies or dates. The response respects the 24‑hour first‑response SLA and correctly notes CSV export is available on Growth.
- **completeness 3/5** — Provides troubleshooting steps (date range, filters) and promises investigation, but does not explicitly acknowledge the compliance urgency or reference the status page, missing two must‑include points.
- **relevance 5/5** — Directly addresses the customer's empty CSV export issue and its impact on compliance; no off‑topic content.
- **tone 5/5** — Warm, professional, greets by name, acknowledges the issue, gives concrete next steps, and signs off as "Alex — Flowdesk Support."
- **missed facts:** acknowledges urgency/compliance

### test-10 (complaint) — 90.0

- **grounding 5/5** — All factual statements align with the knowledge base; no invented policies or dates.
- **completeness 3/5** — Addresses the lack of response and outlines next steps, but does not mention the 12‑seat billing detail or the threat to switch, which are key parts of the request.
- **relevance 5/5** — Directly tackles the customer's issue of unanswered messages and broken analytics.
- **tone 5/5** — Warm, professional, apologetic tone with clear next steps and proper sign‑off.
