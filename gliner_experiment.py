def preprocess_text(text):
    """Prepare job description text for NLP inference."""

    # 1. Validate the input
    if not isinstance(text, str):
        return ""

    # 2. Normalize whitespace and line breaks
    cleaned_text = " ".join(text.split()) # makes the text into a list and then join them all tgt, remove the newline and whitespace as well

    # 3. Return the preprocessed text
    return cleaned_text


from gliner import GLiNER

model = GLiNER.from_pretrained("gliner-community/gliner_small-v2.5")

text = """
We are looking for a Data Scientist with experience
in Python, SQL, machine learning and statistical analysis.
Knowledge of AWS, Docker and building predictive models
is preferred. Candidates should have strong communication
skills and at least 2 years of experience.
"""

labels = [
    "programming language",
    "query language",
    "software library",
    "software framework",
    "software tool",
    "cloud platform",
    "machine learning technique",
    "statistical method",
    "technical skill",
    "soft skill"
]

preprocessed_text = preprocess_text(text)

# Compare both versions of the text
experiments = {
    "Original text": text,
    "Preprocessed text": preprocessed_text
}

for experiment, description in experiments.items():

    print(f"\n===== {experiment} =====")

    entities = model.predict_entities(
        description,
        labels,
        threshold=0.6
    )

    for entity in entities:
        print(
            entity["text"],
            "=>",
            entity["label"],
            round(entity["score"], 3)
        )
