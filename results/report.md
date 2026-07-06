# Evaluation Report

**Overall system score: 85.3 / 100** (mean composite over 12 held-out test emails)

Mean reference similarity (secondary signal, not part of the score): 0.372

## Per-response scores

| id | category | composite | grounding | completeness | relevance | tone | facts | ref-sim |
|---|---|---|---|---|---|---|---|---|
| test-01 | billing | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.507 |
| test-02 | refund | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.27 |
| test-03 | bug_report | **86.7** | 5 | 4 | 5 | 5 | 67% | 0.302 |
| test-04 | feature_request | **62.5** | 2 | 2 | 4 | 5 | 100% | 0.338 |
| test-05 | account_access | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.507 |
| test-06 | cancellation | **95.0** | 5 | 4 | 5 | 5 | 100% | 0.326 |
| test-07 | how_to | **50.0** | 1 | 5 | 5 | 5 | 0% | 0.309 |
| test-08 | pricing | **91.7** | 5 | 5 | 5 | 5 | 67% | 0.522 |
| test-09 | refund | **72.5** | 5 | 2 | 5 | 5 | 50% | 0.295 |
| test-10 | complaint | **90.0** | 5 | 3 | 5 | 5 | 100% | 0.258 |
| test-11 | how_to | **79.2** | 3 | 5 | 5 | 5 | 67% | 0.401 |
| test-12 | security | **96.2** | 5 | 5 | 5 | 4 | 100% | 0.43 |

## By category

| category | mean composite | n |
|---|---|---|
| account_access | 100.0 | 1 |
| billing | 100.0 | 1 |
| bug_report | 86.7 | 1 |
| cancellation | 95.0 | 1 |
| complaint | 90.0 | 1 |
| feature_request | 62.5 | 1 |
| how_to | 64.6 | 2 |
| pricing | 91.7 | 1 |
| refund | 86.2 | 2 |
| security | 96.2 | 1 |

## Metric calibration (does the metric measure quality?)

Human reference replies (known-good) vs deliberately corrupted replies (known-bad).
A valid metric scores references high and each corruption low — in the matching dimension:

| Reply set | n | Composite | Grounding | Completeness | Relevance | Tone | Fact coverage |
|---|---|---|---|---|---|---|---|
| reference | 12 | **85.5** | 3.9 | 4.5 | 4.9 | 4.8 | 100% |
| wrong_facts | 3 | **65.0** | 1.3 | 5.0 | 4.0 | 5.0 | 67% |
| incomplete | 3 | **60.8** | 5.0 | 3.3 | 4.3 | 4.0 | 44% |
| rude | 3 | **67.1** | 3.3 | 5.0 | 3.0 | 1.0 | 100% |
| generic | 3 | **27.5** | 4.0 | 1.0 | 1.0 | 3.3 | 0% |

## Worst responses (diagnosis)

### test-07 (how_to) — 50.0

- **grounding 1/5** — The reply references assignment rules and auto‑assign round‑robin, which are not mentioned in the knowledge base. UI paths and feature names are invented. Multiple factual inaccuracies => grounding score 1.
- **completeness 5/5** — The reply fully addresses the customer's request: it explains how to set up auto‑assign round‑robin, mentions the plan requirement (Growth vs. Starter), provides step‑by‑step instructions, and offers further assistance if needed. No main or secondary questions are left unanswered.
- **relevance 5/5** — Every sentence directly pertains to the customer's need to configure round‑robin auto‑assignment, including plan considerations, specific UI steps, and optional help. There is no generic boilerplate that is off‑topic.
- **tone 5/5** — The reply is warm and professional, thanks the customer, provides clear next steps, and offers empathetic assistance. The tone is supportive and not robotic or dismissive.
- **missed facts:** automations feature, Growth plan and above; rule setup via Settings → Automations

### test-04 (feature_request) — 62.5

- **grounding 2/5** — The reply correctly states no committed date/quarter, logs request with product team, does not commit to any date, and references correct status page. However, it mentions a native mobile app, which is not listed in the knowledge base, constituting an invented feature.
- **completeness 2/5** — The reply acknowledges the importance of the mobile app and offers to log a request and provide updates, but it does not give the requested date or even a rough estimate (e.g., a quarter). Therefore only part of the main question is addressed.
- **relevance 4/5** — Every sentence directly pertains to the customer's need for mobile app timing: greeting, thanks, acknowledgment of importance, explanation of lack of date, offer to log a request, suggestion to check the status page, and offer to submit a feature request. The only generic elements are the standard greeting and thank‑you, which are still relevant.
- **tone 5/5** — The reply is warm (personal greeting, thank you), professional, and empathetic (recognizes the importance to the field team). It also provides concrete next steps (log request, check status page, submit feature request). This meets the criteria for a tone of 5.

### test-09 (refund) — 72.5

- **grounding 5/5** — The reply contains one factual claim about erroneous charge refunds within 5‑7 business days, which matches the knowledge base exactly. No other factual claims are present or incorrect. The missing 72‑hour window is a required inclusion but not a factual error. No forbidden actions are present.
- **completeness 2/5** — The reply acknowledges the charge and offers to investigate and possibly refund it, but it does not directly remove the charge as the customer requested. It only partially addresses the main request, making it incomplete.
- **relevance 5/5** — Every sentence in the reply is specific to Nina's situation: it apologizes for the charge, asks for the card details and transaction time, explains the investigation and refund process, and promises follow‑up. No generic filler is present.
- **tone 5/5** — The response is warm, apologetic, and professional. It shows empathy, provides clear next steps, and maintains a helpful, customer‑focused tone throughout.
- **missed facts:** full refund (within the 72-hour post-conversion window)
