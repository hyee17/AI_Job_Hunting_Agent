
import re
import html


def clean_description(description):
    """
    Remove HTML tags, decode HTML entities,
    and normalize whitespace.
    """

    if not isinstance(description, str):
        return ""

    # Decode HTML entities such as &nbsp; and &amp;
    description = html.unescape(description)

    # Remove HTML tags
    description = re.sub(r"<[^>]+>", " ", description)

    # Normalize whitespace
    description = re.sub(r"\s+", " ", description)

    return description.strip()


def assess_job_description(description):
    """
    Assess whether a job description contains
    enough information for resume matching.

    Returns:
        quality: Complete, Partial, or Insufficient
        can_analyse: Whether analysis is appropriate
        character_count: Description length
        word_count: Number of words
        reasons: Explanation of the classification
    """

    cleaned = clean_description(description)

    character_count = len(cleaned)
    words = cleaned.split()
    word_count = len(words)

    reasons = []

    # Detect common truncation indicators
    is_truncated = bool(
        re.search(r"(?:\.\.\.|…)\s*$", cleaned)
    )

    if is_truncated:
        reasons.append(
            "Description appears to be truncated."
        )

    # Identify useful job-description sections
    section_patterns = {
        "responsibilities": [
            r"\bresponsibilities\b",
            r"\bwhat you will do\b",
            r"\bwhat you'll do\b",
            r"\bkey duties\b"
        ],
        "requirements": [
            r"\brequirements\b",
            r"\bqualifications\b",
            r"\bwhat we're looking for\b",
            r"\bwhat we are looking for\b",
            r"\bskills required\b"
        ],
        "preferred_skills": [
            r"\bpreferred skills\b",
            r"\bpreferred qualifications\b",
            r"\badditional skills\b"
        ]
    }

    detected_sections = []

    for section, patterns in section_patterns.items():

        for pattern in patterns:

            if re.search(pattern, cleaned, re.IGNORECASE):
                detected_sections.append(section)
                break

    if not detected_sections:
        reasons.append(
            "No recognizable responsibilities or requirements sections found."
        )
    else:
        reasons.append(
            "Detected sections: "
            + ", ".join(detected_sections)
            + "."
        )

    # Classification rules
    if character_count < 200 or word_count < 35:

        quality = "Insufficient"
        can_analyse = False

        reasons.append(
            "Description is too short for reliable job matching."
        )

    elif is_truncated or character_count < 800:

        quality = "Partial"
        can_analyse = True

        reasons.append(
            "Some information is available, but the description may be incomplete."
        )

    elif len(detected_sections) < 2:

        quality = "Partial"
        can_analyse = True

        reasons.append(
            "The description is long enough, but important job sections may be missing."
        )

    else:

        quality = "Complete"
        can_analyse = True

        reasons.append(
            "Description contains sufficient information for job analysis."
        )

    return {
        "quality": quality,
        "can_analyse": can_analyse,
        "character_count": character_count,
        "word_count": word_count,
        "detected_sections": detected_sections,
        "reasons": reasons,
        "cleaned_description": cleaned
    }


# Test the checker independently
if __name__ == "__main__":

    test_description = """
    Job Responsibilities:
    Develop Python applications and machine learning models.

    Requirements:
    Bachelor's degree in Computer Science.
    Knowledge of Python, SQL and Machine Learning.

    Preferred Skills:
    Experience with Docker and AWS Cloud.
    """

    result = assess_job_description(test_description)

    print("\n===== JOB DESCRIPTION QUALITY CHECK =====")

    print("Quality:", result["quality"])
    print("Can Analyse:", result["can_analyse"])
    print("Characters:", result["character_count"])
    print("Words:", result["word_count"])
    print("Sections:", result["detected_sections"])

    print("\nReasons:")

    for reason in result["reasons"]:
        print("-", reason)
