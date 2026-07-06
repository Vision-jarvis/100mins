"""Shared LLM client for OpenRouter. All generation and judging goes through here."""
import os
import time

from dotenv import load_dotenv
from openai import OpenAI, APIError, RateLimitError

load_dotenv()

MODEL = "cohere/north-mini-code:free"          # generator
JUDGE_MODEL = "nvidia/nemotron-3-super-120b-a12b:free"  # evaluator — different family, see README

_client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
)


def chat(messages, max_tokens=2000, temperature=0.4, retries=5, model=MODEL):
    """Call the LLM, returning the text content.

    north-mini-code is a reasoning model: it spends completion tokens on
    hidden reasoning before the answer, so max_tokens must stay generous
    or content comes back empty. Retries cover free-tier 429s (~20 req/min).
    """
    delay = 3
    for attempt in range(retries):
        try:
            r = _client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            # OpenRouter can return 200 with no choices (provider error payload)
            if not getattr(r, "choices", None):
                err = getattr(r, "error", None)
                print(f"  retry {attempt + 1} after {delay}s (no choices: {err})")
            else:
                content = r.choices[0].message.content
                if content:  # empty content => reasoning ate the token budget
                    return content.strip()
                max_tokens = min(max_tokens * 2, 8000)
        except (RateLimitError, APIError) as e:
            if attempt == retries - 1:
                raise
            print(f"  retry {attempt + 1} after {delay}s ({type(e).__name__})")
        time.sleep(delay)
        delay *= 2
    raise RuntimeError("LLM returned empty content after all retries")


if __name__ == "__main__":
    print(chat([{"role": "user", "content": "Say hello in five words."}]))
