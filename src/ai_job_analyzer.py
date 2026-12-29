import json

from src.ollama_client import ask_ollama

import re

def extract_main_job_description(job_description):
    """
    Remove webpage content outside the actual job description.
    """

    start_marker = re.search(
        r"\bJob description\b",
        job_description,
        re.IGNORECASE
    )

    if not start_marker:
        print("[WARNING] Main job description section not found.")
        return job_description

    content = job_description[start_marker.end():]

    # Stop before the job-board reference and surrounding page content
    end_marker = re.search(
        r"#J-\d+|Read the full description",
        content,
        re.IGNORECASE
    )

    if end_marker:
        content = content[:end_marker.start()]

    return content.strip()


def get_section_text(text, heading, stop_headings=None):
    if stop_headings is None:
        stop_headings = []

    # Support headings such as:
    # Requirements:
    # The "Must-Haves":
    # The "Bonus Points":
    # Job Responsibilities:

    def build_heading_pattern(name):
        escaped = re.escape(name)

        return (
            r"(?im)^[ \t]*"
            r"(?:the\s+)?"
            r"[\"']?"
            + escaped +
            r"[\"']?"
            r"[ \t]*:[ \t]*"
        )

    start_pattern = build_heading_pattern(heading)
    start_match = re.search(start_pattern, text)

    if not start_match:
        return ""

    content_start = start_match.end()
    content_end = len(text)

    for stop_heading in stop_headings:
        stop_pattern = build_heading_pattern(stop_heading)
        stop_match = re.search(
            stop_pattern,
            text[content_start:]
        )

        if stop_match:
            possible_end = content_start + stop_match.start()
            content_end = min(content_end, possible_end)

    return text[content_start:content_end].strip()


def extract_skills_from_section(section_text):
    """
    Extract known skills from one specific JD section.
    """

    skill_patterns = {
        "Python": r"\bpython\b",
        "Java": r"\bjava\b",
        "SQL": r"\bsql\b",
        "SQLite": r"\bsqlite\b",
        "IBM DB2": r"\bibm\s+db2\b",
        "Machine Learning": r"\bmachine learning\b",
        "Data Preprocessing": r"\bdata preprocessing\b",
        "TCP/IP": r"\btcp\s*/\s*ip\b|\btcp\s+ip\b",
        "DNS": r"\bdns\b",
        "HTTP": r"\bhttp\b",
        "Ollama": r"\bollama\b",
        "OpenVINO": r"\bopenvino\b",
        "XGBoost": r"\bxgboost\b",
        "Scikit-learn": r"\bscikit[\s-]*learn\b",
        "Pandas": r"\bpandas\b",
        "NumPy": r"\bnumpy\b",
        "Docker": r"\bdocker\b",
        "AWS": r"\baws\b",
        "Network Security": r"\bnetwork security\b",
        "Traffic Analysis": r"\btraffic analysis\b",
        "AI Application Development": r"\bai application development\b",
        "TensorFlow": r"\btensorflow\b",
        "PyTorch": r"\bpytorch\b",
        "Hugging Face": r"\bhugging\s*face\b",
        "Deep Learning": r"\bdeep learning\b",
        "LLMs": r"\bllms?\b",
        "Generative AI": r"\bgenerative ai\b",
        "NLP": r"\bnlp\b|natural language processing",
        "Computer Vision": r"\bcomputer vision\b",
        "Predictive Analytics": r"\bpredictive analytics\b",
        "Azure": r"\bazure\b",
        "GCP": r"\bgcp\b|google cloud platform",
        "REST APIs": r"\brest(?:ful)?\s+apis?\b",
        "MLOps": r"\bmlops\b",
        "Model Deployment": r"\bmodel deployment\b",
        "Model Evaluation": r"\bmodel evaluation\b",
        "FastAPI": r"\bfastapi\b",
        "Flask": r"\bflask\b",
        "React.js": r"\breact(?:\.js)?\b",
        "Machine Learning Model Development": r"\bmachine learning model development\b",
        "Git": r"\bgit\b",
        "GitHub": r"\bgithub\b",
        "RAG": r"\bRAG\b|Retrieval[- ]Augmented Generation",
        "AI Agents": r"\bAI Agents?\b|\bAgentic AI\b|\bAutonomous Agents?\b",
        "Kubernetes": r"\bkubernetes\b",
    }

    extracted = []

    for skill, pattern in skill_patterns.items():
        if re.search(pattern, section_text, re.IGNORECASE):
            extracted.append(skill)

    return extracted




def classify_skill_mentions(section_text, skills, default_category):
    """
    Classify skills using the clause containing each mention.
    """

    optional_patterns = [
        r"\bpreferred\b",
        r"\bpreferably\b",
        r"\bstrong\s+plus\b",
        r"\bnice\s+to\s+have\b",
        r"\bbonus\b",
        r"\bdesirable\b",
        r"\badvantage(?:ous)?\b",
        r"\bbeneficial\b",
        r"\bwould\s+be\s+(?:an?\s+)?asset\b",
        r"\bis\s+a\s+plus\b"
    ]

    required_patterns = [
        r"\brequired\b",
        r"\bmandatory\b",
        r"\bessential\b",
        r"\bmust[- ]have\b",
        r"\bmust\s+possess\b",
        r"\bminimum\s+requirement\b"
    ]

    classifications = {
        "required": [],
        "preferred": []
    }

    aliases = {
        "LLMs": [
            r"\bLLMs?\b",
            r"\blarge language models?\b"
        ],
        "RAG": [
            r"\bRAG\b",
            r"\bretrieval[- ]augmented generation\b"
        ],
        "AI Agents": [
            r"\bAI agents?\b",
            r"\bagentic AI\b",
            r"\bautonomous agents?\b"
        ]
    }

    # Split text into individual statements.
    statements = []

    for line in section_text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Split sentences.
        sentences = re.split(r"(?<=[.!?])\s+", line)

        for sentence in sentences:

            # Split contrasting clauses.
            clauses = re.split(
                r"\b(?:while|whereas|but|however|although)\b",
                sentence,
                flags=re.IGNORECASE
            )

            statements.extend(
                clause.strip()
                for clause in clauses
                if clause.strip()
            )

    for skill in skills:

        patterns = aliases.get(skill, [re.escape(skill)])

        matching_clauses = []

        for clause in statements:

            if any(
                re.search(pattern, clause, re.IGNORECASE)
                for pattern in patterns
            ):
                matching_clauses.append(clause)

        if not matching_clauses:
            classifications[default_category].append(skill)
            continue

        categories_found = []

        for clause in matching_clauses:

            is_optional = any(
                re.search(pattern, clause, re.IGNORECASE)
                for pattern in optional_patterns
            )

            is_required = any(
                re.search(pattern, clause, re.IGNORECASE)
                for pattern in required_patterns
            )

            if is_required and not is_optional:
                categories_found.append("required")

            elif is_optional and not is_required:
                categories_found.append("preferred")

            else:
                categories_found.append(default_category)

        # Explicit classification within each clause.
        if "required" in categories_found:
            category = "required"

        elif "preferred" in categories_found:
            category = "preferred"

        else:
            category = default_category

        classifications[category].append(skill)

    return classifications


def extract_job_skills_by_section(job_description):
    """
    Extract and classify required and preferred skills.

    Supports traditional headings and nested Must-Haves /
    Bonus Points headings, with optional-phrase detection.
    """

    main_description = extract_main_job_description(
        job_description
    )

    # Traditional section structure.
    required_text = get_section_text(
        main_description,
        "Requirements",
        ["Preferred Skills", "Job Responsibilities",
         "Duties and Responsibilities"]
    )

    preferred_text = get_section_text(
        main_description,
        "Preferred Skills",
        ["Job Responsibilities", "Duties and Responsibilities"]
    )

    # Fallback: nested qualifications structure.
    if not required_text:
        required_text = get_section_text(
            main_description,
            "Must-Haves",
            ["Bonus Points", "Job Responsibilities",
             "Duties and Responsibilities"]
        )

    if not preferred_text:
        preferred_text = get_section_text(
            main_description,
            "Bonus Points",
            ["Job Responsibilities", "Duties and Responsibilities"]
        )

    # Extract known skills from both sections.
    required_section_skills = extract_skills_from_section(
        required_text
    )

    preferred_section_skills = extract_skills_from_section(
        preferred_text
    )

    # Classify skills using the wording around each mention.
    required_classification = classify_skill_mentions(
        required_text,
        required_section_skills,
        "required"
    )

    preferred_classification = classify_skill_mentions(
        preferred_text,
        preferred_section_skills,
        "preferred"
    )

    # Combine the classifications.
    required_skills = (
        required_classification["required"]
        + preferred_classification["required"]
    )

    preferred_skills = (
        required_classification["preferred"]
        + preferred_classification["preferred"]
    )

    # Remove duplicates while preserving order.
    required_skills = list(dict.fromkeys(required_skills))

    # Required classification takes priority if a skill appears
    # in both categories.
    preferred_skills = [
        skill for skill in dict.fromkeys(preferred_skills)
        if skill not in required_skills
    ]

    print("\n--- SECTION EXTRACTION DEBUG ---")

    print("\nRequirements section:")
    print(required_text[:1000])

    print("\nPreferred section:")
    print(preferred_text[:1000])

    print("\nExtracted required skills:")
    print(required_skills)

    print("\nExtracted preferred skills:")
    print(preferred_skills)

    return {
        "required_skills": required_skills,
        "preferred_skills": preferred_skills
    }


# ==========================================
# 1. AI JOB DESCRIPTION ANALYSIS
# ==========================================

def analyse_job_description(job_description):

    system_prompt = """
    You are a job description analysis assistant.

    Your task is to extract information accurately from the
    provided job description.

    STRICT RULES:

    1. Read the original job description carefully.
    2. Only classify skills under the "Requirements" section
    as required skills.
    3. Only classify skills under the "Preferred Skills"
    section as preferred skills.
    4. Do not turn skills mentioned only in Job Responsibilities
    into mandatory requirements.
    5. Do not move preferred skills into required skills.
    6. Do not duplicate a skill between required_skills
    and preferred_skills.
    7. Extract individual skill names, not entire sentences.

    For example:
    "Knowledge of Python and Java programming"
    should become:
    ["Python", "Java"]

    "Familiarity with SQL and relational databases such as
    SQLite or IBM DB2"
    should become:
    ["SQL", "SQLite", "IBM DB2"]

    "Experience with XGBoost or Scikit-learn"
    should become:
    ["XGBoost", "Scikit-learn"]

    8. Keep education requirements separate from technical skills.
    9. Keep fresh graduate eligibility in experience_level.
    10. Do not invent skills, qualifications, or experience.
    11. Preserve the original job title and company name.
    12. Skills described using optional wording such as
        "preferred", "strong plus", "nice to have", "bonus",
        or "advantageous" should be classified as preferred skills,
        even if they appear under Requirements or Must-Haves.
    13. Skills explicitly described as "required", "mandatory",
        or "essential" should remain required skills.
    14. Treat skills under "Bonus Points" as preferred by default,
        and skills under "Must-Haves" as required by default.

    Return valid JSON only, using this structure:

    {
        "job_title": "",
        "company": "",
        "location": "",
        "experience_level": "",
        "education_requirements": [],
        "responsibilities": [],
        "required_skills": [],
        "preferred_skills": [],
        "employment_type": "",
        "job_summary": ""
    }
    """

    prompt = f"""
    Analyse the following job description.

    Pay particular attention to the distinction between
    the three sections:

    1. Job Responsibilities
    2. Requirements
    3. Preferred Skills

    JOB DESCRIPTION:

    {job_description}

    Return the information using the required JSON structure.
    Do not add requirements that are not stated in the
    original Requirements section.
    """

    response = ask_ollama(
        prompt=prompt,
        system_prompt=system_prompt
    )

    if not response:
        return None

    try:
        # Extract JSON from the AI response
        start = response.find("{")
        end = response.rfind("}") + 1

        if start == -1 or end == 0:
            print("Error: AI did not return valid JSON.")
            return None

        json_text = response[start:end]

        analysis = json.loads(json_text)

        # Use Python to extract skills from the original JD sections.
        # This prevents Ollama from mixing responsibilities
        # with required and preferred skills.

        verified_skills = extract_job_skills_by_section(
            job_description
        )

        analysis["required_skills"] = verified_skills[
            "required_skills"
        ]

        analysis["preferred_skills"] = verified_skills[
            "preferred_skills"
        ]

        return analysis

    except json.JSONDecodeError:
        print("Error: Unable to decode AI response.")
        print("Raw AI response:")
        print(response)

        return None


# ==========================================
# 2. DISPLAY AI ANALYSIS
# ==========================================

def display_ai_analysis(analysis):

    if not analysis:
        print("No analysis available.")
        return

    print("\n========================================")
    print("       AI JOB DESCRIPTION ANALYSIS")
    print("========================================")

    print("\nJob Title:", analysis.get("job_title"))
    print("Company:", analysis.get("company"))
    print("Location:", analysis.get("location"))

    print(
        "Experience Level:",
        analysis.get("experience_level")
    )

    print(
        "Employment Type:",
        analysis.get("employment_type")
    )

    print("\nEducation Requirements:")

    for item in analysis.get("education_requirements", []):
        print("-", item)

    print("\nResponsibilities:")

    for item in analysis.get("responsibilities", []):
        print("-", item)

    print("\nRequired Skills:")

    for skill in analysis.get("required_skills", []):
        print("-", skill)

    print("\nPreferred Skills:")

    for skill in analysis.get("preferred_skills", []):
        print("-", skill)

    print("\nJob Summary:")
    print(analysis.get("job_summary"))

    print("\n========================================")


# ==========================================
# 3. TEST AI JOB DESCRIPTION ANALYSIS
# ==========================================

if __name__ == "__main__":

    job_description = """
    Job Title: Junior AI Engineer

    Company: ABC Technology Sdn Bhd

    Location: Kuala Lumpur, Malaysia

    Employment Type: Full Time

    Job Responsibilities:
    - Develop and maintain AI and machine learning applications.
    - Build and integrate REST APIs.
    - Work with Python to develop backend services.
    - Collaborate with software engineers to implement AI solutions.
    - Test, debug, and improve AI application performance.

    Requirements:
    - Bachelor's degree in Computer Science or a related field.
    - Knowledge of Python programming.
    - Understanding of machine learning concepts.
    - Familiarity with REST APIs and FastAPI.
    - Knowledge of SQL databases.
    - Fresh graduates are encouraged to apply.

    Preferred Skills:
    - Experience with TensorFlow or PyTorch.
    - Knowledge of Large Language Models (LLMs).
    - Familiarity with Git and GitHub.
    """

    print("Sending job description to Qwen...")

    analysis = analyse_job_description(job_description)

    display_ai_analysis(analysis)
