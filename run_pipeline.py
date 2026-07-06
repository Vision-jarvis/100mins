"""End-to-end pipeline: generate suggested replies for the held-out test set,
score each one, run the metric-calibration experiment, and write reports.

Outputs:
  results/responses.json  — per-response: reply, dimension scores, judge reasons,
                            fact coverage, composite, reference similarity
  results/report.md       — human-readable: overall score, per-category table,
                            calibration table, worst responses with diagnosis

Usage:  python run_pipeline.py [--skip-calibration]
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import mean

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from evaluate import PERTURBATIONS, composite, judge
from generate import generate_reply
from retrieval import Retriever, load_jsonl

ROOT = Path(__file__).parent
RESULTS = ROOT / "results"
WORKERS = 3


def ref_similarity(generated, reference):
    v = TfidfVectorizer(stop_words="english").fit([generated, reference])
    m = v.transform([generated, reference])
    return round(float(cosine_similarity(m[0], m[1])[0][0]), 3)


def process_case(case, retriever):
    reply, used = generate_reply(case["email"], retriever)
    verdict = judge(case["email"], reply, case["must_include"], case["must_not"])
    comp, coverage = composite(verdict)
    return {
        "id": case["id"],
        "category": case["category"],
        "subject": case["email"]["subject"],
        "generated_reply": reply,
        "retrieved_examples": used,
        "scores": {d: verdict[d]["score"] for d in ("grounding", "completeness", "relevance", "tone")},
        "reasons": {d: verdict[d]["reason"] for d in ("grounding", "completeness", "relevance", "tone")},
        "must_include": verdict["must_include"],
        "must_not": verdict["must_not"],
        "fact_coverage": coverage,
        "composite": comp,
        "reference_similarity": ref_similarity(reply, case["reference_reply"]),
    }


def judge_fixed_reply(case, reply, label):
    verdict = judge(case["email"], reply, case["must_include"], case["must_not"])
    comp, coverage = composite(verdict)
    return {"id": case["id"], "group": label, "composite": comp, "fact_coverage": coverage,
            "scores": {d: verdict[d]["score"] for d in ("grounding", "completeness", "relevance", "tone")}}


def run_calibration(test_cases):
    """Score known-good (human reference) and known-bad (perturbed) replies.
    A trustworthy metric separates them, in the right dimension."""
    jobs = [(c, c["reference_reply"], "reference") for c in test_cases]
    ptypes = list(PERTURBATIONS)
    for i, c in enumerate(test_cases):  # rotate perturbation types across cases
        p = ptypes[i % len(ptypes)]
        jobs.append((c, PERTURBATIONS[p](c["reference_reply"]), p))
    with ThreadPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(lambda j: judge_fixed_reply(*j), jobs))
    return rows


def calibration_table(rows):
    groups = {}
    for r in rows:
        groups.setdefault(r["group"], []).append(r)
    lines = ["| Reply set | n | Composite | Grounding | Completeness | Relevance | Tone | Fact coverage |",
             "|---|---|---|---|---|---|---|---|"]
    order = ["reference"] + [g for g in PERTURBATIONS if g in groups]
    for g in order:
        rs = groups[g]
        dims = {d: mean(r["scores"][d] for r in rs) for d in ("grounding", "completeness", "relevance", "tone")}
        lines.append(f"| {g} | {len(rs)} | **{mean(r['composite'] for r in rs):.1f}** | "
                     f"{dims['grounding']:.1f} | {dims['completeness']:.1f} | {dims['relevance']:.1f} | "
                     f"{dims['tone']:.1f} | {mean(r['fact_coverage'] for r in rs):.0f}% |")
    return "\n".join(lines)


def write_report(results, calib_rows):
    overall = mean(r["composite"] for r in results)
    by_cat = {}
    for r in results:
        by_cat.setdefault(r["category"], []).append(r["composite"])
    worst = sorted(results, key=lambda r: r["composite"])[:3]

    md = [f"# Evaluation Report\n",
          f"**Overall system score: {overall:.1f} / 100** (mean composite over {len(results)} held-out test emails)\n",
          f"Mean reference similarity (secondary signal, not part of the score): "
          f"{mean(r['reference_similarity'] for r in results):.3f}\n",
          "## Per-response scores\n",
          "| id | category | composite | grounding | completeness | relevance | tone | facts | ref-sim |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        s = r["scores"]
        md.append(f"| {r['id']} | {r['category']} | **{r['composite']}** | {s['grounding']} | "
                  f"{s['completeness']} | {s['relevance']} | {s['tone']} | {r['fact_coverage']:.0f}% | "
                  f"{r['reference_similarity']} |")
    md += ["\n## By category\n", "| category | mean composite | n |", "|---|---|---|"]
    for cat, vals in sorted(by_cat.items()):
        md.append(f"| {cat} | {mean(vals):.1f} | {len(vals)} |")

    if calib_rows:
        md += ["\n## Metric calibration (does the metric measure quality?)\n",
               "Human reference replies (known-good) vs deliberately corrupted replies (known-bad).",
               "A valid metric scores references high and each corruption low — in the matching dimension:\n",
               calibration_table(calib_rows)]

    md += ["\n## Worst responses (diagnosis)\n"]
    for r in worst:
        md.append(f"### {r['id']} ({r['category']}) — {r['composite']}\n")
        for d, reason in r["reasons"].items():
            md.append(f"- **{d} {r['scores'][d]}/5** — {reason}")
        missed = [x["item"] for x in r["must_include"] if not x.get("covered")]
        if missed:
            md.append(f"- **missed facts:** {'; '.join(missed)}")
        md.append("")
    (RESULTS / "report.md").write_text("\n".join(md), encoding="utf-8")


def main():
    skip_calib = "--skip-calibration" in sys.argv
    RESULTS.mkdir(exist_ok=True)
    test_cases = load_jsonl(ROOT / "data" / "test.jsonl")
    retriever = Retriever()

    print(f"Generating + judging {len(test_cases)} suggested replies ({WORKERS} workers)...")
    with ThreadPoolExecutor(WORKERS) as ex:
        results = list(ex.map(lambda c: process_case(c, retriever), test_cases))
    for r in results:
        print(f"  {r['id']} [{r['category']:<15}] composite={r['composite']:<5} facts={r['fact_coverage']:.0f}%")

    calib_rows = []
    if not skip_calib:
        print(f"Calibration: judging {len(test_cases)} reference + {len(test_cases)} perturbed replies...")
        calib_rows = run_calibration(test_cases)

    (RESULTS / "responses.json").write_text(
        json.dumps({"results": results, "calibration": calib_rows}, indent=2, ensure_ascii=False),
        encoding="utf-8")
    write_report(results, calib_rows)

    print(f"\nOverall system score: {mean(r['composite'] for r in results):.1f}/100")
    if calib_rows:
        print("\n" + calibration_table(calib_rows))
    print(f"\nWrote results/responses.json and results/report.md")


if __name__ == "__main__":
    main()
