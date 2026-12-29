
from src.profile_loader import profile

from src.job_suitability import calculate_job_suitability


# Sample job listing
job_listing = {
    "title": "AI Engineer",
    "company": "Techzu Ichicode Pte Ltd",
    "location": "Malaysia",
    "employment_type": "Full-time"
}


# Sample job analysis
job_analysis = {
    "education_requirements": (
        "Bachelor's or Master's degree in Computer Science, "
        "Artificial Intelligence, Data Science, or related field."
    ),
    "employment_type": "Full-time"
}


# Sample existing resume matching result
# These values simulate your existing Python matching output.
resume_match = {
    "match_percentage": 46.43,
    "experience_suitability": {
        "candidate_experience": "Fresh Graduate / Entry Level",
        "required_experience": "2-5 years",
        "suitability": "Experience Gap",
        "reason": "The employer expects several years of experience."
    }
}


# Calculate overall suitability
result = calculate_job_suitability(
    job_listing,
    job_analysis,
    resume_match,
    profile
)


# Display results
print("\n========================================")
print("      JOB SUITABILITY TEST")
print("========================================")

print(
    "\nOverall Suitability Score:",
    result["overall_suitability_score"]
)

print(
    "Recommendation:",
    result["recommendation"]
)

print(
    "Evaluation Coverage:",
    result["evaluation_coverage"],
    "%"
)

print("\n--- COMPONENT BREAKDOWN ---")

for name, component in result["components"].items():

    print(f"\n{name}")
    print("Score:", component["score"])
    print("Weight:", component["weight"])
    print("Status:", component["status"])

print("\n========================================")
print("           TEST COMPLETED")
print("========================================")
