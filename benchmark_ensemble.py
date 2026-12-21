"""Compare the current CareerLens ensemble with a 300-step primary model.

Run beside evaluation.py and gliner_extractor.py with the three local checkpoints.
    python benchmark_ensemble_v3.py
    python benchmark_ensemble_v3.py --split-after 39
    python benchmark_ensemble_v3.py --dataset dataset/skill_holdout.json

The optional split uses file order and only reports scores. No examples are trained on.
"""

import argparse
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parent
THRESHOLDS = {200: 0.10, 300: 0.10, 1000: 0.60}
LABELS = ["skill", "knowledge"]
IGNORE_LABELS = ("skill",)

# The first checkpoint supplies all its predictions. Others supply short additions.
BASELINE = "200 + 1000"
METHODS = {
    "200": (200,),
    "300": (300,),
    "1000": (1000,),
    BASELINE: (200, 1000),
    "300 + 1000": (300, 1000),
    "300 + 200": (300, 200),
    "200 + 1000 + 300": (200, 1000, 300),
    "300 + 200 + 1000": (300, 200, 1000),
}


def merge_skills(primary, *helpers):
    """Apply the same 'skip expansions' rule to each helper independently."""
    skills = {}
    for skill in primary:
        text = " ".join(skill.split())
        if text:
            skills.setdefault(text.casefold(), text)

    # Freeze these keys so changing helper order cannot block a valid addition.
    primary_keys = set(skills)
    for helper in helpers:
        for skill in helper:
            words = skill.split()
            if not 1 <= len(words) <= 2:
                continue
            # For example, skip "Python scripts" when the primary found "Python".
            if len(words) == 2 and words[0].casefold() in primary_keys:
                continue
            text = " ".join(words)
            skills.setdefault(text.casefold(), text)
    return list(skills.values())


def predict_jobs(texts, steps):
    """Load one saved checkpoint and predict once per unique description."""
    from gliner import GLiNER
    from gliner_extractor import extract_skills_gliner

    checkpoint = ROOT / "models" / f"gliner_{steps}_steps"
    threshold = THRESHOLDS[steps]
    print(f"Running {steps} steps at threshold {threshold:.2f} ...", flush=True)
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
        for text in texts
    }


def make_predictions(texts):
    # Keep the predictions in memory, loading one model at a time.
    runs = {steps: predict_jobs(texts, steps) for steps in THRESHOLDS}
    return {
        name: {text: merge_skills(*(runs[n][text] for n in steps)) for text in texts}
        for name, steps in METHODS.items()
    }


def compare(dataset, predictions, title):
    from evaluation import evaluate_dataset

    scores = {}
    for name, by_text in predictions.items():
        result = evaluate_dataset(dataset, by_text.__getitem__)
        # Ignore timings here because the evaluator is reading cached predictions.
        scores[name] = {k: result[k] for k in ("TP", "FP", "FN", "precision", "recall", "F1")}

    print(f"\n{title} ({len(dataset)} ads) | First number = primary checkpoint")
    print("Method               TP   FP   FN  Precision  Recall       F1   vs current")
    for name, row in scores.items():
        diff = 100 * (row["F1"] - scores[BASELINE]["F1"])
        row["delta_f1_points"] = diff
        print(f"{name:<18} {row['TP']:4} {row['FP']:4} {row['FN']:4}"
              f" {row['precision']:>10.2%} {row['recall']:>7.2%} {row['F1']:>8.2%}"
              f" {diff:>+8.2f} pp")
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dataset", type=Path, help="Optional labelled CareerLens JSON file")
    parser.add_argument("--split-after", type=int, help="Also score the first N ads and the rest separately")
    args = parser.parse_args()

    from evaluation import error_analysis, load_dataset

    if args.dataset:
        dataset = json.loads(args.dataset.read_text(encoding="utf-8-sig"))
    else:
        dataset = load_dataset()
    if not isinstance(dataset, list) or not dataset or not all(
        isinstance(job, dict) and isinstance(job.get("description"), str)
        and isinstance(job.get("expected_skills"), list) for job in dataset
    ):
        parser.error("Supply a nonempty list of ads with description and expected_skills.")
    cut = args.split_after
    if cut is not None and not 0 < cut < len(dataset):
        parser.error("--split-after must leave at least one ad in each group.")
    for steps in THRESHOLDS:
        checkpoint = ROOT / "models" / f"gliner_{steps}_steps"
        if not checkpoint.is_dir():
            parser.error(f"Missing local checkpoint at {checkpoint}")

    # Gold skills are used only for scoring and error analysis, never for extraction.
    texts = list(dict.fromkeys(job["description"] for job in dataset))
    predictions = make_predictions(texts)
    scores = compare(dataset, predictions, "All ads")
    groups = {}
    if cut is not None:
        groups["first"] = compare(dataset[:cut], predictions, "First group")
        groups["remaining"] = compare(dataset[cut:], predictions, "Remaining group")

    report = {
        "dataset": str(args.dataset) if args.dataset else "default validation set",
        "jobs": len(dataset),
        "thresholds": THRESHOLDS,
        "labels": LABELS,
        "ignore_labels": IGNORE_LABELS,
        "baseline": BASELINE,
        "methods_primary_first": METHODS,
        "scores": scores,
        "split_after": cut,
        "group_scores": groups,
        "predictions": [
            {"id": job.get("id", i),
             **{name: by_text[job["description"]] for name, by_text in predictions.items()}}
            for i, job in enumerate(dataset, 1)
        ],
        "errors": {
            name: error_analysis(dataset, by_text.__getitem__)
            for name, by_text in predictions.items()
        },
    }
    folder = ROOT / "results_gliner_ensemble"
    folder.mkdir(exist_ok=True)
    path = folder / f"ensemble_v3_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved scores, predictions and errors to {path}")


if __name__ == "__main__":
    main()