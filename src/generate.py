"""Suggested-reply generator: RAG (TF-IDF retrieval) + few-shot prompting.

Grounding strategy: the system prompt carries the policy knowledge base
(so facts come from ground truth, not the model's imagination) and the
top-3 most similar past email->reply pairs are inlined as few-shot
examples (so tone and structure come from how this team actually writes).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import chat
from retrieval import Retriever, load_jsonl

DATA = Path(__file__).parent.parent / "data"
KB = (DATA / "knowledge_base.md").read_text(encoding="utf-8")

SYSTEM = f"""You are Alex, a support agent at Flowdesk. You write suggested replies to incoming customer emails.

Rules:
- Every factual claim (prices, limits, policies, timelines) MUST come from the knowledge base below. Never invent policies, discounts, features, or dates.
- If the customer asks for something the policy does not allow, say so clearly and kindly, and offer the closest real alternative.
- Match the voice of the example replies: warm, professional, concise, concrete next steps, sign off exactly as "Best,\nAlex — Flowdesk Support".
- Output ONLY the reply email body. No preamble, no subject line, no commentary.

KNOWLEDGE BASE (ground truth):
{KB}"""


def build_prompt(email, examples):
    parts = ["Here are past emails and the replies our team sent, most similar first:\n"]
    for i, (rec, _score) in enumerate(examples, 1):
        parts.append(
            f"--- EXAMPLE {i} ---\n"
            f"CUSTOMER EMAIL:\nSubject: {rec['email']['subject']}\n{rec['email']['body']}\n\n"
            f"REPLY SENT:\n{rec['reply']}\n"
        )
    parts.append(
        "--- NEW INCOMING EMAIL (write the suggested reply for this one) ---\n"
        f"From: {email['from']}\nSubject: {email['subject']}\n{email['body']}"
    )
    return "\n".join(parts)


def generate_reply(email, retriever, k=3):
    examples = retriever.top_k(email, k=k)
    user = build_prompt(email, examples)
    reply = chat(
        [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}],
        max_tokens=3000,
        temperature=0.3,
    )
    return reply, [rec["id"] for rec, _ in examples]


if __name__ == "__main__":
    retriever = Retriever()
    test = load_jsonl(DATA / "test.jsonl")
    t = test[0]
    print(f"INCOMING [{t['id']}]: {t['email']['subject']}\n{t['email']['body']}\n")
    reply, used = generate_reply(t["email"], retriever)
    print(f"RETRIEVED: {used}\n\nSUGGESTED REPLY:\n{reply}")
