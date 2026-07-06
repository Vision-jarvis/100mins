"""Retrieval over past emails: dense semantic embeddings with TF-IDF fallback.

Primary backend is sentence-transformers (all-MiniLM-L6-v2): local, CPU-fast,
and matches on intent rather than vocabulary — "I want my money back" finds
"refund" scenarios even with zero keyword overlap. If sentence-transformers
isn't installed, falls back to TF-IDF so the pipeline still runs anywhere.
"""
import json
from pathlib import Path

from sklearn.metrics.pairwise import cosine_similarity

DATA = Path(__file__).parent.parent / "data"


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


class Retriever:
    """Indexes train emails (subject + body) and returns the top-k most
    similar past (email, reply) pairs for a new incoming email."""

    def __init__(self, train_path=DATA / "train.jsonl"):
        self.records = load_jsonl(train_path)
        corpus = [self._text(r["email"]) for r in self.records]
        try:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
            self.matrix = self._model.encode(corpus, normalize_embeddings=True)
            self.backend = "embeddings (all-MiniLM-L6-v2)"
        except ImportError:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self._vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
            self.matrix = self._vectorizer.fit_transform(corpus)
            self._model = None
            self.backend = "tf-idf (fallback: sentence-transformers not installed)"

    @staticmethod
    def _text(email):
        return email["subject"] + "\n" + email["body"]

    def _query_vector(self, email):
        if self._model is not None:
            return self._model.encode([self._text(email)], normalize_embeddings=True)
        return self._vectorizer.transform([self._text(email)])

    def top_k(self, email, k=3):
        sims = cosine_similarity(self._query_vector(email), self.matrix)[0]
        # take best-scoring, but skip near-duplicate persona variants of the
        # same scenario so the k examples are diverse
        order = sims.argsort()[::-1]
        picked, seen_scenarios = [], set()
        for idx in order:
            scenario = self.records[idx]["id"].rsplit("-", 1)[0]  # train-07-a -> train-07
            if scenario in seen_scenarios:
                continue
            seen_scenarios.add(scenario)
            picked.append((self.records[idx], float(sims[idx])))
            if len(picked) == k:
                break
        return picked


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    r = Retriever()
    print(f"backend: {r.backend}")
    test = load_jsonl(DATA / "test.jsonl")
    for t in test:
        hits = r.top_k(t["email"])
        print(f"{t['id']} [{t['category']}] '{t['email']['subject']}'")
        for rec, s in hits:
            print(f"   {s:.3f}  {rec['id']} [{rec['category']}] '{rec['email']['subject']}'")
