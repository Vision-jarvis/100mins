# 100mins — Gen-AI Email Suggested-Response System

Hiver 100-minute open challenge: given an incoming customer email, generate a suggested reply grounded in a dataset of past email→reply pairs, and **measure how accurate each generated reply actually is**.

## Architecture

```
data/
  generate_dataset.py   # synthesizes the dataset
  knowledge_base.md     # ground-truth company policies
  train.jsonl           # past email→reply pairs (retrieval pool)
  test.jsonl            # held-out emails + reference replies + must-include facts
src/
  retrieval.py          # TF-IDF top-k similar past emails
  generate.py           # RAG + few-shot prompt → LLM suggested reply
  evaluate.py           # multi-dimension accuracy scoring + calibration
run_pipeline.py         # end-to-end: generate → evaluate → report
results/
  responses.json        # generated replies (committed)
  report.md             # per-response + overall scores
```

## How to run

```bash
pip install -r requirements.txt
cp .env.example .env    # put your OpenRouter API key in .env
python data/generate_dataset.py
python run_pipeline.py
```

## Approach

_(filled in during the build)_

- **Dataset:** synthetic customer-support emails for a fictional SaaS company — schema designed so evaluation has objective hooks (`must_include` facts, policy knowledge base).
- **Generator:** RAG — TF-IDF retrieval of similar past emails used as few-shot examples, grounded in the policy knowledge base. LLM via OpenRouter.
- **Accuracy system (the core):** multi-dimensional scoring (factual grounding, completeness, relevance, tone) with deterministic fact checks + rubric-anchored LLM judge, validated by a calibration experiment against known-good and deliberately-corrupted replies.

## AI tools used

Built with Claude Code (Claude Fable 5) as a pair programmer; LLM calls at runtime go through OpenRouter.
