import json
from pathlib import Path
from time import perf_counter

DATASET_PATH = Path(__file__).parent / "dataset" / "skill_validation.json"


def load_dataset():
    """Load the labelled skill validation dataset."""

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    return dataset

def normalize_skills(skills):
    """Normalize skills for case-insensitive comparison."""

    normalized_skills = set()

    for skill in skills:
        if isinstance(skill, str):
            cleaned_skill = " ".join(skill.split()).casefold()

            if cleaned_skill:
                normalized_skills.add(cleaned_skill)

    return normalized_skills

def evaluate_skills(expected_skills, predicted_skills):
    # 1. Normalize the expected skills
    normalize_expected_skills = normalize_skills(expected_skills)

    # 2. Normalize the predicted skills
    normalize_predicted_skills = normalize_skills(predicted_skills)

    # 3. Calculate true positives using set intersection
    true_positives = normalize_expected_skills & normalize_predicted_skills

    # 4. Calculate false positives using set difference
    false_positives = normalize_predicted_skills - normalize_expected_skills

    # 5. Calculate false negatives using set difference
    false_negatives = normalize_expected_skills - normalize_predicted_skills

    # 6. Return the number of TP, FP and FN
    return {
        "TP" : true_positives,
        "FP" : false_positives,
        "FN" : false_negatives
    }


def calculate_precision(values):
    """Precision = TP / (TP + FP): of the skills we predicted, how many were correct."""

    # TP, FP and FN are sets, so use len() to count them
    true_positives = len(values["TP"])
    false_positives = len(values["FP"])
    false_negatives = len(values["FN"])

    # nothing was predicted, so avoid dividing by zero
    if true_positives + false_positives == 0:
        # it is only a perfect result if nothing was expected either
        return 1.0 if false_negatives == 0 else 0.0

    return true_positives / (true_positives + false_positives)

def calculate_recall(values):
    """Recall = TP / (TP + FN): of the skills we expected, how many were found."""

    true_positives = len(values["TP"])
    false_positives = len(values["FP"])
    false_negatives = len(values["FN"])

    # nothing was expected, so avoid dividing by zero
    if true_positives + false_negatives == 0:
        # it is only a perfect result if nothing was predicted either
        return 1.0 if false_positives == 0 else 0.0

    return true_positives / (true_positives + false_negatives)

def calculate_F1(values):
    """F1 = 2 * (precision * recall) / (precision + recall): balances both scores."""

    precision = calculate_precision(values)
    recall = calculate_recall(values)

    # avoid dividing by zero when both scores are 0
    if precision + recall == 0:
        return 0.0

    return 2 * (precision * recall) / (precision + recall)

def evaluate_dataset(dataset, extractor):
    """Evaluate a skill extraction method across a dataset."""

    total_tp = 0
    total_fp = 0
    total_fn = 0

    # keeps track of the running time on the dataset that we have
    total_inference_time = 0

    for entry in dataset:

        # 1. Retrieve the description
        description = entry["description"]

        # 2. Retrieve expected skills
        expected_skills = entry["expected_skills"]


        # 3. Extract predicted skills and measure the inference time(time taken for a the model to process a input and produce a output)
        # get the time at that moment
        start_time = perf_counter()

        # extracting the skills from the description
        predicted_skills = extractor(description)

        # get the time at the moment of ending
        end_time = perf_counter()

        # get the ending time minus the start time to get the total time for the for skill extraction
        total_inference_time += end_time - start_time

        # 4. Compare expected and predicted skills
        result = evaluate_skills(
            expected_skills,
            predicted_skills
        )

        # 5. Accumulate TP, FP and FN
        # the result holds sets, so add up how many are in each one
        total_tp += len(result["TP"])
        total_fp += len(result["FP"])
        total_fn += len(result["FN"])

    # 6. Calculate overall micro-precision
    if total_tp + total_fp == 0:
        # nothing was predicted, it is only perfect if nothing was expected either
        micro_precision = 1.0 if total_fn == 0 else 0.0
    else:
        micro_precision = total_tp / (total_tp + total_fp)

    # 7. Calculate overall micro-recall
    if total_tp + total_fn == 0:
        # nothing was expected, it is only perfect if nothing was predicted either
        micro_recall = 1.0 if total_fp == 0 else 0.0
    else:
        micro_recall = total_tp / (total_tp + total_fn)

    # 8. Calculate overall micro-F1
    if micro_precision + micro_recall == 0:
        micro_f1 = 0.0
    else:
        micro_f1 = 2 * (micro_precision * micro_recall) / (micro_precision + micro_recall)

    # 9. Calculate the average inference time per description
    if len(dataset) > 0:
        average_inference_time = total_inference_time / len(dataset)
    else:
        average_inference_time = 0.0

    # 9. Return all evaluation results
    return {
        "TP" : total_tp,
        "FP" : total_fp,
        "FN" : total_fn,
        "precision" : micro_precision,
        "recall" : micro_recall,
        "F1" : micro_f1,
        "total_inference_time" : total_inference_time,
        "average_inference_time": average_inference_time
    }

def error_analysis(dataset, extractor):
    """Identify incorrect and missed skill predictions."""

    # a list of all the errors that we found
    error_records = []

    for entry in dataset:

        # 1. Retrieve the job description
        description = entry["description"]

        # 2. Retrieve expected skills
        expected_skills = entry["expected_skills"]

        # 3. Generate predicted skills
        predicted_skills = extractor(description)

        # 4. Compare expected and predicted skills (calculate the TP, FN, and FP)
        result = evaluate_skills(
            expected_skills,
            predicted_skills
        )

        # 5. Check whether there are FP or FN
        # FP and FN are sets, so use len() to count them
        if len(result["FP"]) > 0 or len(result["FN"]) > 0:

            # 6. Create a dictionary containing the errors
            error_record = {
                "id" : entry.get("id"),
                "description" : description,
                "expected_skills" : expected_skills,
                "predicted_skills" : predicted_skills,
                "false_positives" : sorted(result["FP"]), # wrongly predicted (sorted list so it is easy to read)
                "false_negatives" : sorted(result["FN"]) # expected but missed
            }

            # 7. Append the dictionary to error_records
            error_records.append(error_record)

    # 8. Return all error records
    return error_records


if __name__ == "__main__":
    dataset = load_dataset()

    print("Total descriptions:", len(dataset))
    print(dataset[0])


    expected = ["Python", "SQL", "Docker"]
    predicted = ["python", "SQL", "Java"]

    result = evaluate_skills(expected, predicted)

    print(result)
    print("Precision:", calculate_precision(result))
    print("Recall:", calculate_recall(result))
    print("F1:", calculate_F1(result))
