
import json
import requests

from src.ollama_client import OLLAMA_URL, MODEL_NAME
from src.agent_tools import (
    search_jobs_tool,
    analyse_job_description_tool,
    match_resume_to_job_tool
)
from src.job_description_checker import assess_job_description
from src.job_description_retriever import retrieve_job_description
from src.job_suitability import calculate_job_suitability
from src.profile_loader import profile

import re

MAX_JOBS_TO_ANALYSE = 3


# --------------------------------------------------
# 1. CONNECT TO OLLAMA
# --------------------------------------------------

def chat_with_ollama(messages):

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result.get("message", {}).get("content")

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to Ollama.")
        return None

    except requests.exceptions.Timeout:
        print("Error: Ollama request timed out.")
        return None

    except requests.exceptions.RequestException as error:
        print("Ollama API error:", error)
        return None


# --------------------------------------------------
# 2. IDENTIFY CAREER AREA
# --------------------------------------------------


def detect_career_area(user_request):

    request = user_request.lower()

    career_keywords = {
        "AI-Assisted Full-Stack Developer": [
            "full-stack",
            "full stack",
            "fullstack"
        ],
        "QA / Software Tester": [
            "qa engineer",
            "software tester",
            "software testing",
            "quality assurance"
        ],
        "Cybersecurity": [
            "cybersecurity",
            "cyber security",
            "security analyst"
        ],
        "Data Engineer": [
            "data engineer",
            "data engineering"
        ],
        "AI Engineer": [
            "ai engineer",
            "artificial intelligence engineer",
            "machine learning engineer",
            "ml engineer",
            "llm engineer",
            "generative ai engineer",
            "deep learning engineer"
        ]
    }

    # Step 1: Check specific career areas first
    for career_area, keywords in career_keywords.items():

        for keyword in keywords:

            if keyword in request:
                return career_area

    # Step 2: Check general job-related questions
    general_keywords = [
        "which job",
        "which jobs",
        "most suitable",
        "best job",
        "best position",
        "suitable for me",
        "suitable for a fresh graduate",
        "fresh graduate",
        "my profile",
        "compare",
        "comparison",
        "overall suitability",
        "technical match",
        "missing skills",
        "highest-ranked",
        "highest ranked",
        "avoid applying",
        "all career areas",
        "all job positions"
    ]

    if any(keyword in request for keyword in general_keywords):
        return "All Career Areas"

    return None


# --------------------------------------------------
# 3. CHECK WHETHER A JOB TITLE IS RELEVANT
# --------------------------------------------------

def is_relevant_job_title(job_title, career_area):
    title = job_title.lower().strip()

    relevant_keywords = {
        "AI Engineer": [
            "ai engineer",
            "artificial intelligence engineer",
            "machine learning engineer",
            "ml engineer",
            "llm engineer",
            "generative ai engineer",
            "deep learning engineer",
            "nlp engineer",
            "computer vision engineer",
            "ai research engineer",
            "ai developer",
            "artificial intelligence developer",
            "machine learning developer",
            "ai automation developer",
            "algorithm engineer",
            "algorithm developer"
        ],

        "Data Engineer": [
            "data engineer",
            "data engineering",
            "etl engineer",
            "big data engineer"
        ],

        "QA / Software Tester": [
            "qa engineer",
            "quality assurance engineer",
            "software tester",
            "test engineer",
            "testing engineer"
        ],

        "Cybersecurity": [
            "cybersecurity analyst",
            "cyber security analyst",
            "security analyst",
            "security engineer",
            "soc analyst"
        ],

        "AI-Assisted Full-Stack Developer": [
            "full stack developer",
            "full-stack developer",
            "fullstack developer",
            "full stack engineer",
            "full-stack engineer"
        ]
    }

    # Exclude positions above the entry-level target
    senior_keywords = [
        "senior",
        "lead",
        "principal",
        "staff",
        "director",
        "head of"
    ]

    if any(keyword in title for keyword in senior_keywords):
        return False

    keywords = relevant_keywords.get(career_area, [])

    return any(keyword in title for keyword in keywords)
    

# --------------------------------------------------
# 4. EXTRACT JOB DESCRIPTION
# --------------------------------------------------

def get_job_description(job):
    print("\n--- RAW JOB DATA DEBUG ---")
    print("Available fields:", list(job.keys()))

    description = (
        job.get("description")
        or job.get("job_description")
        or job.get("snippet")
        or ""
    )

    print("Job title:", job.get("title"))
    print("Description length:", len(description))
    print("Description content:")
    print(description)

    print("Job URL:", job.get("link") or job.get("url"))

    return description




def get_best_job_description(job):
    original_description = (
        job.get("description")
        or job.get("job_description")
        or job.get("snippet")
        or ""
    )

    job_url = job.get("link") or job.get("url")
    alternative_urls = job.get("alternative_urls", [])

    # Build a list of URLs to try
    candidate_urls = []

    if job_url:
        candidate_urls.append(job_url)

    candidate_urls.extend(alternative_urls)

    print("\n--- JOB DESCRIPTION RETRIEVAL ---")
    print("Original API description length:", len(original_description))

    for url in candidate_urls:

        print("\nTrying source:", url)

        retrieval_result = retrieve_job_description(url)

        if retrieval_result["success"]:

            retrieved_description = retrieval_result["description"]

            print("Retrieved description length:", len(retrieved_description))

            if len(retrieved_description) > len(original_description):

                print("Description retrieved successfully.")
                print("Using retrieved webpage content.")

                return {
                    "description": retrieved_description,
                    "source": "Alternative webpage",
                    "source_url": url,
                    "retrieval_status": "success"
                }

            else:
                print("Retrieved content is not longer than the API description.")

        else:
            print("Retrieval failed:", retrieval_result["message"])

    # Fallback to original API description
    print("\nAll retrieval attempts unsuccessful.")
    print("Using original API description.")

    return {
        "description": original_description,
        "source": "Original API",
        "source_url": job_url,
        "retrieval_status": "fallback"
    }


# --------------------------------------------------
# 5. SEARCH, ANALYSE AND MATCH JOBS
# --------------------------------------------------

def run_job_search_workflow(
    career_area,
    jooble_location="Malaysia",
    adzuna_location="Singapore"
):

    print("\n========================================")
    print("       AI JOB SEARCH WORKFLOW")
    print("========================================")

    # STEP 1: Search jobs

    print("\n[STEP 1] Searching for jobs...")

    search_result = search_jobs_tool(
        career_area=career_area,
        jooble_location=jooble_location,
        adzuna_location=adzuna_location,
        results_per_page=5
    )

    if not search_result.get("success"):

        print("Job search failed:")
        print(search_result.get("message"))

        return []

    jobs = search_result.get("jobs", [])

    print("\n--- TITLE FILTER DEBUG ---")

    for job in jobs:
        print(
            "Title filter:",
            job.get("title"),
            "->",
            is_relevant_job_title(job.get("title", ""), career_area)
        )

    relevant_jobs = [
        job for job in jobs
        if is_relevant_job_title(job.get("title", ""), career_area)
    ]

    print("Relevant job titles:", len(relevant_jobs))

    if not relevant_jobs:

        print("No relevant job titles were found.")
        return []

    # Select no more than three jobs.

    selected_jobs = relevant_jobs[:MAX_JOBS_TO_ANALYSE]

    print(
        "Jobs selected for analysis:",
        len(selected_jobs)
    )

    results = []

    # STEP 2 and STEP 3: Analyse and match each job.

    for index, job in enumerate(selected_jobs, start=1):

        print(f"\nJOB {index}: {job.get('title')}")

        if job.get("title") == "AI Engineer":
            job["alternative_urls"] = [
                "https://my.trabajo.org/job-2267-ed4fe27ad2a11f9bf8d3d63adcfb30f5"
            ]

        description_result = get_best_job_description(job)

        description = description_result["description"]

        print("\n--- DESCRIPTION STRUCTURE DEBUG ---")

        for line_index, line in enumerate(
            description.splitlines()[:100],
            start=1
        ):
            print(f"{line_index}: {repr(line)}")

        print("\n--- CHECKING IMPORTANT HEADINGS ---")

        for keyword in [
            "requirements",
            "qualification",
            "preferred",
            "responsibilities",
            "what you'll do",
            "what we're looking for"
        ]:
            print(
                f"{keyword}:",
                keyword.lower() in description.lower()
            )

        print("Description source:", description_result["source"])
        print("Final description length:", len(description))

        # Check whether a description is available.

        if not description.strip():

            print("\n[SKIPPED] No job description available.")
            print("Match percentage: N/A")
            continue

        # Assess description quality.

        quality_result = assess_job_description(description)

        print("\n--- DESCRIPTION QUALITY CHECK ---")
        print("Quality:", quality_result["quality"])
        print("Can Analyse:", quality_result["can_analyse"])
        print("Characters:", quality_result["character_count"])
        print("Words:", quality_result["word_count"])

        for reason in quality_result["reasons"]:
            print("-", reason)

        # Stop if the description is insufficient.

        if not quality_result["can_analyse"]:

            print("\n[SKIPPED] Job description is insufficient.")
            print("Resume matching will not be performed.")
            print("Match percentage: N/A")

            results.append({
                "job_listing": job,
                "job_analysis": None,
                "resume_match": None,
                "description_available": True,
                "description_quality": quality_result["quality"],
                "description_reasons": quality_result["reasons"]
            })

            continue

        # Build a job description using actual listing data.

        job_description = f"""
Job Title: {job.get('title', 'Not provided')}
Company: {job.get('company', 'Not provided')}
Location: {job.get('location', 'Not provided')}

Job Description:
{description}
"""

        # STEP 2: Analyse job description.

        print("\n[STEP 2] Analysing job description...")

        job_analysis = analyse_job_description_tool(
            job_description
        )

        if not isinstance(job_analysis, dict):

            print("Job analysis failed.")
            continue

        if job_analysis.get("error"):

            print("Job analysis error:", job_analysis["error"])
            continue

        print(
            "Analysis completed:",
            job_analysis.get("job_title", "Unknown")
        )

        print("\n--- JOB ANALYSIS DEBUG ---")

        print(
            "Required skills:",
            job_analysis.get("required_skills")
        )

        print(
            "Preferred skills:",
            job_analysis.get("preferred_skills")
        )

        print(
            "Description length:",
            len(description)
        )

        print("Experience level:", job_analysis.get("experience_level"))

        # STEP 3: Match resume against job requirements.

        print("\n[STEP 3] Matching resume...")

        print("\n--- FULL AGENT MATCHING INPUT DEBUG ---")

        print("Job analysis type:", type(job_analysis))
        print("Job analysis keys:", job_analysis.keys())
        print("Required skills:", job_analysis.get("required_skills"))
        print("Preferred skills:", job_analysis.get("preferred_skills"))
        print("Job analysis error:", job_analysis.get("error"))

        match_result = match_resume_to_job_tool(
            job_analysis,
            job_description=description
        )

        if not isinstance(match_result, dict):

            print("Resume matching failed.")
            continue

        if match_result.get("error"):

            print("Matching error:", match_result["error"])
            continue

        if (
            not job_analysis.get("required_skills")
            and not job_analysis.get("preferred_skills")
        ):

            print("\n[WARNING] No job skills were extracted.")
            print("Resume matching is not reliable.")

            match_result["match_percentage"] = None
            match_result["fit_level"] = "Not Evaluated"

        print("\n--- RESUME MATCH DEBUG ---")

        print(
            "Required matches:",
            match_result.get("required")
        )

        print(
            "Preferred matches:",
            match_result.get("preferred")
        )

        print("\n--- EXPERIENCE SUITABILITY ---")

        experience_result = match_result.get(
            "experience_suitability",
            {}
        )

        print(
            "Candidate experience:",
            experience_result.get("candidate_experience")
        )

        print(
            "Required experience:",
            experience_result.get("required_experience")
        )

        print(
            "Suitability:",
            experience_result.get("suitability")
        )

        print(
            "Reason:",
            experience_result.get("reason")
        )

        # Store the complete result.

        results.append({
            "job_listing": job,
            "job_analysis": job_analysis,
            "resume_match": match_result,
            "description_available": True,
            "description_quality": quality_result["quality"],
            "description_reasons": quality_result["reasons"]
        })

    
    # STEP 4: Calculate overall suitability and rank job results.
    # This section must be outside the for loop.

    print("\n[STEP 4] Calculating job suitability and ranking...")

    # Jobs with valid numeric technical matching scores.

    evaluated_results = [
        result for result in results
        if (
            result["resume_match"] is not None
            and isinstance(
                result["resume_match"].get("match_percentage"),
                (int, float)
            )
        )
    ]

    # Jobs without reliable matching scores.

    unevaluated_results = [
        result for result in results
        if result not in evaluated_results
    ]

    # Calculate overall suitability for each evaluated job.

    for result in evaluated_results:

        suitability = calculate_job_suitability(
            job_listing=result["job_listing"],
            job_analysis=result["job_analysis"],
            resume_match=result["resume_match"],
            candidate_profile=profile
        )

        result["job_suitability"] = suitability

        print("\nJob:", result["job_listing"].get("title"))

        print(
            "Technical Match:",
            result["resume_match"].get("match_percentage"), "%"
        )

        print(
            "Overall Suitability:",
            suitability["overall_suitability_score"], "%"
        )

        print(
            "Recommendation:",
            suitability["recommendation"]
        )

        print(
            "Evaluation Coverage:",
            suitability["evaluation_coverage"], "%"
        )

    # Sort by overall suitability score, highest first.

    evaluated_results.sort(
        key=lambda result: (
            result["job_suitability"]["overall_suitability_score"]
            is not None,
            result["job_suitability"]["overall_suitability_score"] or 0
        ),
        reverse=True
    )

    # Assign ranking only to evaluated jobs.

    for rank, result in enumerate(evaluated_results, start=1):
        result["rank"] = rank

    # Unevaluated jobs do not receive a ranking.

    for result in unevaluated_results:
        result["rank"] = None

    # Keep evaluated jobs before unevaluated jobs.

    results = evaluated_results + unevaluated_results

    print("\n--- FINAL JOB RANKING ---")

    for result in results:

        job = result["job_listing"]

        print("\nRank:", result["rank"])
        print("Job:", job.get("title"))
        print("Company:", job.get("company"))

        if result["resume_match"] is not None:

            print(
                "Technical Match:",
                result["resume_match"].get("match_percentage"), "%"
            )

            suitability = result.get("job_suitability", {})

            print(
                "Overall Suitability:",
                suitability.get("overall_suitability_score"), "%"
            )

            print(
                "Recommendation:",
                suitability.get("recommendation")
            )

        else:
            print("Status: Not Evaluated")

    print("\nJob analysis completed.")
    print(f"Successfully evaluated: {len(evaluated_results)}")
    print(f"Not evaluated: {len(unevaluated_results)}")
    print(f"Total processed: {len(results)}")

    return results

# --------------------------------------------------
# 6. GENERATE AI RECOMMENDATIONS
# --------------------------------------------------


def generate_job_recommendations(career_area, results):

    if not results:
        print("\nNo job listings are available.")
        return

    print("\n[STEP 5] Generating AI recommendations...")

    summary = []

    for item in results:

        job = item["job_listing"]
        analysis = item["job_analysis"]
        match = item["resume_match"]

        # Handle jobs that could not be analysed
        if analysis is None or match is None:

            summary.append({
                "rank": "N/A",
                "career_area": item.get("career_area", career_area),
                "job_title": job.get("title"),
                "company": job.get("company"),
                "location": job.get("location"),
                "source": job.get("source"),
                "match_percentage": "N/A",
                "fit_level": "Not evaluated",
                "description_quality": item.get("description_quality"),
                "reason": item.get("description_reasons")
            })

            continue

        # Handle successfully analysed jobs
        
        suitability = item.get("job_suitability", {})

        summary.append({
            "rank": item["rank"],
            "career_area": item.get("career_area", career_area),
            "job_title": analysis.get("job_title"),
            "company": analysis.get("company"),
            "location": job.get("location"),
            "source": job.get("source"),

            # Technical matching
            "match_percentage": match.get("match_percentage"),
            "fit_level": match.get("fit_level"),

            # Overall job suitability
            "overall_suitability_score": suitability.get(
                "overall_suitability_score"
            ),
            "recommendation": suitability.get("recommendation"),
            "evaluation_coverage": suitability.get("evaluation_coverage"),
            "suitability_components": suitability.get("components"),

            # Skill and experience evidence
            "required_skills": match.get("required"),
            "preferred_skills": match.get("preferred"),
            "experience_suitability": match.get(
                "experience_suitability"
            )
        })

    # If every listing was skipped, do not ask Ollama
    # to generate recommendations without matching data.
    analysable_count = sum(
        1 for item in results
        if (
            item["job_analysis"] is not None
            and item["resume_match"] is not None
            and (
                item["job_analysis"].get("required_skills")
                or item["job_analysis"].get("preferred_skills")
            )
            and item["resume_match"].get("match_percentage") is not None
        )
    )

    if analysable_count == 0:

        print("\n========================================")
        print("       JOB SEARCH RESULTS")
        print("========================================")

        print("No reliable resume matching could be completed.")

        for item in summary:
            print("\nJob:", item["job_title"])
            print("Company:", item["company"])
            print("Location:", item["location"])
            print("Match percentage: N/A")
            print("Status: Description insufficient")

            for reason in item.get("reason", []):
                print("-", reason)

        print("\nPlease obtain the full job descriptions before comparing requirements.")
        return

    # Prepare verified results for Ollama
    prompt = f"""
You are an AI Job Hunting Assistant.

The candidate is a fresh graduate applying for:
{career_area}

Below are job analysis and resume matching results
calculated by Python.

JOB RESULTS:
{json.dumps(summary, indent=2, ensure_ascii=False, default=str)}

Your tasks:

1. Explain the ranking of successfully analysed jobs using the overall suitability score.
2. Explain the difference between technical match and overall suitability.
3. Highlight relevant candidate strengths.
4. Identify important missing skills using Python results.
5. Explain which jobs are worth considering based on their recommendation levels.
6. Explain experience, education, location and employment compatibility where available.
7. Mention limitations when descriptions are incomplete.

IMPORTANT RULES:

- Python calculated all matching percentages.
- Do not change or invent matching scores.
- Do not invent job requirements or candidate skills.
- Never assume the candidate lacks a skill.
- Only describe a skill as missing if Python explicitly lists it as missing.
- Use the wording "No evidence found in the provided profile" when describing missing skills.

SKILL EVIDENCE RULES:

- Distinguish skills listed under technical skills from skills demonstrated through projects.
- Distinguish direct matches from transferable skills.
- Do not claim professional proficiency based only on project evidence.
- Do not describe basic project exposure as advanced expertise.
- Do not exaggerate the candidate's technical capabilities.
- Do not recommend learning skills that are already matched.

EXPERIENCE SUITABILITY RULES:

- Always evaluate experience suitability separately from technical matching.
- Clearly explain the experience gap when suitability is "Experience Gap".
- Distinguish "Not Suitable", "Experience Gap", "Potentially Suitable", and "Suitable".
- Do not recommend a job as a strong opportunity if it has a significant mandatory experience gap.
- Do not automatically reject a job with an experience gap; mention that the candidate may clarify whether the employer accepts fresh graduates.

OVERALL JOB SUITABILITY RULES:

- Python calculates the overall suitability score using weighted criteria.
- Do not change, recalculate or invent the overall suitability score.
- Explain the recommendation using the supplied Python results.
- Distinguish technical match percentage from overall suitability percentage.
- Consider evaluation coverage when explaining the reliability of a score.
- A high technical match does not automatically mean a job is suitable.
- An Experience Gap should be treated as a lower-priority opportunity.
- A Not Suitable experience result should not be recommended.
- Explain unknown or unevaluated criteria without assuming they are compatible.

JOB RECOMMENDATION RULES:

- Prioritize full-time fresh graduate and entry-level opportunities.
- Do not automatically recommend internships, part-time jobs, or freelance work.
- Consider both technical matching and experience suitability.
- Explain which requirements the candidate already meets and which need improvement.
- Give realistic recommendations based on the candidate's actual profile.

GENERAL RULES:

- Jobs with N/A scores must not be ranked or compared by matching percentage.
- Explain that insufficient descriptions require further information.
- Present successfully analysed jobs in ranked order.

Present successfully analysed jobs in ranked order.
"""

    messages = [
        {
            "role": "system",
            "content": (
                "You are a careful career advisor. "
                "Use only the supplied job analysis results."
            )
        },
        {
            "role": "user",
            "content": prompt
        }
    ]

    response = chat_with_ollama(messages)

    if response:

        print("\n========================================")
        print("       AI JOB RECOMMENDATIONS")
        print("========================================")

        print(response)

        print("\n========================================")

    else:
        print("Unable to generate AI recommendations.")


# --------------------------------------------------
# 7. MAIN AGENT
# --------------------------------------------------

def run_agent(user_request):

    career_area = detect_career_area(user_request)

    # General search across all career areas
    if career_area == "All Career Areas":

        career_areas = [
            "AI Engineer",
            "Data Engineer",
            "QA / Software Tester",
            "Cybersecurity",
            "AI-Assisted Full-Stack Developer"
        ]

        print("\nSelected mode: General Job Suitability Analysis")
        print("Searching across all career areas...")

        all_results = []

        for area in career_areas:

            print("\n" + "=" * 50)
            print("CAREER AREA:", area)
            print("=" * 50)

            area_results = run_job_search_workflow(
                career_area=area
            )

            # Keep track of the career area for each job
            for result in area_results:
                result["career_area"] = area

            all_results.extend(area_results)

        # Separate evaluated and unevaluated jobs
        evaluated_results = [
            result for result in all_results
            if isinstance(
                result.get("job_suitability", {}).get(
                    "overall_suitability_score"
                ),
                (int, float)
            )
        ]

        unevaluated_results = [
            result for result in all_results
            if result not in evaluated_results
        ]

        # Sort all evaluated jobs globally
        evaluated_results.sort(
            key=lambda result: result["job_suitability"][
                "overall_suitability_score"
            ],
            reverse=True
        )

        # Assign global rankings
        for rank, result in enumerate(evaluated_results, start=1):
            result["rank"] = rank

        for result in unevaluated_results:
            result["rank"] = None

        all_results = evaluated_results + unevaluated_results

        print("\n========================================")
        print("       GLOBAL JOB RANKING")
        print("========================================")

        for result in all_results:

            job = result["job_listing"]
            suitability = result.get("job_suitability", {})

            print("\nRank:", result["rank"])
            print("Career Area:", result.get("career_area"))
            print("Job:", job.get("title"))
            print("Company:", job.get("company"))

            if suitability.get("overall_suitability_score") is not None:
                print(
                    "Overall Suitability:",
                    suitability["overall_suitability_score"],
                    "%"
                )
                print("Recommendation:", suitability.get("recommendation"))
            else:
                print("Status: Not Evaluated")

        print("\nTotal jobs processed:", len(all_results))
        print("Successfully evaluated:", len(evaluated_results))
        print("Not evaluated:", len(unevaluated_results))

        # Generate recommendations using all career areas
        generate_job_recommendations(
            career_area="All Career Areas",
            results=all_results
        )

        return

    # Specific career area search
    if not career_area:

        print("\nUnable to identify the requested career area.")

        print("\nAvailable career areas:")

        for role in [
            "AI Engineer",
            "Data Engineer",
            "QA / Software Tester",
            "Cybersecurity",
            "AI-Assisted Full-Stack Developer"
        ]:
            print("-", role)

        return

    print("\nSelected career area:", career_area)

    results = run_job_search_workflow(
        career_area=career_area
    )

    generate_job_recommendations(
        career_area=career_area,
        results=results
    )


# --------------------------------------------------
# 8. PROGRAM ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    print("========================================")
    print("          AI JOB HUNTING AGENT")
    print("========================================")

    user_request = input(
        "\nWhat would you like to ask the agent? "
    ).strip()

    if user_request:

        run_agent(user_request)

    else:

        print("Please enter a question.")
