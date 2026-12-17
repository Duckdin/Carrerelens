from evaluation import load_dataset, evaluate_dataset, error_analysis
from skill_extraction import extract_skills
from gliner_extractor import extract_skills_gliner, EXPERIMENTAL_LABELS1, EXPERIMENTAL_LABELS2, ADDITIONAL_LABELS, EXPERIMENTAL_LABELS3, BEST_LABELS, CANDIDATE_LABELS, BEST_LABELS_V2, OPTIMIZED_LABELS, OPTIMIZED_THRESHOLD
import json
from pathlib import Path



def main():

    # 1. Load the labelled dataset from the dataset file to load the skill_validation.json file
    dataset = load_dataset()

    #------------------------------------------Regex benchmark-------------------------------------------------------

    # 2. Evaluate the regex baseline
    regex_results = evaluate_dataset(
        dataset,
        extract_skills
    )


    # 3. Display the evaluation results
    print("===== Regex Baseline =====")

    for metric, value in regex_results.items():
        print(f"{metric}: {value}")


    #------------------------------------------GLiNER benchmark------------------------------------------------------

    
    #-------------------------------------
    # threshold experiment
    #-------------------------------------

    # a list of threshold to test each one of them to see which one preduces the best result
    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]

    # goes through all the threshold
    for threshold in thresholds:

        # Evaluate the GLiNER baseline
        results = evaluate_dataset(
            dataset,
            lambda description: extract_skills_gliner(
                description,
                threshold=threshold
            )
        )

        # for each of the threshold after going the model computes the dataset, display them 
        print(f"\n===== GLiNER Threshold: {threshold} =====")

        for metric, value in results.items():
            print(f"{metric}: {value}")

    #-------------------------------------
    # Ignoring job title experiment
    #-------------------------------------
    experimental_results = evaluate_dataset(
    dataset,
    lambda description: extract_skills_gliner(
        description,
        threshold=0.5,
        labels=EXPERIMENTAL_LABELS1
        )
    )

    print("\n===== GLiNER Label Experiment 1 (Threshold = 0.5) =====")

    for metric, value in experimental_results.items():
        print(f"{metric}: {value}")


    #-------------------------------------
    # Improvement to labels relating to the tech jobs skills
    #-------------------------------------
    experimental_results_2 = evaluate_dataset(
    dataset,
    lambda description: extract_skills_gliner(
        description,
        threshold=0.5,
        labels=EXPERIMENTAL_LABELS2
        )
    )

    print("\n===== GLiNER Label Experiment 2 (Threshold = 0.5) =====")

    for metric, value in experimental_results_2.items():
        print(f"{metric}: {value}")
    

    #-------------------------------------
    # Individual label experiment
    #-------------------------------------
    for label in ADDITIONAL_LABELS:

        # 1. Add one new label to our best configuration
        experimental_labels = EXPERIMENTAL_LABELS1 + [label]

        # 2. Evaluate the new configuration
        results = evaluate_dataset(
            dataset,
            lambda description: extract_skills_gliner(
                description,
                threshold=0.5,
                labels=experimental_labels
            )
        )

        # 3. Display the results
        print(f"\n===== Additional Label: {label} =====")

        for metric, value in results.items():
            print(f"{metric}: {value}")
    
    #-------------------------------------
    # Combine labels that has potential to make the F1 score higher
    #-------------------------------------
    experimental_results_3 = evaluate_dataset(
        dataset,
        lambda description: extract_skills_gliner(
            description,
            threshold=0.5,
            labels=EXPERIMENTAL_LABELS3
        )
    )

    print("\n===== GLiNER Label Experiment 3 (Threshold = 0.5) =====")

    for metric, value in experimental_results_3.items():
        print(f"{metric}: {value}")

    #-------------------------------------
    # Start with the highest F1 score and then going throught potential lables to make it better
    #-------------------------------------
    # Greedy forward selection experiment
    for label in CANDIDATE_LABELS:

        experimental_labels = BEST_LABELS + [label]

        results = evaluate_dataset(
            dataset,
            lambda description: extract_skills_gliner(
                description,
                threshold=0.5,
                labels=experimental_labels
            )
        )

        print(f"\n===== Best Labels + {label} =====")

        for metric, value in results.items():
            print(f"{metric}: {value}")

    #------------------------------------
    # Final threshold optimization
    #------------------------------------
    # using the top two best result we got as the basis
    configurations = {
        "Cybersecurity": BEST_LABELS,
        "Cybersecurity + Data Engineering": BEST_LABELS_V2
    }

    # the thresholds to use to see which one is the bes
    thresholds = [0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7]

    # going throught the top 2 
    for name, labels in configurations.items():

        # testing all the thresholds to see which is the bes
        for threshold in thresholds:

            results = evaluate_dataset(
                dataset,
                lambda description: extract_skills_gliner(
                    description,
                    threshold=threshold,
                    labels=labels
                )
            )

            print(f"\n===== {name} | Threshold: {threshold} =====")

            for metric, value in results.items():
                print(f"{metric}: {value}")


    #------------------------------------Error anaslysis on GLiNER benchmark-----------------------------------------

    #------------------------------------
    # Perform GLiNER error analysis before optimization
    #------------------------------------
    gliner_errors = error_analysis(
        dataset,
        lambda description: extract_skills_gliner(
            description,
            threshold=0.5
        )
    )

    total_fp = sum(
    len(record["false_positives"])
    for record in gliner_errors
    )

    total_fn = sum(
        len(record["false_negatives"])
        for record in gliner_errors
    )

    print(f"\n===== Count of FP and FN on the dataset on GLiNER before optimized =====")
    print("Descriptions containing errors:", len(gliner_errors))
    print("Total false positives:", total_fp)
    print("Total false negatives:", total_fn)


    #------------------------------------
    # Perform GLiNER error analysis for the first experiment
    #------------------------------------
    experimental_errors = error_analysis(
    dataset,
    lambda description: extract_skills_gliner(
        description,
        threshold=0.5,
        labels=EXPERIMENTAL_LABELS1
        )
    )

    #------------------------------------
    # Error analysis on optimized GLiNER
    #------------------------------------
    optimized_errors = error_analysis(
        dataset,
        lambda description: extract_skills_gliner(
            description,
            threshold=OPTIMIZED_THRESHOLD,
            labels=OPTIMIZED_LABELS 
        )
    )

    optimized_total_fp = sum(
    len(record["false_positives"])
    for record in optimized_errors
)

    optimized_total_fn = sum(
        len(record["false_negatives"])
        for record in optimized_errors
    )

    print(f"\n===== Count of FP and FN on the dataset on GLiNER after optimized =====")
    print("Descriptions containing errors:", len(optimized_errors))
    print("Total false positives:", optimized_total_fp)
    print("Total false negatives:", optimized_total_fn)


    #---------------------------------Generate a error report in a result file---------------------------------------
    
    #-------------------------------------
    # Generate the report for the standard GLiNER
    #-------------------------------------
    # Create a directory for experiment results
    Path("results").mkdir(exist_ok=True)

    # Export errors into a JSON file
    with open(
        "results/gliner_errors.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            gliner_errors,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("GLiNER error report generated successfully!")

    #-------------------------------------
    # Generate the report for the labels that remove the job title GLiNER (EXPERIMENT 1)
    #-------------------------------------
    with open(
        "results/gliner_experiment_1_errors.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            experimental_errors,
            file,
            indent=4,
            ensure_ascii=False
        )

    #-------------------------------------
    # Generate the report for the best result we got with the labels and thershold(LAST LABEL EXPERIMENT)
    #-------------------------------------
    with open(
    "results/gliner_optimized_errors.json",
    "w",
    encoding="utf-8"
    ) as file:
        json.dump(optimized_errors, file, indent=4)


if __name__ == "__main__":
    main()