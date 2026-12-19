from gliner import GLiNER
from evaluation import load_dataset, evaluate_dataset
from gliner_extractor import extract_skills_gliner, BEST_LABELS_V2

def main():
    # Load the labelled dataset from the dataset file to load the skill_validation.json file
    dataset = load_dataset()

    #-----------------------------------------------------------------------------------------------
    # Testing the accuracy between the pre train gliner model vs fine tune gliner model with training
    #-----------------------------------------------------------------------------------------------

    # pretrained gliner model small
    benchmark_model(
        dataset,
        "Pretrained Small",
        "gliner-community/gliner_small-v2.5"
    )

    # fine tune gliner model with 20 step (taking 20 data to train)
    benchmark_model(
        dataset,
        "Fine-tuned Small with 20 steps",
        "./models/gliner_smoke_test"
    )

    # fine tune gliner model with 100 steps (taking 100 data to train only) 
    benchmark_model(
        dataset,
        "Fine-tuned Small with 100 steps",
        "./models/gliner_100_steps"
    )


def benchmark_model(dataset, name, path):
    model = GLiNER.from_pretrained(path)

    thresholds = [0.05, 0.1, 0.2, 0.3, 0.4, 0.5]
    labels = ["skill", "knowledge"]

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


if __name__ == "__main__":
    main()