from gliner import GLiNER
from evaluation import load_dataset, evaluate_dataset, error_analysis
from gliner_extractor import extract_skills_gliner, BEST_LABELS, BEST_LABELS_V2, LABELS
from pathlib import Path
import json

def main():
    #-----------------------------------------------------------------------------------------------
    # Load the labelled dataset from the dataset file to load the skill_validation.json file
    #-----------------------------------------------------------------------------------------------
    dataset = load_dataset()


    #-----------------------------------------------------------------------------------------------
    # Testing the accuracy of the the 200 steps gliner model with additional labels
    #-----------------------------------------------------------------------------------------------

    # fine tune gliner model with 200 steps (taking 200 data to train only) 
    benchmark_model(dataset, "Fine-tuned Small with 200 steps", "./models/gliner_200_steps")


    #-----------------------------------------------------------------------------------------------
    # Generating the error report for each of the model
    #-----------------------------------------------------------------------------------------------

    # Error analysis for the 200-step model
    # errors_200 = analyse_model_errors(dataset, "./models/gliner_200_steps", 0.3)
    # generate_report("gliner_200_steps_errors.json", errors_200)


def benchmark_model(dataset, name, path):
    model = GLiNER.from_pretrained(path)

    threshold = 0.275

    baseline = ["skill", "knowledge"]

    best_large_labels = LABELS + [
        "job title",
        "operating system"
    ]

    label_experiments = {
        "Baseline": baseline,
        "Experiment 1": BEST_LABELS,
        "Experiment 2": BEST_LABELS_V2,
        "Experiment 3": best_large_labels,
        "Experiment 4": baseline + BEST_LABELS,
        "Experiment 5": baseline + BEST_LABELS_V2,
        "Experiment 6": baseline + best_large_labels
    }

    for experiment, labels in label_experiments.items():

        results = evaluate_dataset(
            dataset,
            lambda description: extract_skills_gliner(
                description,
                threshold=threshold,
                labels=labels,
                model_override=model
            )
        )

        print(f"\n===== {name} | {experiment} =====")

        for metric, value in results.items():
            print(f"{metric}: {value}")


def generate_report(path, model_errors):
    Path("results_gliner_train").mkdir(exist_ok=True)

    with open(f"results_gliner_train/{path}", "w", encoding="utf-8") as file:
        json.dump(model_errors, file, indent=4, ensure_ascii=False)

    print("GLiNER error report generated successfully!")


def analyse_model_errors(dataset, model_path, threshold):
    """Perform error analysis on a specified GLiNER model."""

    model = GLiNER.from_pretrained(model_path)
    labels = ["skill", "knowledge"]

    return error_analysis(
        dataset,
        lambda description: extract_skills_gliner(
            description,
            threshold=threshold,
            labels=labels,
            model_override=model
        )
    )

if __name__ == "__main__":
    main()