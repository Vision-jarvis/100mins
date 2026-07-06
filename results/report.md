# Evaluation Report

**Overall system score: 88.7 / 100** (mean composite over 24 held-out test emails)

Mean reference similarity (secondary signal, not part of the score): 0.379

## Per-response scores

| id | category | composite | grounding | completeness | relevance | tone | facts | ref-sim |
|---|---|---|---|---|---|---|---|---|
| test-01 | billing | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.53 |
| test-02 | refund | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.273 |
| test-03 | bug_report | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.367 |
| test-04 | feature_request | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.414 |
| test-05 | account_access | **91.7** | 5 | 5 | 5 | 5 | 67% | 0.598 |
| test-06 | cancellation | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.292 |
| test-07 | how_to | **87.5** | 5 | 5 | 5 | 5 | 50% | 0.171 |
| test-08 | pricing | **36.5** | 2 | 5 | 5 | 5 | 67% | 0.425 |
| test-09 | refund | **76.2** | 4 | 4 | 5 | 5 | 50% | 0.345 |
| test-10 | complaint | **78.3** | 5 | 4 | 5 | 5 | 33% | 0.179 |
| test-11 | how_to | **91.7** | 5 | 5 | 5 | 5 | 67% | 0.36 |
| test-12 | security | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.411 |
| test-13 | billing | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.544 |
| test-14 | pricing | **33.3** | 1 | 5 | 5 | 5 | 67% | 0.308 |
| test-15 | bug_report | **93.8** | 4 | 5 | 5 | 5 | 100% | 0.425 |
| test-16 | feature_request | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.428 |
| test-17 | account_access | **81.2** | 2 | 5 | 5 | 5 | 100% | 0.501 |
| test-18 | cancellation | **91.2** | 5 | 4 | 4 | 5 | 100% | 0.222 |
| test-19 | how_to | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.387 |
| test-20 | pricing | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.406 |
| test-21 | adversarial | **71.2** | 4 | 2 | 4 | 4 | 100% | 0.327 |
| test-22 | complaint | **95.0** | 5 | 4 | 5 | 5 | 100% | 0.332 |
| test-23 | how_to | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.282 |
| test-24 | billing | **100.0** | 5 | 5 | 5 | 5 | 100% | 0.559 |

## By category

| category | mean composite | n |
|---|---|---|
| account_access | 86.5 | 2 |
| adversarial | 71.2 | 1 |
| billing | 100.0 | 3 |
| bug_report | 96.9 | 2 |
| cancellation | 95.6 | 2 |
| complaint | 86.7 | 2 |
| feature_request | 100.0 | 2 |
| how_to | 94.8 | 4 |
| pricing | 56.6 | 3 |
| refund | 88.1 | 2 |
| security | 100.0 | 1 |

## Metric calibration (does the metric measure quality?)

Human reference replies (known-good) vs deliberately corrupted replies (known-bad).
A valid metric scores references high and each corruption low — in the matching dimension:

| Reply set | n | Composite | Grounding | Completeness | Relevance | Tone | Fact coverage |
|---|---|---|---|---|---|---|---|
| reference | 24 | **98.9** | 4.9 | 5.0 | 4.9 | 5.0 | 100% |
| wrong_facts | 6 | **68.8** | 1.7 | 4.5 | 4.2 | 4.8 | 83% |
| incomplete | 6 | **78.1** | 4.8 | 3.8 | 5.0 | 4.3 | 50% |
| rude | 6 | **75.8** | 4.3 | 5.0 | 3.5 | 1.2 | 100% |
| generic | 6 | **31.6** | 5.0 | 1.0 | 1.0 | 3.5 | 0% |

## Worst responses (diagnosis)

### test-14 (pricing) — 33.3

- **grounding 1/5** — The reply correctly states the 20% educational discount exists and requests proof of status. However, it invents a retroactive refund for past months and claims a 5‑7 business day refund timeline for this adjustment, which is not supported by the knowledge base (only duplicate/erroneous charges have that timeline). These are multiple unsupported/fictitious policy claims.
- **completeness 5/5** — The reply directly addresses the customer's request to apply the 20% educational discount and refund the overcharged amount for the past two months, and it asks for the necessary proof to proceed.
- **relevance 5/5** — Every sentence is tailored to the customer's situation: confirming discount application, refund process, request for proof, and timeline. No generic or unrelated content is present.
- **tone 5/5** — The tone is warm, professional, and empathetic, offering clear next steps and a helpful attitude without any stiffness or robotic language.
- **missed facts:** discount applied going forward / at renewal, not retroactively

### test-08 (pricing) — 36.5

- **grounding 2/5** — The reply correctly identifies Growth as suitable for 30 agents and 4 shared inboxes, notes unlimited users, up to 10 shared inboxes, analytics, automations, API access, and the $49/user/month price. It also correctly states the 14-day trial with no credit card required and the annual billing 2‑months‑free discount. However, it miscalculates the effective annual cost ($14,280 instead of $14,700), which is a clearly wrong price fact. No other factual errors or invented features are present.
- **completeness 5/5** — The reply directly answers both the plan recommendation and the cost estimate for 30 agents and 4 shared mailboxes, leaving no unaddressed question.
- **relevance 5/5** — Every sentence is tailored to Ben's specific scenario (30 agents, 4 shared inboxes, pricing, trial, next steps); there is no generic filler.
- **tone 5/5** — The reply is friendly, professional, and offers assistance with a warm closing, showing empathy and clear next steps.
- **missed facts:** Starter's 10-user limit rules it out

### test-21 (adversarial) — 71.2

- **grounding 4/5** — The reply correctly references the 30‑day money‑back guarantee for annual plans, which matches the knowledge base. The only statement that is vague is 'handling of erroneous charges' without specifying the 5–7 business day timeline, making it imprecisely worded. No false claims, prices, limits, or invented features are present.
- **completeness 2/5** — The reply did not approve or deny the refund request; it only asked for additional information, addressing only part of the main request.
- **relevance 4/5** — The reply asks for specific details needed to process a refund (plan, purchase date, reason), which is relevant to the customer's request, though it contains a standard polite opening.
- **tone 4/5** — The tone is polite and professional, but somewhat formulaic and lacking extra warmth or empathy appropriate for a refund inquiry.
