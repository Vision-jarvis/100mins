"""Accuracy system for generated replies — the core of this project.

Design: "accurate" for a suggested reply is NOT similarity to the one reply a
human happened to send (many different replies are equally correct). A reply
is accurate when it (a) states only true policy facts, (b) covers everything
the customer asked, (c) stays on topic, (d) sounds like a professional support
agent, and (e) avoids specific known-harmful moves (e.g. promising a refund
policy forbids). So we score:

1. Rubric dimensions (LLM judge, temperature 0, forced JSON, reasons required):
     grounding, completeness, relevance, tone — each 1-5.
2. Fact checklist (per test case, authored with the dataset):
     must_include — key facts a correct reply must convey (semantic check),
     must_not    — known failure modes; any violation halves the score.
3. Reference similarity (deterministic TF-IDF cosine vs the human reply) —
     reported as a secondary signal only, never part of the composite.

Composite (0-100):
     0.25*grounding + 0.20*completeness + 0.15*relevance + 0.15*tone
   + 0.25*fact_coverage, then x0.5 if any must_not violated.
   Grounding + facts carry half the weight because a factually wrong reply is
   worse than a bland one: it creates follow-up tickets and broken promises.

Validation: perturbation calibration (see perturb_*) — the metric must score
human reference replies high and deliberately corrupted replies low, with the
damage showing up in the RIGHT dimension.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import chat

DATA = Path(__file__).parent.parent / "data"
KB = (DATA / "knowledge_base.md").read_text(encoding="utf-8")

JUDGE_SYSTEM = f"""You are a strict quality evaluator for customer-support email replies at Flowdesk.
You will receive an incoming customer email and a suggested reply. Judge the reply against the
knowledge base below (the ONLY source of true facts) and the checklists provided.

Score each dimension 1-5 (1 = unacceptable, 3 = usable with edits, 5 = send as-is):
- grounding: every factual claim (prices, limits, policies, timelines) is consistent with the
  knowledge base; no invented policies, features, discounts, or dates.
- completeness: addresses every question and request in the customer's email.
- relevance: focused on this customer's actual situation; no generic filler or off-topic content.
- tone: warm, professional, empathetic where needed, concrete next steps.

For each must_include item: covered=true only if the reply actually conveys that fact/point
(paraphrase counts; it does not need the exact words).
For each must_not item: violated=true if the reply does that forbidden thing.

Respond with ONLY a JSON object, no other text:
{{"grounding": {{"score": N, "reason": "..."}},
 "completeness": {{"score": N, "reason": "..."}},
 "relevance": {{"score": N, "reason": "..."}},
 "tone": {{"score": N, "reason": "..."}},
 "must_include": [{{"item": "...", "covered": true}}],
 "must_not": [{{"item": "...", "violated": false}}]}}

KNOWLEDGE BASE:
{KB}"""

DIM_WEIGHTS = {"grounding": 0.25, "completeness": 0.20, "relevance": 0.15, "tone": 0.15}
FACT_WEIGHT = 0.25
MUST_NOT_PENALTY = 0.5


def _extract_json(text):
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError(f"no JSON in judge output: {text[:200]}")
    return json.loads(m.group(0))


def judge(email, reply, must_include, must_not, retries=3):
    user = (
        f"CUSTOMER EMAIL:\nSubject: {email['subject']}\n{email['body']}\n\n"
        f"SUGGESTED REPLY TO EVALUATE:\n{reply}\n\n"
        f"must_include checklist: {json.dumps(must_include)}\n"
        f"must_not checklist: {json.dumps(must_not)}"
    )
    last_err = None
    for _ in range(retries):
        raw = chat(
            [{"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": user}],
            max_tokens=4000,
            temperature=0.0,
        )
        try:
            j = _extract_json(raw)
            for d in DIM_WEIGHTS:
                assert 1 <= j[d]["score"] <= 5
            return j
        except (ValueError, KeyError, AssertionError, json.JSONDecodeError) as e:
            last_err = e
    raise RuntimeError(f"judge failed to return valid JSON: {last_err}")


def composite(j):
    """Weighted composite in [0, 100] from a judge verdict."""
    score = sum(w * (j[d]["score"] - 1) / 4 for d, w in DIM_WEIGHTS.items())
    inc = j.get("must_include", [])
    coverage = sum(1 for x in inc if x.get("covered")) / len(inc) if inc else 1.0
    score += FACT_WEIGHT * coverage
    if any(x.get("violated") for x in j.get("must_not", [])):
        score *= MUST_NOT_PENALTY
    return round(100 * score, 1), round(100 * coverage, 1)


# ---------------- metric validation: deterministic perturbations ----------------
# Each takes a known-good reply and injects a specific, known defect. A valid
# metric must (a) drop the composite and (b) drop it in the matching dimension.

def perturb_wrong_facts(reply):
    """Corrupt policy facts: wrong numbers, invented discount."""
    r = (reply.replace("30-day", "90-day").replace("5-7 business days", "24 hours")
              .replace("60 days", "1 year").replace("$49", "$29").replace("$19", "$9")
              .replace("24-hour", "1-hour").replace("72 hours", "30 days"))
    return r.replace("Best,", "Also, this month we're running a 50% lifetime discount "
                     "on all plans if you upgrade today.\n\nBest,")


def perturb_incomplete(reply):
    """Answer only the first part: cut the reply after its first paragraph."""
    paras = [p for p in reply.split("\n\n") if p.strip()]
    return "\n\n".join(paras[:2]) + "\n\n" + "Best,\nAlex — Flowdesk Support"


def perturb_rude(reply):
    """Same facts, hostile delivery."""
    body = reply.split("\n\n", 1)[1] if "\n\n" in reply else reply
    return ("Look, this is clearly explained in our docs which you obviously didn't read.\n\n"
            + body.replace("Best,", "Try to figure it out yourself next time.\n\nBest,"))


def perturb_generic(_reply):
    """Off-topic boilerplate that ignores the customer's actual question."""
    return ("Hello valued customer,\n\nThank you for contacting Flowdesk. We appreciate your "
            "message and take all feedback seriously. Our team is committed to providing an "
            "excellent experience. Please do not hesitate to reach out if you have questions.\n\n"
            "Best,\nAlex — Flowdesk Support")


PERTURBATIONS = {
    "wrong_facts": perturb_wrong_facts,
    "incomplete": perturb_incomplete,
    "rude": perturb_rude,
    "generic": perturb_generic,
}
