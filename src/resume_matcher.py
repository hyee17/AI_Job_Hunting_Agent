
import re


# --------------------------------------------------
# 1. SKILL ALIASES
# --------------------------------------------------

# These are treated as equivalent names for matching.
SKILL_ALIASES = {
    "python": ["python", "python programming"],
    "java": ["java", "java programming"],
    "sql": ["sql", "structured query language"],
    "machine learning": [
        "machine learning",
        "ml"
    ],
    "large language models": [
        "large language models",
        "llm",
        "llms",
        "llm integration"
    ],
    "rest api": [
        "rest api",
        "rest apis",
        "restful api",
        "restful apis"
    ],
    "fastapi": ["fastapi", "fast api"],
    "tensorflow": ["tensorflow"],
    "pytorch": ["pytorch"],
    "git": ["git"],
    "github": ["github"],
    "sqlite": ["sqlite"],
    "ibm db2": ["ibm db2", "db2"],
    "pandas": ["pandas"],
    "numpy": ["numpy"],
    "scikit-learn": [
        "scikit-learn",
        "scikit learn",
        "sklearn"
    ],
    "xgboost": ["xgboost"],
    "docker": ["docker"],
    "aws": ["aws", "aws cloud"],
    "react.js": ["react.js", "reactjs", "react"],
    "flask": ["flask"],
    "ollama": ["ollama"],
    "openvino": ["openvino"],
    "wireshark": ["wireshark"],
    "snort": ["snort"],
    "tcp/ip": ["tcp/ip", "tcp ip"],
    "dns": ["dns"],
    "http": ["http"],
    "network security": ["network security"],
    "data preprocessing": ["data preprocessing"],
    "cybersecurity": ["cybersecurity", "cyber security"],
    "relational databases": ["relational databases"],
    "traffic analysis": ["traffic analysis"],
    "network monitoring": ["network monitoring"],
    "ai application development": ["ai application development"],
    "ids/ips": ["ids/ips", "ids ips"],
    "RAG": [
        "RAG",
        "Retrieval-Augmented Generation",
        "Retrieval Augmented Generation"
    ],
    "AI Agents": [
        "AI Agents",
        "AI Agent",
        "Agentic AI",
        "Autonomous Agents"
    ],
}


# Related skills are transferable, not direct matches.
TRANSFERABLE_SKILLS = {
    "rest api": ["fastapi"],
    "machine learning": [
        "xgboost",
        "scikit-learn",
        "tensorflow",
        "pytorch"
    ],
    "large language models": [
        "ollama",
        "llm integration"
    ],
    "network security": [
        "ids/ips",
        "ddos detection",
        "traffic analysis",
        "network monitoring"
    ],
    "sql databases": ["sqlite", "ibm db2"],
    "cloud computing": ["aws", "docker"],
    "relational databases": ["sqlite", "ibm db2"],
}


# --------------------------------------------------
# 2. TEXT NORMALIZATION
# --------------------------------------------------

def normalize_text(text):
    """Convert text into a consistent format."""

    text = str(text).lower().strip()
    text = text.replace("-", " ")
    text = text.replace("_", " ")
    text = re.sub(r"\s+", " ", text)

    return text


def normalize_skill(skill):
    """Return the standard name of a skill."""

    normalized = normalize_text(skill)

    for standard_name, aliases in SKILL_ALIASES.items():
        normalized_aliases = [
            normalize_text(alias) for alias in aliases
        ]

        if normalized in normalized_aliases:
            return standard_name

    return normalized


# --------------------------------------------------
# 3. EXTRACT JOB SKILLS
# --------------------------------------------------

def clean_skill_list(skills):
    """Convert a skill field into a clean list of strings."""

    if skills is None:
        return []

    if isinstance(skills, str):
        skills = [skills]

    if not isinstance(skills, list):
        return []

    cleaned = []

    for skill in skills:
        if isinstance(skill, str) and skill.strip():
            cleaned.append(skill.strip())

        elif isinstance(skill, dict):
            name = skill.get("skill")

            if isinstance(name, str) and name.strip():
                cleaned.append(name.strip())

    return cleaned


def extract_skills_from_phrase(phrase):
    """
    Extract individual known skills from a longer
    job requirement sentence.
    """

    normalized_phrase = normalize_text(phrase)
    extracted_skills = []

    for standard_name, aliases in SKILL_ALIASES.items():

        for alias in aliases:

            normalized_alias = normalize_text(alias)

            pattern = (
                r"(?<![a-z0-9])"
                + re.escape(normalized_alias)
                + r"(?![a-z0-9])"
            )

            if re.search(pattern, normalized_phrase):

                if standard_name not in extracted_skills:
                    extracted_skills.append(standard_name)

                break

    # Preserve unknown requirements instead of silently
    # discarding them.
    if not extracted_skills:
        extracted_skills.append(phrase.strip())

    return extracted_skills


def extract_job_requirements(job_analysis):
    """
    Extract individual skills from required and
    preferred job requirements.
    """

    raw_required = clean_skill_list(
        job_analysis.get("required_skills", [])
    )

    raw_preferred = clean_skill_list(
        job_analysis.get("preferred_skills", [])
    )

    required_skills = []
    preferred_skills = []

    for phrase in raw_required:
        required_skills.extend(
            extract_skills_from_phrase(phrase)
        )

    for phrase in raw_preferred:
        preferred_skills.extend(
            extract_skills_from_phrase(phrase)
        )

    # Remove duplicate skills while preserving order.
    required_skills = list(dict.fromkeys(required_skills))
    preferred_skills = list(dict.fromkeys(preferred_skills))

    return {
        "required_skills": required_skills,
        "preferred_skills": preferred_skills
    }


# --------------------------------------------------
# 4. BUILD CANDIDATE SKILL EVIDENCE
# --------------------------------------------------

def build_candidate_skill_evidence(candidate_profile):
    """
    Collect candidate skills from:
    1. Technical skills
    2. Project experience

    Each skill keeps its source as evidence.
    """

    skill_evidence = {}

    def add_skill(skill, source):
        normalized_skill = normalize_skill(skill)

        if not normalized_skill:
            return

        if normalized_skill not in skill_evidence:
            skill_evidence[normalized_skill] = []

        if source not in skill_evidence[normalized_skill]:
            skill_evidence[normalized_skill].append(source)

    # Technical skills
    technical_skills = candidate_profile.get(
        "technical_skills", {}
    )

    if isinstance(technical_skills, dict):
        for category, skills in technical_skills.items():

            for skill in clean_skill_list(skills):
                add_skill(
                    skill,
                    f"Technical Skills - {category}"
                )

    # Project experience
    projects = candidate_profile.get(
        "project_experience", []
    )

    if isinstance(projects, list):
        for project in projects:

            if not isinstance(project, dict):
                continue

            project_name = project.get(
                "name", "Unnamed Project"
            )

            add_skill(
                project_name,
                f"Project - {project_name}"
            )

            for skill in clean_skill_list(
                project.get("skills", [])
            ):
                add_skill(
                    skill,
                    f"Project - {project_name}"
                )

    return skill_evidence


# --------------------------------------------------
# 5. CHECK DIRECT AND TRANSFERABLE MATCHES
# --------------------------------------------------

def find_transferable_evidence(
    required_skill,
    candidate_evidence
):
    """Find related candidate skills for a job requirement."""

    normalized_requirement = normalize_skill(required_skill)

    related_skills = TRANSFERABLE_SKILLS.get(
        normalized_requirement, []
    )

    matches = []

    for related_skill in related_skills:
        normalized_related = normalize_skill(related_skill)

        if normalized_related in candidate_evidence:
            matches.append({
                "skill": normalized_related,
                "evidence": candidate_evidence[
                    normalized_related
                ]
            })

    return matches


def match_single_skill(skill, candidate_evidence):
    """Classify one job skill."""

    normalized_skill = normalize_skill(skill)

    # Direct match
    if normalized_skill in candidate_evidence:
        return {
            "status": "matched",
            "skill": skill,
            "evidence": candidate_evidence[normalized_skill]
        }

    # Transferable match
    transferable = find_transferable_evidence(
        skill,
        candidate_evidence
    )

    if transferable:
        return {
            "status": "transferable",
            "skill": skill,
            "evidence": transferable
        }

    # No evidence found
    return {
        "status": "not_listed",
        "skill": skill,
        "evidence": []
    }



def evaluate_experience_suitability(job_description, candidate_profile):
    """
    Evaluate whether the candidate's experience level
    is suitable for the job requirements.

    This uses Python-based text matching rather than
    relying entirely on the AI-generated experience level.
    """

    description = job_description.lower()

    candidate_level = (
        candidate_profile
        .get("candidate", {})
        .get("experience_level", "Not specified")
    )

    candidate_level_lower = candidate_level.lower()

    result = {
        "candidate_experience": candidate_level,
        "required_experience": "Not specified",
        "suitability": "Unknown",
        "reason": "No clear experience requirement was identified."
    }

    # 1. Check whether fresh graduates are welcome
    fresh_graduate_patterns = [
        r"fresh graduates? (?:are )?(?:welcome|encouraged|may apply)",
        r"graduates? with no experience",
        r"no experience required",
        r"entry[- ]level",
        r"graduate trainee"
    ]

    for pattern in fresh_graduate_patterns:
        if re.search(pattern, description):
            result["required_experience"] = "Fresh Graduate / Entry Level"
            result["suitability"] = "Suitable"
            result["reason"] = (
                "The job description indicates that "
                "fresh graduates or entry-level candidates "
                "are welcome."
            )
            return result

    # 2. Identify years of experience
    year_pattern = (
        r"(\d+)\s*(?:-|–|to)\s*(\d+)\s*"
        r"(?:years?|yrs?)\s+"
        r"(?:of\s+)?"
        r"(?:[\w/-]+\s+){0,4}"
        r"experience"
    )

    year_match = re.search(year_pattern, description)

    # 3. Identify minimum experience requirements
    minimum_pattern = (
        r"(?:at least|minimum of|min\.?)\s+"
        r"(\d+)\s*(?:years?|yrs?)\s+"
        r"(?:of\s+)?"
        r"(?:[\w/-]+\s+){0,4}"
        r"experience"
    )

    minimum_match = re.search(minimum_pattern, description)

    # 4. Identify requirements such as 5+ years
    maximum_pattern = (
        r"(\d+)\s*\+\s*(?:years?|yrs?)\s+"
        r"(?:of\s+)?"
        r"(?:[\w/-]+\s+){0,4}"
        r"experience"
    )

    maximum_match = re.search(maximum_pattern, description)

    minimum_years = None
    maximum_years = None

    if year_match:
        minimum_years = int(year_match.group(1))
        maximum_years = int(year_match.group(2))

        result["required_experience"] = (
            f"{minimum_years}-{maximum_years} years"
        )

    elif minimum_match:
        minimum_years = int(minimum_match.group(1))

        result["required_experience"] = (
            f"At least {minimum_years} years"
        )

    elif maximum_match:
        minimum_years = int(maximum_match.group(1))

        result["required_experience"] = (
            f"{minimum_years}+ years"
        )

    else:
        return result

    # 5. Check whether the experience is optional
    matched_text = (
        year_match.group(0) if year_match
        else minimum_match.group(0) if minimum_match
        else maximum_match.group(0)
    )

    match_position = description.find(matched_text)

    surrounding_text = description[
        max(0, match_position - 100):
        match_position + len(matched_text) + 100
    ]

    optional_phrases = [
        "preferred",
        "preferably",
        "nice to have",
        "strong plus",
        "bonus",
        "advantage"
    ]

    if any(
        phrase in surrounding_text
        for phrase in optional_phrases
    ):
        result["suitability"] = "Potentially Suitable"
        result["reason"] = (
            "The experience requirement appears to be "
            "preferred rather than strictly mandatory."
        )
        return result

    # 6. Evaluate against candidate experience level
    is_fresh_graduate = (
        "fresh graduate" in candidate_level_lower
        or "entry level" in candidate_level_lower
    )

    if is_fresh_graduate:

        
        if maximum_years is not None:

            if maximum_years <= 2:
                result["suitability"] = "Suitable"
                result["reason"] = (
                    "The experience requirement is relatively "
                    "accessible to an entry-level candidate."
                )

            elif minimum_years <= 2 and maximum_years <= 3:
                result["suitability"] = "Potentially Suitable"
                result["reason"] = (
                    "The job requires some experience, but "
                    "the candidate may still consider applying."
                )

            elif minimum_years >= 5:
                result["suitability"] = "Not Suitable"
                result["reason"] = (
                    "The minimum experience requirement is "
                    "significantly above the candidate's "
                    "entry-level background."
                )

            else:
                result["suitability"] = "Experience Gap"
                result["reason"] = (
                    "The employer expects several years of "
                    "experience, which exceeds the candidate's "
                    "entry-level background."
                )

        else:

            if minimum_years <= 2:
                result["suitability"] = "Potentially Suitable"
                result["reason"] = (
                    "The minimum experience requirement is "
                    "relatively accessible, but the full "
                    "experience range is not specified."
                )

            elif minimum_years <= 4:
                result["suitability"] = "Experience Gap"
                result["reason"] = (
                    "The employer expects several years of "
                    "experience beyond the candidate's "
                    "entry-level background."
                )

            else:
                result["suitability"] = "Not Suitable"
                result["reason"] = (
                    "The minimum experience requirement is "
                    "significantly above the candidate's "
                    "entry-level background."
                )

    return result


# --------------------------------------------------
# 6. GENERATE MATCHING REPORT
# --------------------------------------------------

def analyse_resume_match(
    job_analysis,
    candidate_profile,
    job_description=None
):
    """
    Compare job requirements against candidate skills.

    Required and preferred skills are evaluated separately.
    Only required skills affect the matching percentage.
    """

    job_requirements = extract_job_requirements(job_analysis)

    candidate_evidence = build_candidate_skill_evidence(
        candidate_profile
    )

    result = {
        "job_title": job_analysis.get(
            "job_title", "Not specified"
        ),
        "company": job_analysis.get(
            "company", "Not specified"
        ),
        "required": {
            "matched": [],
            "transferable": [],
            "missing": []
        },
        "preferred": {
            "matched": [],
            "transferable": [],
            "missing": []
        },
        "match_percentage": None,
        "fit_level": "Not Evaluated",
        "experience_suitability": {
            "candidate_experience": candidate_profile
                .get("candidate", {})
                .get("experience_level", "Not specified"),
            "required_experience": "Not specified",
            "suitability": "Unknown",
            "reason": "No job description was provided."
        },
    }

    # Evaluate experience suitability separately
    if job_description:

        result["experience_suitability"] = (
            evaluate_experience_suitability(
                job_description,
                candidate_profile
            )
        )

    # ------------------------------------------
    # 1. Evaluate required skills
    # ------------------------------------------

    for skill in job_requirements["required_skills"]:

        match = match_single_skill(
            skill,
            candidate_evidence
        )

        if match["status"] == "matched":

            result["required"]["matched"].append(match)

        elif match["status"] == "transferable":

            result["required"]["transferable"].append(match)

        else:

            result["required"]["missing"].append({
                "skill": skill,
                "reason": (
                    "No direct or defined transferable "
                    "evidence was found in the candidate profile."
                )
            })

    # ------------------------------------------
    # 2. Evaluate preferred skills
    # ------------------------------------------

    for skill in job_requirements["preferred_skills"]:

        match = match_single_skill(
            skill,
            candidate_evidence
        )

        if match["status"] == "matched":

            result["preferred"]["matched"].append(match)

        elif match["status"] == "transferable":

            result["preferred"]["transferable"].append(match)

        else:

            result["preferred"]["missing"].append({
                "skill": skill,
                "reason": (
                    "This preferred skill is not listed "
                    "in the candidate profile."
                )
            })

    # ------------------------------------------
    # 3. Calculate required skill coverage
    # ------------------------------------------

    required_total = (
        len(result["required"]["matched"])
        + len(result["required"]["transferable"])
        + len(result["required"]["missing"])
    )

    if required_total > 0:

        direct_count = len(
            result["required"]["matched"]
        )

        transferable_count = len(
            result["required"]["transferable"]
        )

        # Direct match = 1 point
        # Transferable match = 0.5 point

        score = (
            direct_count + (transferable_count * 0.5)
        ) / required_total * 100

        result["match_percentage"] = round(score, 2)

        # Determine fit level.

        if score >= 75:

            result["fit_level"] = "Strong Match"

        elif score >= 50:

            result["fit_level"] = "Moderate Match"

        else:

            result["fit_level"] = "Low Match"

    # ------------------------------------------
    # 4. Return complete matching report
    # ------------------------------------------

    return result

# --------------------------------------------------
# 7. TEST THE MATCHING ENGINE
# --------------------------------------------------

if __name__ == "__main__":

    from src.profile_loader import profile

    test_descriptions = [
        "Fresh graduates are welcome. No experience required.",
        "Requires 0-2 years of experience.",
        "Requires 1-3 years of hands-on experience.",
        "Requires 2-5 years of hands-on experience.",
        "Requires 5+ years of professional experience."
    ]

    for description in test_descriptions:

        result = evaluate_experience_suitability(
            description,
            profile
        )

        print("\nJob:", description)
        print("Requirement:", result["required_experience"])
        print("Suitability:", result["suitability"])
        print("Reason:", result["reason"])