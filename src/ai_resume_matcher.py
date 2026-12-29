
import json
from pathlib import Path

from src.profile_loader import profile
from src.ollama_client import ask_ollama
from src.ai_job_analyzer import analyse_job_description
from src.resume_matcher import analyse_resume_match


# --------------------------------------------------
# 1. GENERATE AI EXPLANATION
# --------------------------------------------------


def generate_ai_explanation(python_match_result, job_analysis):

    system_prompt = """
You are an AI career advisor.

Python has already completed the resume matching.
Your task is ONLY to explain the verified results.

STRICT RULES:

1. A skill under required.matched is a matched skill.
2. A skill under preferred.matched is also a matched skill.
3. A skill under transferable is transferable, not missing.
4. Only skills under required.missing or preferred.missing
   should be described as missing.
5. NEVER describe a matched skill as a skill the candidate lacks.
6. Do not invent candidate experience or proficiency levels.
7. Technical skills listed in the profile are evidence of
   listed knowledge, not necessarily professional expertise.
8. Suggest practical improvements without claiming that
   existing matched skills are missing.

Return valid JSON only:

{
    "candidate_strengths": [
        "Plain text explanation"
    ],
    "areas_to_improve": [
        "Plain text explanation"
    ],
    "overall_assessment": "Plain text explanation"
}

All list items must be strings, not dictionaries or objects.
Do not calculate or change any matching score.
"""

    prompt = f"""
Explain these verified results.

JOB INFORMATION:
{json.dumps(job_analysis, indent=2)}

VERIFIED PYTHON MATCHING REPORT:
{json.dumps(python_match_result, indent=2)}

Please follow these instructions:

Candidate strengths:
- Highlight direct required skill matches.
- Highlight relevant project evidence.
- Mention transferable skills separately.

Areas to improve:
- Identify actual missing required or preferred skills.
- If no skills are missing, suggest practical ways to
  strengthen existing skills through projects or experience.
- Do not describe matched skills as missing.

Overall assessment:
- Explain the candidate's suitability for this job.
- Consider the candidate's fresh graduate status.
- Be realistic and do not exaggerate expertise.

Return JSON only.
"""

    response = ask_ollama(
        prompt=prompt,
        system_prompt=system_prompt
    )

    if not response:
        return None

    try:
        start = response.find("{")
        end = response.rfind("}") + 1

        if start == -1 or end == 0:
            print("Error: AI did not return valid JSON.")
            return None

        result = json.loads(response[start:end])

        expected_fields = [
            "candidate_strengths",
            "areas_to_improve",
            "overall_assessment"
        ]

        for field in expected_fields:
            if field not in result:
                print(f"Error: Missing AI response field: {field}")
                return None

        return result

    except json.JSONDecodeError:
        print("Error: Unable to decode AI explanation.")
        print(response)
        return None



def format_ai_items(items):

    if not isinstance(items, list):
        return []

    formatted_items = []

    for item in items:

        if isinstance(item, dict):
            skill = item.get("skill", "Unknown skill")
            evidence = item.get("evidence", [])

            if isinstance(evidence, list):
                evidence_text = ", ".join(str(x) for x in evidence)
            else:
                evidence_text = str(evidence)

            if evidence_text:
                formatted_items.append(
                    f"{skill} - Evidence: {evidence_text}"
                )
            else:
                formatted_items.append(str(skill))

        else:
            formatted_items.append(str(item))

    return formatted_items


# --------------------------------------------------
# 2. DISPLAY FINAL MATCHING REPORT
# --------------------------------------------------

def display_resume_match(python_result, ai_result):

    if not python_result:
        print("No Python matching result available.")
        return

    print("\n========================================")
    print("          AI RESUME MATCHING")
    print("========================================")

    print("Job:", python_result["job_title"])
    print("Company:", python_result["company"])
    print("Overall Fit:", python_result["fit_level"])

    print(
        "Required Skill Match:",
        python_result["match_percentage"],
        "%"
    )

    # Required skills
    print("\n========== REQUIRED SKILLS ==========")

    print("\nDirect Matches:")

    for item in python_result["required"]["matched"]:
        print("-", item["skill"])
        print("  Evidence:", item["evidence"])

    print("\nTransferable Matches:")

    for item in python_result["required"]["transferable"]:
        print("-", item["skill"])
        print("  Evidence:", item["evidence"])

    print("\nMissing Required Skills:")

    for item in python_result["required"]["missing"]:
        print("-", item["skill"])
        print("  Reason:", item["reason"])

    # Preferred skills
    print("\n========== PREFERRED SKILLS ==========")

    print("\nDirect Matches:")

    for item in python_result["preferred"]["matched"]:
        print("-", item["skill"])
        print("  Evidence:", item["evidence"])

    print("\nTransferable Matches:")

    for item in python_result["preferred"]["transferable"]:
        print("-", item["skill"])
        print("  Evidence:", item["evidence"])

    print("\nMissing Preferred Skills:")

    for item in python_result["preferred"]["missing"]:
        print("-", item["skill"])
        print("  Reason:", item["reason"])

    
    # Ollama explanation
    print("\n========== AI CAREER ANALYSIS ==========")

    if not ai_result:
        print("AI explanation unavailable.")
        print("Python matching results are still available.")
        print("\n========================================")
        return

    print("\nCandidate Strengths:")

    for item in format_ai_items(
        ai_result.get("candidate_strengths", [])
    ):
        print("-", item)

    print("\nAreas to Improve:")

    for item in format_ai_items(
        ai_result.get("areas_to_improve", [])
    ):
        print("-", item)

    # Python determines the recommendation from verified results.
    missing_required = python_result["required"]["missing"]
    match_percentage = python_result["match_percentage"]

    if match_percentage >= 75 and not missing_required:
        recommendation = "Recommended to Apply"

    elif match_percentage >= 50:
        recommendation = "Consider Applying"

    else:
        recommendation = "Improve Skills Before Applying"

    print("\nRecommendation:")
    print(recommendation)

    print("\nOverall Assessment:")
    print(ai_result.get("overall_assessment", ""))

    print("\n========================================")


# --------------------------------------------------
# 3. MAIN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":

    BASE_DIR = Path(__file__).resolve().parent.parent

    JOB_DESCRIPTION_PATH = (
        BASE_DIR / "data" / "sample_job_description.txt"
    )

    # Read job description
    with open(
        JOB_DESCRIPTION_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        job_description = file.read()

    # Step 1: Analyse job description
    print("Analysing job description...")

    job_analysis = analyse_job_description(
        job_description
    )

    if not job_analysis:
        print("Job description analysis failed.")
        raise SystemExit(1)

    # Step 2: Python matching
    print("Running Python resume matching engine...")

    python_match_result = analyse_resume_match(
        job_analysis,
        profile
    )

    # Step 3: Ollama explanation
    print("Generating AI career explanation...")
    print("Please wait...")

    ai_result = generate_ai_explanation(
        python_match_result,
        job_analysis
    )

    # Step 4: Display combined report
    display_resume_match(
        python_match_result,
        ai_result
    )
