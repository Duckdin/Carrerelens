"""Benchmark the two CareerLens checkpoints after filtering out skill predictions.

Place next to evaluation.py and the version of gliner_extractor.py with ignore_labels.
    python benchmark_ensemble_v2.py
    python benchmark_ensemble_v2.py --dataset dataset/skill_holdout.json
"""

import argparse
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LABELS = ["skill", "knowledge"]
IGNORE_LABELS = ("skill",)


def predict_jobs(descriptions, steps, threshold):
    """Run one checkpoint once per unique ad, keeping only knowledge entities."""
    from gliner import GLiNER
    from gliner_extractor import extract_skills_gliner

    checkpoint = ROOT / "models" / f"gliner_{steps}_steps"
    if not checkpoint.is_dir():
        raise SystemExit(f"Missing local checkpoint at {checkpoint}")
    print(f"Running {steps} steps at threshold {threshold:g} ...", flush=True)
    model = GLiNER.from_pretrained(str(checkpoint))
    model.eval()
    return {
        text: extract_skills_gliner(
            text,
            threshold=threshold,
            labels=LABELS,
            model_override=model,
            ignore_labels=IGNORE_LABELS,
        )
        for text in descriptions
    }


def merge_skills(primary, secondary, *, skip_expansions=False):
    """Keep all 200-step predictions. Limit only new 1,000-step additions."""
    skills = {}
    for value in primary:
        text = " ".join(value.split())
        if text:
            skills.setdefault(text.casefold(), text)

    # Only compare against the original primary set, so input order doesn't matter.
    primary_keys = set(skills)
    for value in secondary:
        words = value.split()
        if not 1 <= len(words) <= 2:
            continue
        # Optional experiment. If Python is already present, skip "Python scripts".
        # This may also suppress legitimate product names like "TensorFlow Serving".
        if skip_expansions and len(words) == 2 and words[0].casefold() in primary_keys:
            continue
        text = " ".join(words)
        skills.setdefault(text.casefold(), text)
    return list(skills.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-threshold", type=float, default=0.10, help="200-step threshold")
    parser.add_argument("--second-threshold", type=float, default=0.60, help="1,000-step threshold")
    parser.add_argument("--dataset", type=Path, help="Labelled job ads in CareerLens JSON format")
    args = parser.parse_args()
    if not all(0 <= t <= 1 for t in (args.base_threshold, args.second_threshold)):
        parser.error("Thresholds must be between 0 and 1.")

    from evaluation import evaluate_dataset, error_analysis, load_dataset

    if args.dataset:
        dataset = json.loads(args.dataset.read_text(encoding="utf-8-sig"))
    else:
        dataset = load_dataset()
    if not isinstance(dataset, list) or not dataset or not all(
        isinstance(job, dict) and isinstance(job.get("description"), str)
        and isinstance(job.get("expected_skills"), list) for job in dataset
    ):
        parser.error("Supply a nonempty list of jobs with description and expected_skills.")

    # The model and the merge rules never receive the expected answers.
    texts = list(dict.fromkeys(job["description"] for job in dataset))
    primary = predict_jobs(texts, 200, args.base_threshold)
    secondary = predict_jobs(texts, 1000, args.second_threshold)
    short = {text: merge_skills(primary[text], secondary[text]) for text in texts}
    guarded = {
        text: merge_skills(primary[text], secondary[text], skip_expansions=True)
        for text in texts
    }
    methods = {
        "200 steps": primary,
        "1000 steps": secondary,
        "Short additions": short,
        "Skip expansions": guarded,
    }
    scores = {}
    print(f"\n{len(dataset)} ads | Prompt {LABELS} | Ignoring {IGNORE_LABELS}")
    print("Method              TP   FP   FN  Precision   Recall       F1")
    for name, predictions in methods.items():
        result = evaluate_dataset(dataset, predictions.__getitem__)
        # Cached lookups don't measure inference speed.
        scores[name] = {k: result[k] for k in ("TP", "FP", "FN", "precision", "recall", "F1")}
        print(f"{name:<17} {result['TP']:4} {result['FP']:4} {result['FN']:4}"
              f" {result['precision']:>10.2%} {result['recall']:>8.2%} {result['F1']:>8.2%}")

    # Keep every prediction, including ads with no errors, for future comparisons.
    report = {
        "dataset": str(args.dataset) if args.dataset else "default validation set",
        "jobs": len(dataset),
        "labels": LABELS,
        "ignore_labels": IGNORE_LABELS,
        "thresholds": {"200": args.base_threshold, "1000": args.second_threshold},
        "max_words_for_additions": 2,
        "scores": scores,
        "predictions": [
            {"id": job.get("id", i),
             **{name: values[job["description"]] for name, values in methods.items()}}
            for i, job in enumerate(dataset, 1)
        ],
        "errors": {
            name: error_analysis(dataset, predictions.__getitem__)
            for name, predictions in methods.items()
        },
    }
    folder = ROOT / "results_gliner_ensemble"
    folder.mkdir(exist_ok=True)
    output = folder / f"ensemble_v2_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved scores, predictions and errors to {output}")


if __name__ == "__main__":
    main()
