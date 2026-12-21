from gliner import GLiNER
from functools import cache

LABELS = [
    "programming language",
    "query language",
    "software library",
    "software framework",
    "software tool",
    "cloud platform",
    "machine learning technique",
    "statistical method",
    "technical skill"
]

ADDITIONAL_LABELS = [
    "operating system",
    "database technology",
    "software architecture",
    "software development methodology",
    "software testing technique",
    "data engineering technique",
    "cybersecurity technique",
    "technical concept"
]

EXPERIMENTAL_LABELS1 = LABELS + ["job title"]

EXPERIMENTAL_LABELS2 = EXPERIMENTAL_LABELS1 + ADDITIONAL_LABELS

EXPERIMENTAL_LABELS3 = EXPERIMENTAL_LABELS1 + [
    "cybersecurity technique",
    "software development methodology",
    "data engineering technique",
    "software testing technique"
]

BEST_LABELS = EXPERIMENTAL_LABELS1 + [
    "cybersecurity technique"
]

BEST_LABELS_V2 = BEST_LABELS + [
    "data engineering technique"
]

CANDIDATE_LABELS = [
    "software development methodology",
    "data engineering technique",
    "software testing technique"
]

OPTIMIZED_LABELS = BEST_LABELS
OPTIMIZED_THRESHOLD = 0.45

def preprocess_text(text):
    """Prepare job description text for NLP inference."""

    if not isinstance(text, str):
        return ""

    return " ".join(text.split())

@cache
def get_default_model():
    """Returns the default model for extrating the skills and add the cache to ensure that it calls the loaded model again"""
    return GLiNER.from_pretrained("gliner-community/gliner_large-v2.5")


def extract_skills_gliner(description, threshold=0.6, labels = None, model_override = None, ignore_labels = ("job title",)):
    """
    Extract technical skills using GLiNER.

    ignore_labels : the entities that are predicted with one of these labels are thrown away (the default is the job title, for the model trained on SkillSpan use ("skill",) so only the "knowledge" entities are kept)
    """

    # the model being use for the extraction
    active_model = None

    if labels is None:
        labels = LABELS

    if model_override is not None:
        active_model = model_override
    else:
        active_model = get_default_model()

    # 1. Preprocess the description
    preprocess_description = preprocess_text(description)

    # 2. Return an empty list if the text is empty
    if not preprocess_description:
        return []

    # 3. Perform inference using model.predict_entities()
    entities = active_model.predict_entities(preprocess_description, labels, threshold=threshold)

    # 4. Create an empty list for detected skills
    detected_skills = []

    # 5. Loop through the predicted entities
    for entity in entities:

        # exclude any entity that is classified with one of the ignored labels (job title by default)
        if entity["label"] in ignore_labels:
            continue

        # 6. Append each entity's text to the list
        detected_skills.append(entity["text"])

    # 7. Return the detected skills
    return detected_skills


