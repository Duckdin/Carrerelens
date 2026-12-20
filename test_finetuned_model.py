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
    # Testing the accuracy between the pretrained gliner model vs fine tune gliner model with training
    #-----------------------------------------------------------------------------------------------

    # pretrained gliner model small
    benchmark_model(dataset, "Pretrained Small", "gliner-community/gliner_small-v2.5")

    # fine tune gliner model with 20 step (taking 20 data to train)
    benchmark_model(dataset, "Fine-tuned Small with 20 steps", "./models/gliner_smoke_test")

    # fine tune gliner model with 100 steps (taking 100 data to train only) 
    benchmark_model(dataset, "Fine-tuned Small with 100 steps", "./models/gliner_100_steps")

    # fine tune gliner model with 200 steps (taking 200 data to train only) 
    benchmark_model(dataset, "Fine-tuned Small with 200 steps", "./models/gliner_200_steps")

    # fine tune gliner model with 250 steps (taking 250 data to train only)
    benchmark_model(dataset, "Fine-tuned Small with 250 steps", "./models/gliner_250_steps")

    # fine tune gliner model with 300 steps (taking 300 data to train only) 
    benchmark_model(dataset, "Fine-tuned Small with 300 steps", "./models/gliner_300_steps")


    #-----------------------------------------------------------------------------------------------
    # Generating the error report for each of the model
    #-----------------------------------------------------------------------------------------------

    # Error analysis for the 200-step model
    errors_200 = analyse_model_errors(dataset, "./models/gliner_200_steps", 0.3)
    generate_report("gliner_200_steps_errors.json", errors_200)

    # Error analysis for the 250-step model
    errors_200 = analyse_model_errors(dataset, "./models/gliner_250_steps", 0.5)
    generate_report("gliner_250_steps_errors.json", errors_200)

    # Error analysis for the 300-step model
    errors_300 = analyse_model_errors(dataset, "./models/gliner_300_steps", 0.5)
    generate_report("gliner_300_steps_errors.json", errors_300)


def benchmark_model(dataset, name, path):
    model = GLiNER.from_pretrained(path)

    thresholds = [0.05, 0.075, 0.10, 0.125, 0.15, 0.175, 0.20, 0.225, 0.25]

    labels = ["skill","knowledge"]

    for threshold in thresholds:

        results = evaluate_dataset(
            dataset,
            lambda description: extract_skills_gliner(
                description,
                threshold=threshold,
                labels=labels,
                model_override=model
            )
        )

        print(f"\n===== {name} Threshold: {threshold} =====")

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