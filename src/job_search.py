
import requests

from src.adzuna_api import search_adzuna_jobs
from src.jooble_api import search_jooble_jobs
from src.profile_loader import profile
from src.job_tracker import initialize_database, save_jobs


# --------------------------------------------------
# 1. Convert Adzuna jobs into a common format
# --------------------------------------------------

def normalize_adzuna_job(job):

    salary_min = job.get("salary_min")
    salary_max = job.get("salary_max")

    if salary_min is not None or salary_max is not None:
        salary = f"{salary_min or 'N/A'} - {salary_max or 'N/A'}"
    else:
        salary = "Not available"

    return {
        "source": "Adzuna",
        "title": job.get("title", "Not available"),
        "company": job.get("company", {}).get(
            "display_name", "Not available"
        ),
        "location": job.get("location", {}).get(
            "display_name", "Not available"
        ),
        "description": job.get("description", "Not available"),
        "salary": salary,
        "employment_type": (
            job.get("contract_type")
            or job.get("contract_time")
            or "Not available"
        ),
        "link": job.get("redirect_url", "Not available")
    }


# --------------------------------------------------
# 2. Convert Jooble jobs into a common format
# --------------------------------------------------

def normalize_jooble_job(job):

    return {
        "source": "Jooble",
        "title": job.get("title", "Not available"),
        "company": job.get("company", "Not available"),
        "location": job.get("location", "Not available"),
        "description": job.get("snippet", "Not available"),
        "salary": job.get("salary", "Not available"),
        "employment_type": job.get("type", "Not available"),
        "link": job.get("link", "Not available")
    }


# --------------------------------------------------
# 3. Remove duplicate job listings
# --------------------------------------------------

def remove_duplicate_jobs(jobs):

    unique_jobs = []
    seen_jobs = set()

    for job in jobs:

        title = job["title"].strip().lower()
        company = job["company"].strip().lower()
        location = job["location"].strip().lower()

        # Use title, company and location to identify duplicates
        if title != "not available" and company != "not available":

            job_key = (title, company, location)

        else:
            # Use the application link if details are incomplete
            job_key = job["link"].strip().lower()

        if job_key not in seen_jobs:

            seen_jobs.add(job_key)
            unique_jobs.append(job)

    return unique_jobs


# --------------------------------------------------
# 4. Search both job platforms
# --------------------------------------------------

def search_all_jobs(
    keywords,
    jooble_location="Kuala Lumpur",
    adzuna_location="Singapore",
    results_per_page=10
):

    all_jobs = []

    print("\n========================================")
    print("       COMBINED JOB SEARCH SYSTEM")
    print("========================================")

    # Search Jooble Malaysia
    print("\n[1] Searching Jooble Malaysia...")

    try:

        jooble_jobs = search_jooble_jobs(
            keywords=keywords,
            location=jooble_location,
            results_per_page=results_per_page
        )

        normalized_jooble = [
            normalize_jooble_job(job)
            for job in jooble_jobs
        ]

        all_jobs.extend(normalized_jooble)

        print("Jooble listings added:", len(normalized_jooble))

    except requests.exceptions.RequestException as error:

        print("Jooble request failed:", type(error).__name__)

    except ValueError as error:

        print("Jooble configuration error:", error)

    # Search Adzuna Singapore
    print("\n[2] Searching Adzuna Singapore...")

    try:

        adzuna_jobs = search_adzuna_jobs(
            keywords=keywords,
            location=adzuna_location,
            country="sg",
            results_per_page=results_per_page
        )

        normalized_adzuna = [
            normalize_adzuna_job(job)
            for job in adzuna_jobs
        ]

        all_jobs.extend(normalized_adzuna)

        print("Adzuna listings added:", len(normalized_adzuna))

    except requests.exceptions.RequestException as error:

        print("Adzuna request failed:", type(error).__name__)

    except ValueError as error:

        print("Adzuna configuration error:", error)

    # Remove duplicates
    unique_jobs = remove_duplicate_jobs(all_jobs)

    print("\n========================================")
    print("             SEARCH SUMMARY")
    print("========================================")

    print("Total listings collected:", len(all_jobs))
    print("Unique listings:", len(unique_jobs))
    print("Duplicates removed:", len(all_jobs) - len(unique_jobs))

    return unique_jobs



# --------------------------------------------------
# 4.7.1. Define search keywords for all career areas
# --------------------------------------------------

ROLE_SEARCH_QUERIES = {

    "AI Engineer": "Junior AI Engineer",

    "Data Engineer": "Junior Data Engineer",

    "QA / Software Tester": "Junior QA Engineer",

    "Cybersecurity": "Junior Cybersecurity Analyst",

    "AI-Assisted Full-Stack Developer": "Junior AI Full Stack Developer"
}


# --------------------------------------------------
# 4.7.2. Search jobs across all career areas
# --------------------------------------------------

def search_jobs_for_all_roles(
    jooble_location="Kuala Lumpur",
    adzuna_location="Singapore",
    results_per_page=10
):

    all_jobs = []

    print("\n========================================")
    print("          MULTI-ROLE JOB SEARCH")
    print("========================================")

    # Search each career area
    for role, keywords in ROLE_SEARCH_QUERIES.items():

        print("\n")
        print("=" * 60)
        print("Career Area:", role)
        print("Search Keywords:", keywords)
        print("=" * 60)

        # Search both Jooble and Adzuna
        role_jobs = search_all_jobs(
            keywords=keywords,
            jooble_location=jooble_location,
            adzuna_location=adzuna_location,
            results_per_page=results_per_page
        )

        # Record which search category found each job
        for job in role_jobs:

            job_result = job.copy()

            job_result["search_category"] = role

            all_jobs.append(job_result)

        print(
            "Listings collected for",
            role,
            ":",
            len(role_jobs)
        )

    # Remove duplicates across all career areas
    unique_jobs = remove_duplicate_jobs(all_jobs)

    print("\n========================================")
    print("       MULTI-ROLE SEARCH SUMMARY")
    print("========================================")

    print("Career Areas Searched:", len(ROLE_SEARCH_QUERIES))
    print("Total Listings Collected:", len(all_jobs))
    print("Unique Listings:", len(unique_jobs))
    print("Duplicates Removed:", len(all_jobs) - len(unique_jobs))

    return unique_jobs


# --------------------------------------------------
# 5. Display combined job listings
# --------------------------------------------------

def display_combined_jobs(jobs):

    print("\n========================================")
    print("          COMBINED JOB LISTINGS")
    print("========================================")

    if not jobs:

        print("No job listings available.")
        return

    for index, job in enumerate(jobs, start=1):

        print(f"\nJob {index}")
        print("Source:", job["source"])
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])

        print("Description:", job["description"][:300])
        print("Salary:", job["salary"])
        print("Employment Type:", job["employment_type"])
        print("Application Link:", job["link"])

        print("-" * 60)



# --------------------------------------------------
# 7. Define preferred career areas
# --------------------------------------------------

ROLE_KEYWORDS = {
    "AI Engineer": [
        "ai engineer",
        "artificial intelligence engineer",
        "machine learning engineer",
        "generative ai engineer",
        "ai developer",
        "llm engineer"
    ],

    "Data Engineer": [
        "data engineer",
        "data pipeline",
        "data warehouse",
        "etl developer",
        "data integration"
    ],

    "QA / Software Tester": [
        "qa engineer",
        "quality assurance",
        "software tester",
        "test engineer",
        "manual testing",
        "automation testing"
    ],

    "Cybersecurity": [
        "cybersecurity",
        "cyber security",
        "security analyst",
        "soc analyst",
        "network security",
        "information security",
        "penetration testing"
    ]
}


# --------------------------------------------------
# 8. Identify suitable career areas
# --------------------------------------------------

def detect_job_roles(job):

    title = job.get("title", "").lower()
    description = job.get("description", "").lower()

    job_text = title + " " + description

    matched_roles = []

    # Check the first four career areas
    for role, keywords in ROLE_KEYWORDS.items():

        for keyword in keywords:

            if keyword in job_text:
                matched_roles.append(role)
                break

    # AI-Assisted Full-Stack Developer
    full_stack_keywords = [
        "full stack",
        "full-stack",
        "fullstack",
        "frontend",
        "front-end",
        "backend",
        "back-end",
        "react.js"
    ]

    ai_keywords = [ 
        "artificial intelligence",
        "generative ai",
        "machine learning",
        "large language model",
        "llm",
        "ai integration"
    ]

    has_full_stack = any(
        keyword in job_text
        for keyword in full_stack_keywords
    )

    import re

    has_ai = bool(
        re.search(r"\bai\b", job_text)
    ) or any(
        keyword in job_text
        for keyword in ai_keywords
    )

    if has_full_stack and has_ai:
        matched_roles.append("AI-Assisted Full-Stack Developer")

    return matched_roles


# --------------------------------------------------
# 9. Identify job location
# --------------------------------------------------

def detect_job_location(job):

    location = job.get("location", "").lower()

    klang_valley_keywords = [
        "kuala lumpur",
        "selangor",
        "petaling jaya",
        "cyberjaya",
        "shah alam",
        "subang jaya",
        "klang",
        "putrajaya",
        "puchong"
    ]

    if "singapore" in location:
        return "Singapore"

    if any(
        keyword in location
        for keyword in klang_valley_keywords
    ):
        return "Klang Valley"

    if not location or location == "not available":
        return "Unspecified"

    return "Other"


# --------------------------------------------------
# 10. Identify experience level
# --------------------------------------------------

def detect_experience_level(job):

    title = job.get("title", "").lower()
    description = job.get("description", "").lower()

    experienced_keywords = [
        "senior",
        "lead",
        "principal",
        "manager",
        "director",
        "head of",
        "staff engineer",
        "vp",
        "vice president"
    ]

    entry_keywords = [
        "fresh graduate",
        "fresh graduates",
        "entry level",
        "entry-level",
        "junior",
        "graduate",
        "no experience",
        "0-2 years",
        "1-2 years"
    ]

    # Check seniority in job title first
    if any(keyword in title for keyword in experienced_keywords):
        return "Experienced"

    # Check experience requirements in description
    if any(keyword in description for keyword in [
        "5+ years",
        "5 years of experience"
    ]):
        return "Experienced"

    if any(keyword in description for keyword in entry_keywords):
        return "Entry Level"

    if any(keyword in title for keyword in entry_keywords):
        return "Entry Level"

    return "Unspecified"


# --------------------------------------------------
# 11. Identify workplace arrangement
# --------------------------------------------------

def detect_work_mode(job):

    title = job.get("title", "").lower()
    description = job.get("description", "").lower()

    job_text = title + " " + description

    work_modes = []

    if "remote" in job_text or "work from home" in job_text:
        work_modes.append("Remote")

    if "hybrid" in job_text:
        work_modes.append("Hybrid")

    if (
        "on-site" in job_text
        or "onsite" in job_text
        or "office-based" in job_text
    ):
        work_modes.append("On-site")

    if not work_modes:
        return ["Unspecified"]

    return work_modes



# --------------------------------------------------
# 12. Identify employment type
# --------------------------------------------------

def detect_employment_type(job):

    title = job.get("title", "").lower()
    employment = job.get("employment_type", "").lower()
    description = job.get("description", "").lower()

    job_text = title + " " + employment + " " + description

    part_time_keywords = [
        "part-time",
        "part time",
        "internship",
        "intern",
        "contract"
    ]

    full_time_keywords = [
        "full-time",
        "full time",
        "permanent"
    ]

    if any(keyword in job_text for keyword in part_time_keywords):
        return "Not Full-Time"

    if any(keyword in job_text for keyword in full_time_keywords):
        return "Full-Time"

    return "Unspecified"



# --------------------------------------------------
# 13. Filter job listings
# --------------------------------------------------

def filter_jobs(
    jobs,
    selected_roles=None,
    selected_locations=None,
    selected_work_modes=None,
    entry_level_only=True,
    full_time_only=True
):

    filtered_jobs = []

    for job in jobs:

        # Identify job information
        matched_roles = detect_job_roles(job)
        location = detect_job_location(job)
        experience = detect_experience_level(job)
        work_modes = detect_work_mode(job)
        employment = detect_employment_type(job)

        # Filter by career area
        if selected_roles:

            if not any(
                role in matched_roles
                for role in selected_roles
            ):
                continue

        # Filter by location
        if selected_locations:

            if (
                location != "Unspecified"
                and location not in selected_locations
            ):
                continue

        # Filter by experience
        if entry_level_only and experience == "Experienced":
            continue

        # Filter by workplace arrangement
        if selected_work_modes:

            if (
                "Unspecified" not in work_modes
                and not any(
                    mode in work_modes
                    for mode in selected_work_modes
                )
            ):
                continue

        # Filter by employment type
        if full_time_only and employment == "Not Full-Time":
            continue

        # Add detected information to the job
        job_result = job.copy()

        job_result["matched_roles"] = matched_roles
        job_result["detected_location"] = location
        job_result["experience_level"] = experience
        job_result["work_modes"] = work_modes
        job_result["detected_employment"] = employment

        filtered_jobs.append(job_result)

    return filtered_jobs


# --------------------------------------------------
# 14. Display filtered job listings
# --------------------------------------------------

def display_filtered_jobs(jobs):

    print("\n========================================")
    print("           FILTERED JOB LISTINGS")
    print("========================================")

    if not jobs:
        print("No matching jobs found.")
        return

    for index, job in enumerate(jobs, start=1):

        print(f"\nJob {index}")
        print("Source:", job["source"])
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])

        print("Matched Career Areas:", 
              ", ".join(job["matched_roles"]) or "Unclassified")

        print("Experience:", job["experience_level"])
        print("Workplace:", ", ".join(job["work_modes"]))
        print("Employment:", job["detected_employment"])

        print("Application Link:", job["link"])

        print("-" * 60)



# --------------------------------------------------
# 16. Build candidate skill profile
# --------------------------------------------------

def get_candidate_skills():

    candidate_skills = set()

    # Get technical skills from candidate profile
    technical_skills = profile.get("technical_skills", {})

    for skill_list in technical_skills.values():
        for skill in skill_list:
            candidate_skills.add(skill.lower())

    # Include skills from project experience
    projects = profile.get("project_experience", [])

    for project in projects:
        for skill in project.get("skills", []):
            candidate_skills.add(skill.lower())

    # Recognise LLM integration project experience
    if "llm integration" in candidate_skills:
        candidate_skills.add("llms")

    # Include candidate's education specialization
    education = profile.get("candidate", {}).get("education", {})

    specialization = education.get(
        "specialization", ""
    ).lower()

    if "cybersecurity" in specialization:
        candidate_skills.add("cybersecurity")

    return candidate_skills


# --------------------------------------------------
# 17. Define job skill catalogue and aliases
# --------------------------------------------------

JOB_SKILL_CATALOGUE = {

    "Python": ["python"],

    "Java": ["java"],

    "JavaScript": ["javascript"],

    "React.js": ["react.js", "reactjs", "react"],

    "SQL": ["sql"],

    "FastAPI": ["fastapi"],

    "Flask": ["flask"],

    "REST API": ["rest api", "rest apis", "restful api"],

    "Machine Learning": [
        "machine learning",
        "machine-learning"
    ],

    "Deep Learning": ["deep learning"],

    "TensorFlow": ["tensorflow"],

    "PyTorch": ["pytorch"],

    "LLMs": [
        "large language models",
        "large language model",
        "llm",
        "llms"
    ],

    "Ollama": ["ollama"],

    "OpenVINO": ["openvino"],

    "Git": ["git"],

    "GitHub": ["github"],

    "Docker": ["docker"],

    "AWS": ["aws", "amazon web services"],

    "SQLite": ["sqlite"],

    "XGBoost": ["xgboost"],

    "Cybersecurity": [
        "cybersecurity",
        "cyber security"
    ],

    "Network Security": ["network security"],

    "Wireshark": ["wireshark"],

    "Snort": ["snort"],

    "TCP/IP": ["tcp/ip"],

    "Pandas": ["pandas"],

    "NumPy": ["numpy"],

    "Scikit-learn": [
        "scikit-learn",
        "scikit learn"
    ]
}


# --------------------------------------------------
# 18. Find skills mentioned in job description
# --------------------------------------------------

def extract_job_matching_skills(job):

    import re

    job_text = (
        job.get("title", "")
        + " "
        + job.get("description", "")
    ).lower()

    identified_skills = []

    for skill, aliases in JOB_SKILL_CATALOGUE.items():

        for alias in aliases:

            # Match whole terms to reduce accidental matches
            pattern = r"(?<!\w)" + re.escape(alias) + r"(?!\w)"

            if re.search(pattern, job_text):

                identified_skills.append(skill)
                break

    return identified_skills


# --------------------------------------------------
# 19. Compare candidate skills with job skills
# --------------------------------------------------

def compare_job_skills(job_skills, candidate_skills):

    matched_skills = []
    missing_skills = []

    # Map different skill names to the same meaning
    skill_aliases = {
        "aws": ["aws", "aws cloud"],
        "rest api": ["rest api", "rest apis", "restful api"],
        "llms": [
            "llm",
            "llms",
            "large language models",
            "large language model"
        ],
        "machine learning": [
            "machine learning",
            "machine-learning"
        ],
        "react.js": ["react.js", "reactjs", "react"],
        "scikit-learn": ["scikit-learn", "scikit learn"]
    }

    for skill in job_skills:

        skill_lower = skill.lower()

        possible_names = skill_aliases.get(
            skill_lower,
            [skill_lower]
        )

        if any(
            name in candidate_skills
            for name in possible_names
        ):
            matched_skills.append(skill)
        else:
            missing_skills.append(skill)

    return matched_skills, missing_skills


# --------------------------------------------------
# 20. Calculate job suitability score
# --------------------------------------------------

def calculate_job_score(job, candidate_skills):

    # Extract job skills
    job_skills = extract_job_matching_skills(job)

    # Compare candidate and job skills
    matched_skills, missing_skills = compare_job_skills(
        job_skills,
        candidate_skills
    )

    # A. Technical skills: 50%
    if job_skills:

        skill_score = (
            len(matched_skills) / len(job_skills)
        ) * 50

        technical_match_status = "Skills analysed"

    else:
        skill_score = 0

        technical_match_status = (
            "Insufficient job description information"
        )

    # B. Preferred career area: 20%
    preferred_positions = profile.get(
        "preferred_positions", []
    )

    matched_roles = job.get("matched_roles", [])

    if any(
        role in preferred_positions
        for role in matched_roles
    ):
        role_score = 20
    else:
        role_score = 0

    # C. Education: 10%
    job_text = (
        job.get("title", "")
        + " "
        + job.get("description", "")
    ).lower()

    education = profile.get("candidate", {}).get(
        "education", {}
    )

    degree = education.get("degree", "").lower()
    specialization = education.get(
        "specialization", ""
    ).lower()

    education_keywords = [
        "bachelor",
        "degree",
        "computer science",
        "related field",
        "information technology"
    ]

    education_required = any(
        keyword in job_text
        for keyword in education_keywords
    )

    if education_required:

        if (
            "computer science" in degree
            or "computer science" in specialization
            or "information technology" in degree
        ):
            education_score = 10
        else:
            education_score = 0

    else:
        # Education requirements not mentioned
        education_score = 5

    # D. Experience level: 10%
    experience = job.get(
        "experience_level", "Unspecified"
    )

    if experience == "Entry Level":
        experience_score = 10

    elif experience == "Unspecified":
        experience_score = 5

    else:
        experience_score = 0

    # E. Location: 5%
    location = job.get(
        "detected_location", "Unspecified"
    )

    if location in ["Klang Valley", "Singapore"]:
        location_score = 5

    elif location == "Unspecified":
        location_score = 2.5

    else:
        location_score = 0

    # F. Employment type: 5%
    employment = job.get(
        "detected_employment", "Unspecified"
    )

    if employment == "Full-Time":
        employment_score = 5

    elif employment == "Unspecified":
        employment_score = 2.5

    else:
        employment_score = 0

    # Calculate total score
    total_score = (
        skill_score
        + role_score
        + education_score
        + experience_score
        + location_score
        + employment_score
    )

    # Return detailed matching information
    result = job.copy()

    result["job_skills"] = job_skills
    result["matched_skills"] = matched_skills
    result["missing_skills"] = missing_skills
    result["technical_match_status"] = technical_match_status

    result["matching_score"] = round(total_score, 2)

    result["score_breakdown"] = {
        "Technical Skills": round(skill_score, 2),
        "Career Area": role_score,
        "Education": education_score,
        "Experience": experience_score,
        "Location": location_score,
        "Employment": employment_score
    }

    return result


# --------------------------------------------------
# 21. Rank all jobs by matching score
# --------------------------------------------------

def rank_jobs(jobs):

    candidate_skills = get_candidate_skills()

    ranked_jobs = []

    for job in jobs:

        result = calculate_job_score(
            job,
            candidate_skills
        )

        ranked_jobs.append(result)

    # Highest matching score first
    ranked_jobs.sort(
        key=lambda job: job["matching_score"],
        reverse=True
    )

    return ranked_jobs


# --------------------------------------------------
# 22. Generate application recommendation
# --------------------------------------------------

def generate_application_recommendation(score):

    if score >= 75:
        return "Strong Match - Recommended to Apply"

    elif score >= 50:
        return "Moderate Match - Consider Applying"

    else:
        return "Low Match - Review Skill Gaps"


# --------------------------------------------------
# 23. Display ranked job listings
# --------------------------------------------------

def display_ranked_jobs(jobs):

    print("\n========================================")
    print("             JOB RANKING")
    print("========================================")

    if not jobs:
        print("No jobs available for ranking.")
        return

    for index, job in enumerate(jobs, start=1):

        score = job["matching_score"]

        recommendation = generate_application_recommendation(
            score
        )

        print(f"\nRANK #{index}")
        print("=" * 60)

        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Source:", job["source"])
        print("Search Category:", job.get("search_category", "Not recorded"))
        print("Location:", job["location"])

        print(f"Matching Score: {score}%")
        print("Recommendation:", recommendation)

        print("Technical Match Status:", job["technical_match_status"])

        print("\nMatched Career Areas:")
        print(", ".join(job["matched_roles"]) or "None detected")

        print("\nJob Skills:")
        print(", ".join(job["job_skills"]) or "Not identified")

        print("\nMatching Skills:")
        print(", ".join(job["matched_skills"]) or "None identified")

        print("\nMissing Skills:")
        print(", ".join(job["missing_skills"]) or "None identified")

        print("\nScore Breakdown:")

        for category, points in job["score_breakdown"].items():
            print(f"- {category}: {points}")

        print("\nApplication Link:", job["link"])
        print("-" * 60)



def search_jobs_by_role(
    career_area,
    jooble_location="Kuala Lumpur",
    adzuna_location="Singapore",
    results_per_page=10
):
    """
    Search jobs for one specific career area.

    Supported career areas:
    - AI Engineer
    - Data Engineer
    - QA / Software Tester
    - Cybersecurity
    - AI-Assisted Full-Stack Developer
    """

    # Validate the requested career area.
    if not isinstance(career_area, str) or not career_area.strip():
        raise ValueError("Career area cannot be empty.")

    # Match the user's input without case sensitivity.
    selected_role = None

    for role in ROLE_SEARCH_QUERIES:
        if role.lower() == career_area.strip().lower():
            selected_role = role
            break

    if selected_role is None:
        return []

    keywords = ROLE_SEARCH_QUERIES[selected_role]

    print("\n========================================")
    print("       CAREER-SPECIFIC JOB SEARCH")
    print("========================================")
    print("Career Area:", selected_role)
    print("Search Keywords:", keywords)

    jobs = search_all_jobs(
        keywords=keywords,
        jooble_location=jooble_location,
        adzuna_location=adzuna_location,
        results_per_page=results_per_page
    )

    # Mark each listing with its requested career area.
    for job in jobs:
        job["search_category"] = selected_role

    # Remove duplicate listings from different sources.
    unique_jobs = remove_duplicate_jobs(jobs)

    print("\nCareer-specific search completed.")
    print("Unique jobs found:", len(unique_jobs))

    return unique_jobs

    
# --------------------------------------------------
# 24. Test multi-role job search, filtering and ranking
# --------------------------------------------------

if __name__ == "__main__":

    # STEP 1: Search all five career areas
    jobs = search_jobs_for_all_roles(
        jooble_location="Kuala Lumpur",
        adzuna_location="Singapore",
        results_per_page=10
    )

    # STEP 2: Define candidate preferences
    preferred_roles = [
        "AI Engineer",
        "Data Engineer",
        "QA / Software Tester",
        "Cybersecurity",
        "AI-Assisted Full-Stack Developer"
    ]

    preferred_locations = [
        "Klang Valley",
        "Singapore"
    ]

    preferred_work_modes = [
        "On-site",
        "Hybrid",
        "Remote"
    ]

    # STEP 3: Filter jobs
    filtered_jobs = filter_jobs(
        jobs,
        selected_roles=preferred_roles,
        selected_locations=preferred_locations,
        selected_work_modes=preferred_work_modes,
        entry_level_only=True,
        full_time_only=True
    )

    print("\n========================================")
    print("             FILTER SUMMARY")
    print("========================================")

    print("Original Listings:", len(jobs))
    print("Filtered Listings:", len(filtered_jobs))
    print("Removed Listings:", len(jobs) - len(filtered_jobs))

    ranked_jobs = rank_jobs(filtered_jobs)

    # Save ranked jobs into SQLite
    initialize_database()
    save_jobs(ranked_jobs)

    # Display ranked jobs
    display_ranked_jobs(ranked_jobs)
