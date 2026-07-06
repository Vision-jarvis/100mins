# 100mins — Gen-AI Email Suggested-Response System

Built in 100 minutes for the Hiver open challenge: given an incoming customer email, generate a suggested reply grounded in a dataset of past email→reply pairs — and, the core of the challenge, **measure how accurate each generated reply actually is**.

The commit history of this repo is the honest timeline of the build.

## How to run

```bash
pip install -r requirements.txt
cp .env.example .env          # put your OpenRouter API key in .env

python data/generate_dataset.py    # rebuild the dataset (deterministic, no API needed)
python run_pipeline.py             # generate 12 replies, score them, run calibration (~48 LLM calls)
python run_pipeline.py --skip-calibration   # faster variant
```

No API key? The full output of a real run is committed: [`results/responses.json`](results/responses.json) and [`results/report.md`](results/report.md).

Model: `cohere/north-mini-code:free` via OpenRouter (a reasoning model — the client in `src/llm.py` handles its empty-content-on-small-token-budget quirk and free-tier rate limits).

## 1. The dataset (`data/`)

Synthetic customer-support corpus for **Flowdesk**, a fictional shared-inbox SaaS (deliberately close to Hiver's domain).

- **`knowledge_base.md`** — ground-truth company policies (prices, refund windows, SLAs, limits). The single source of truth used both to *generate* replies and to *evaluate* them. This is the key design decision: it gives evaluation something **objective** to check against.
- **`train.jsonl`** — 72 email→reply pairs: 24 hand-authored scenarios across 8 categories (billing, refund, bug report, feature request, account access, cancellation, how-to, pricing), each instantiated with 3 customer personas. This is the retrieval pool.
- **`test.jsonl`** — 12 held-out cases. **Deliberately distinct scenarios** — never persona-variants of a train scenario — so retrieval can't trivially copy the right answer and scores aren't inflated by leakage. Each case carries evaluation hooks authored together with the data:
  - `must_include`: facts a correct reply must convey ("30-day window has passed", "no pause option exists")
  - `must_not`: known-harmful failure modes ("promising a refund the policy forbids", "committing to a roadmap date")

**Why synthetic, and honesty about it:** real support email is private, and 100 minutes doesn't allow licensing/cleaning a public corpus. Synthetic data modeled on standard support-ticket taxonomies is representative in *structure* (intents, multi-part questions, angry escalations, policy-edge cases) but not in *messiness* (typos, threads, attachments, ambiguity). That's the main limitation of the numbers below, and I'd rather state it than hide it. The upside of owning the data: every test case has controlled ground truth, which makes rigorous evaluation possible at all.

## 2. The generator (`src/generate.py`, `src/retrieval.py`)

**RAG + few-shot prompting:**

1. TF-IDF retrieval (scikit-learn, bigrams) finds the top-3 most similar past emails, skipping persona-duplicates so examples are diverse.
2. The prompt = system persona + the **full policy knowledge base** (facts come from ground truth, not model memory) + the 3 retrieved (email → reply) pairs as few-shot examples (tone and structure come from how this team actually writes) + the new email.

**Trade-offs considered:**
- *Fine-tuning*: off the table at this dataset size and timescale; also freezes style into weights where a KB edit should be enough.
- *Zero-shot prompting*: ignores the dataset entirely — the challenge is to learn from past replies.
- *Embeddings vs TF-IDF*: embeddings retrieve better on paraphrase, but need a model download or paid API; TF-IDF is deterministic, instant, and at 72 docs the quality difference is small. The `Retriever` interface is one function — swappable later.

## 3. The accuracy system (`src/evaluate.py`) — the core

### What "accurate" means for a suggested reply

Exact match is useless and even semantic similarity to the reference is wrong as a primary metric: **many different replies are equally correct**, and a reply can be 0.9-similar to the reference while flipping the one fact that matters ("within the 30-day window" → "past the 30-day window"). Instead, a reply is accurate when it:

1. states only true policy facts (**grounding**),
2. covers everything the customer asked (**completeness**),
3. stays on this customer's actual situation (**relevance**),
4. sounds like a professional support agent (**tone**),
5. conveys the specific facts this situation requires (**must_include coverage**),
6. avoids known-harmful moves (**must_not violations**).

### The metrics

| Component | How it's measured | Weight |
|---|---|---|
| Grounding | LLM judge (temp 0) against the knowledge base, reason required | 0.25 |
| Fact coverage | Judge checks each `must_include` item semantically (paraphrase counts) | 0.25 |
| Completeness | LLM judge, 1–5 rubric | 0.20 |
| Relevance | LLM judge, 1–5 rubric | 0.15 |
| Tone | LLM judge, 1–5 rubric | 0.15 |
| `must_not` violation | Hard ×0.5 penalty on the composite | gate |
| Reference similarity | TF-IDF cosine vs human reply — **reported, never scored** | 0 |

Composite ∈ [0, 100]. Grounding + fact coverage carry **half the weight** deliberately: a factually wrong reply is the worst outcome for a support team — it creates follow-up tickets and broken promises — while a slightly stiff tone is editable in one pass. The `must_not` gate is multiplicative because some failures (promising a forbidden refund) aren't averaged away by good grammar.

### How I validate the metric measures quality, not just produces a number

**Perturbation calibration** (`run_pipeline.py`, results in `results/report.md`): take the 12 known-good human reference replies and deliberately corrupt them four ways — each corruption a *specific, known* defect:

- `wrong_facts` — policy numbers swapped, invented discount injected → grounding must drop
- `incomplete` — reply truncated after the first point → completeness must drop
- `rude` — same facts, hostile delivery → tone must drop
- `generic` — polite boilerplate ignoring the question → relevance + fact coverage must collapse

A trustworthy metric must (a) score references high, (b) score every corruption lower, and (c) show the damage **in the matching dimension** — proving it detects *what* is wrong, not just *that* something is off. The calibration table in [`results/report.md`](results/report.md) shows exactly this separation. That's the validation: the metric is tested against ground truth of known quality, the same way you'd test any classifier.

**Known limitations, stated honestly:**
- The judge is the same model family as the generator → self-preference bias risk. Mitigations: rubric anchors, temperature 0, required reasons, and the deterministic fact-checklist carrying half the weight; the calibration experiment shows the judge does punish bad replies. With more time: a second judge from a different family, and human-agreement spot checks.
- 12 test cases is a smoke-test-sized sample; per-category means are directional.
- `must_include` lists were authored with the dataset — they measure what I decided matters. In production you'd validate against ticket-reopen rates and agent edit-distance on accepted suggestions.

### Reporting

- **Per-response** (`results/responses.json`): composite, all four dimension scores *with the judge's reasons*, per-fact coverage, must_not flags, retrieved examples, reference similarity.
- **Overall** (`results/report.md`): system score, per-category breakdown, the calibration table, and the 3 worst responses with per-dimension diagnosis — because an eval system you can't debug from is a dashboard, not a tool.

## Results snapshot (committed run)

**Overall system score: 93.3 / 100** over the 12 held-out test emails (full detail in [`results/report.md`](results/report.md)).

Calibration — known-good references vs deliberately corrupted replies:

| Reply set | n | Composite | Grounding | Completeness | Relevance | Tone | Fact coverage |
|---|---|---|---|---|---|---|---|
| reference | 12 | **86.5** | 3.8 | 4.7 | 4.9 | 5.0 | 100% |
| wrong_facts | 3 | **53.3** | **1.7** | 4.0 | 2.7 | 4.0 | 67% |
| incomplete | 3 | **58.6** | 5.0 | **2.0** | 3.7 | 3.0 | 44% |
| rude | 3 | **65.4** | 2.3 | 4.7 | 4.7 | **1.0** | 100% |
| generic | 3 | **25.0** | 5.0 | **1.0** | **1.0** | 1.0 | **0%** |

Every corruption drops the composite, and the damage lands in the matching dimension (bolded) — the metric detects *what* is wrong, not just *that* something is wrong.

Two honest observations from this run, which matter more than the headline number:

1. **Generated replies (93.3) out-scored the human references (86.5).** That does not mean the generator beats a human — it means the generator writes in exactly the style the rubric rewards, and an LLM judge is mildly lenient toward LLM-shaped text. This is precisely why the calibration experiment exists: trust the *separation* between known-good and known-bad, not the absolute number.
2. **Dimensions aren't perfectly independent.** The `rude` perturbation also dented the grounding score (2.3) even though its facts were untouched — a halo effect in the judge. A production version would score dimensions in separate judge calls to decorrelate them.

## How AI tools were used

Built pair-programming with **Claude Code** (Claude Fable 5): architecture and evaluation design decisions were discussed and made explicitly, Claude wrote code and dataset content under my direction, and every component was smoke-tested live during the build (the model's empty-content reasoning quirk and Windows console encoding issue were found and fixed this way). Runtime LLM calls (generation + judging) go through OpenRouter's `cohere/north-mini-code:free`.
