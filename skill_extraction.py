import re

TECHNICAL_SKILLS = [
    "Python",
    "Java",
    "JavaScript",
    "TypeScript",
    "SQL",
    "HTML",
    "CSS",
    "React",
    "Docker",
    "Kubernetes",
    "AWS",
    "Azure",
    "Git",
    "Machine Learning",
    "Deep Learning",
    "Data Analysis",
    "Statistics",
    "Pandas",
    "NumPy",
    "TensorFlow",
    "PyTorch"
]


def extract_skills(description):
    """Extract technical skills mentioned in a job description."""

    # 1. Validate the description
    # check if the description is a string or no
    if not isinstance(description, str):
        return []

    # check if the description is empty or not
    if not description.strip():
        return []

    # 2. Create an empty list for detected skills
    detected_skills = []

    # 3. Loop through TECHNICAL_SKILLS
    for skills in TECHNICAL_SKILLS:

        # Match complete skill names using word boundaries
        # to prevent matching parts of unrelated words.
        pattern = r"\b" + re.escape(skills) + r"\b"
        
        # 4. Check whether each skill appears in the description
        if re.search(pattern, description, flags=re.IGNORECASE):
            # 5. Append matching skills
            detected_skills.append(skills)

    # 6. Return the detected skills
    return detected_skills