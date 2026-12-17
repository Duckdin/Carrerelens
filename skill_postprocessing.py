NON_SKILL_PHRASES = {
    "knowledge",
    "experience",
    "hands-on experience",
    "programming ability",
    "basic understanding",
    "basic skills",
    "technical ability",
    "basic coding experience"
}

def filter_invalid_skills(skills):
    """Remove generic non-skills pharses from the extracted skills"""

    # Create a empty list for valid skills
    valid_skills = []

    # Iterate through each extracted skills
    for skill in skills:
        # check if the skill is a string
        if isinstance(skill, str):
            # Remove unnecessary whitespace
            clean_skill = skill.strip()

            # skip empty strings
            if not clean_skill:
                continue

            # Convert it to lowercase (or use .casefold()) for comparison.

            # if the normalized skill exists in NON_SKILL_PHRASES, skip it.
