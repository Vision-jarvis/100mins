"""TF-IDF retrieval over past emails. Deterministic, no model downloads."""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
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
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform(corpus)

    @staticmethod
    def _text(email):
        return email["subject"] + "\n" + email["body"]

    def top_k(self, email, k=3):
        q = self.vectorizer.transform([self._text(email)])
        sims = cosine_similarity(q, self.matrix)[0]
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
    r = Retriever()
    test = load_jsonl(DATA / "test.jsonl")
    for t in test[:3]:
        hits = r.top_k(t["email"])
        print(f"{t['id']} [{t['category']}] '{t['email']['subject']}'")
        for rec, s in hits:
            print(f"   {s:.3f}  {rec['id']} [{rec['category']}] '{rec['email']['subject']}'")
