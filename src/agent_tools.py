
import json

from src.profile_loader import profile
from src.ai_job_analyzer import analyse_job_description as analyse_jd
from src.resume_matcher import analyse_resume_match
from src.job_search import (
    search_jobs_for_all_roles,
    search_jobs_by_role
)
from src.job_tracker import initialize_database, save_jobs


# --------------------------------------------------
# 1. DEFINE AVAILABLE AI AGENT TOOLS
# --------------------------------------------------

AGENT_TOOLS = [

    # Tool 1: Candidate Profile
    {
        "type": "function",
        "function": {
            "name": "get_candidate_profile",
            "description": (
                "Retrieve the candidate's education, location, "
                "experience level, preferred job positions, "
                "technical skills, and project experience."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },

    # Tool 2: Job Description Analysis
    {
        "type": "function",
        "function": {
            "name": "analyse_job_description",
            "description": (
                "Analyse a supplied job description and extract "
                "job title, company, location, responsibilities, "
                "required skills, preferred skills, education "
                "requirements, and employment type."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "job_description": {
                        "type": "string",
                        "description": "The complete job description."
                    }
                },
                "required": ["job_description"]
            }
        }
    },

    # Tool 3: Resume Matching
    {
        "type": "function",
        "function": {
            "name": "match_resume_to_job",
            "description": (
                "Compare the candidate's profile against a job "
                "analysis. Identify direct matches, transferable "
                "skills, missing skills, and calculate the "
                "required skill matching percentage."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "job_analysis": {
                        "type": "object",
                        "description": (
                            "The structured result returned by "
                            "analyse_job_description."
                        )
                    }
                },
                "required": ["job_analysis"]
            }
        }
    },

    # Tool 4: Job Search
    {
        "type": "function",
        "function": {
            "name": "search_jobs",
            "description": (
                "Search job listings for one specific career area. "
                "Use the career_area provided by the user. "
                "Do not search all career areas unless requested."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "career_area": {
                        "type": "string",
                        "description": (
                            "Career area to search: AI Engineer, Data Engineer, "
                            "QA / Software Tester, Cybersecurity, or "
                            "AI-Assisted Full-Stack Developer."
                        )
                    },
                    "jooble_location": {
                        "type": "string",
                        "description": "Job search location for Jooble Malaysia."
                    },
                    "adzuna_location": {
                        "type": "string",
                        "description": "Job search location for Adzuna Singapore."
                    },
                    "results_per_page": {
                        "type": "integer",
                        "description": "Number of results to retrieve from each source."
                    }
                },
                "required": ["career_area"]
            }
        }
    },

    # Tool 5: Save Job to Tracker
    {
        "type": "function",
        "function": {
            "name": "save_job_to_tracker",
            "description": (
                "Save a selected job to the tracking database. "
                "Only call this when the user explicitly requests saving a job."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "job": {
                        "type": "object",
                        "description": "The selected job listing."
                    }
                },
                "required": ["job"]
            }
        }
    }
]


# --------------------------------------------------
# 2. CANDIDATE PROFILE TOOL
# --------------------------------------------------

def get_candidate_profile():

    return profile


# --------------------------------------------------
# 3. JOB DESCRIPTION ANALYSIS TOOL
# --------------------------------------------------

def analyse_job_description_tool(job_description):

    if not isinstance(job_description, str) or not job_description.strip():

        return {
            "error": "Job description cannot be empty."
        }

    result = analyse_jd(job_description)

    if not result:

        return {
            "error": "Unable to analyse the job description."
        }

    return result


# --------------------------------------------------
# 4. RESUME MATCHING TOOL
# --------------------------------------------------

def match_resume_to_job_tool(job_analysis, job_description=None):

    if not isinstance(job_analysis, dict):

        return {
            "error": "Invalid job analysis. Expected a JSON object."
        }

    if "required_skills" not in job_analysis:

        return {
            "error": "Job analysis is missing required_skills."
        }

    if "preferred_skills" not in job_analysis:

        return {
            "error": "Job analysis is missing preferred_skills."
        }

    print("\n--- MATCHING TOOL DEBUG ---")

    print("Profile type:", type(profile))
    print("Profile keys:", profile.keys() if isinstance(profile, dict) else "Invalid profile")

    print("Required skills:", job_analysis.get("required_skills"))
    print("Preferred skills:", job_analysis.get("preferred_skills"))

    try:

        result = analyse_resume_match(
            job_analysis,
            profile,
            job_description=job_description
        )

        print("Matching result type:", type(result))
        print("Matching result:", result)

        if result is None:

            return {
                "error": "Matching function returned None."
            }

        if not isinstance(result, dict):

            return {
                "error": f"Unexpected matching result type: {type(result)}"
            }

        if not result:

            return {
                "error": "Matching function returned an empty dictionary."
            }

        return result

    except Exception as error:

        import traceback

        print("\n--- RESUME MATCHING EXCEPTION ---")
        traceback.print_exc()

        return {
            "error": f"Resume matching failed: {str(error)}"
        }


# --------------------------------------------------
# 5. JOB SEARCH TOOL
# --------------------------------------------------

def search_jobs_tool(
    career_area="AI Engineer",
    jooble_location="Kuala Lumpur",
    adzuna_location="Singapore",
    results_per_page=10
):
    if not isinstance(career_area, str) or not career_area.strip():
        return {
            "success": False,
            "message": "Career area cannot be empty."
        }

    if not isinstance(results_per_page, int) or isinstance(results_per_page, bool):
        return {
            "success": False,
            "message": "Results per page must be an integer."
        }

    if results_per_page < 1 or results_per_page > 20:
        return {
            "success": False,
            "message": "Results per page must be between 1 and 20."
        }

    try:
        jobs = search_jobs_by_role(
            career_area=career_area,
            jooble_location=jooble_location,
            adzuna_location=adzuna_location,
            results_per_page=results_per_page
        )

        return {
            "success": True,
            "career_area": career_area,
            "total_found": len(jobs),
            "returned": min(len(jobs), 10),
            "jobs": jobs[:10]
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error),
            "jobs": []
        }


# --------------------------------------------------
# 6. SAVE JOB TO TRACKER TOOL
# --------------------------------------------------

def save_job_to_tracker_tool(job):
    if not isinstance(job, dict) or not job:
        return {
            "success": False,
            "message": "Invalid job information."
        }

    print("\n========== SAVE JOB CONFIRMATION ==========")
    print("Selected job:", job.get("title", "Unknown title"))
    print("Company:", job.get("company", "Unknown company"))

    confirmation = input(
        "\nDo you want to save this job? (yes/no): "
    ).strip().lower()

    if confirmation not in ["yes", "y"]:
        return {
            "success": False,
            "message": "User declined. Job was not saved."
        }

    try:
        initialize_database()
        save_jobs([job])

        return {
            "success": True,
            "message": "Job successfully saved to the tracker."
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Failed to save job: {error}"
        }


# --------------------------------------------------
# 7. TOOL EXECUTION CONTROLLER
# --------------------------------------------------

def execute_tool(tool_name, arguments=None):

    if arguments is None:
        arguments = {}

    if not isinstance(arguments, dict):

        return {
            "error": "Tool arguments must be a dictionary."
        }

    try:

        if tool_name == "get_candidate_profile":

            return get_candidate_profile()

        elif tool_name == "analyse_job_description":

            return analyse_job_description_tool(
                arguments.get("job_description")
            )

        elif tool_name == "match_resume_to_job":

            return match_resume_to_job_tool(
                arguments.get("job_analysis")
            )

        elif tool_name == "search_jobs":

            return search_jobs_tool(
                career_area=arguments.get(
                    "career_area", "AI Engineer"
                ),
                jooble_location=arguments.get(
                    "jooble_location", "Kuala Lumpur"
                ),
                adzuna_location=arguments.get(
                    "adzuna_location", "Singapore"
                ),
                results_per_page=arguments.get(
                    "results_per_page", 10
                )
            )

        elif tool_name == "save_job_to_tracker":

            return save_job_to_tracker_tool(
                arguments.get("job", {})
            )

        else:

            return {
                "error": f"Unknown tool: {tool_name}"
            }

    except Exception as error:

        return {
            "error": f"Tool execution failed: {str(error)}"
        }


# --------------------------------------------------
# 8. TEST TOOLS DIRECTLY
# --------------------------------------------------

if __name__ == "__main__":

    print("========================================")
    print("          AGENT TOOL TEST")
    print("========================================")

    print("\nAvailable tools:")

    for tool in AGENT_TOOLS:

        print("-", tool["function"]["name"])

    # Test 1: Candidate profile
    print("\nTesting candidate profile tool...")

    profile_result = execute_tool(
        "get_candidate_profile"
    )

    print(
        "Candidate profile retrieved:",
        "candidate" in profile_result
    )

    # Test 2: Job description analysis
    print("\nTesting job description analysis tool...")

    from pathlib import Path

    BASE_DIR = Path(__file__).resolve().parent.parent

    JOB_DESCRIPTION_PATH = (
        BASE_DIR / "data" / "sample_job_description.txt"
    )

    with open(
        JOB_DESCRIPTION_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        job_description = file.read()

    job_result = execute_tool(
        "analyse_job_description",
        {
            "job_description": job_description
        }
    )

    if "error" not in job_result:

        print("Job analysis successful!")
        print("Job title:", job_result.get("job_title"))

        # Test 3: Resume matching
        print("\nTesting resume matching tool...")

        match_result = execute_tool(
            "match_resume_to_job",
            {
                "job_analysis": job_result
            }
        )

        if "error" not in match_result:

            print("Resume matching successful!")
            print(
                "Matching percentage:",
                match_result.get("match_percentage"),
                "%"
            )

    else:

        print("Job analysis failed:", job_result["error"])

    # Test 4: Save confirmation protection
    print("\nTesting save confirmation protection...")

    save_result = execute_tool(
        "save_job_to_tracker",
        {
            "job": {
                "title": "Sample Junior AI Engineer",
                "company": "Example Company",
                "location": "Kuala Lumpur"
            },
            "user_confirmed": False
        }
    )

    print("Save result:", save_result)

    print("\n========================================")
    print("             TEST COMPLETED")
    print("========================================")
