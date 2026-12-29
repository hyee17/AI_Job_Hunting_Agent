
from src.profile_loader import (
    display_candidate_info,
    display_skills_by_category,
    count_total_skills,
    #search_skill
)

from src.job_analyzer import (
    display_JD_info,
    display_JD_summary,
    extract_job_information,
    extract_technical_skills,
    extract_job_sections,
    extract_all_job_skills,
    compare_candidate_skills,
    calculate_matching_score,
    analyse_skill_gaps,
    generate_job_recommendation
)


def main():

    # Stage 1: Candidate Profile
    display_candidate_info()
    display_skills_by_category()
    count_total_skills()
    #search_skill()

    # Stage 2: Job Description Analysis
    display_JD_info()
    display_JD_summary()

    job_title, company, location = extract_job_information()

    required_skills = extract_technical_skills()

    responsibilities, requirements, preferred_skills = extract_job_sections()

    job_skills = extract_all_job_skills()

    matching_skills, missing_skills = compare_candidate_skills(job_skills)

    matching_score = calculate_matching_score(
        matching_skills,
        job_skills
    )

    skill_gap_analysis = analyse_skill_gaps(missing_skills)

    recommendation = generate_job_recommendation(
        matching_score,
        missing_skills
    )

    # Combine extracted information
    job_data = {
        "job_title": job_title,
        "company": company,
        "location": location,
        "job_skills": job_skills,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "matching_score": matching_score,
        "required_skills": required_skills,
        "responsibilities": responsibilities,
        "requirements": requirements,
        "preferred_skills": preferred_skills,
        "skill_gap_analysis": skill_gap_analysis,
        "recommendation": recommendation
    }

    # Display complete job data
    print("\n===== COMPLETE JOB DATA =====")
    print(job_data)


if __name__ == "__main__":
    main()
