from gliner import GLiNER

model = GLiNER.from_pretrained(
    "gliner-community/gliner_large-v2.5"
)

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


def extract_skills_gliner(description, threshold=0.6, labels = None):
    """Extract technical skills using GLiNER."""

    if labels is None:
        labels = LABELS

    # 1. Preprocess the description
    preprocess_description = preprocess_text(description)

    # 2. Return an empty list if the text is empty
    if not preprocess_description:
        return []

    # 3. Perform inference using model.predict_entities()
    entities = model.predict_entities(preprocess_description, labels, threshold=threshold)

    # 4. Create an empty list for detected skills
    detected_skills = []

    # 5. Loop through the predicted entities
    for entity in entities:

        # exclude any entity that is classified as job title
        if entity["label"] == "job title":
            continue

        # 6. Append each entity's text to the list
        detected_skills.append(entity["text"])

    # 7. Return the detected skills
    return detected_skills


