from src.profile_loader import profile

# Load job description
with open("data/sample_job_description.txt", "r") as file:
    JD = file.read()


# Display JD information
def display_JD_info():

    print("\n===== JOB DESCRIPTION =====")

    print(JD)


def display_JD_summary():

    word_count = len(JD.split())
    character_count = len(JD)

    print("\n===== JOB DESCRIPTION SUMMARY =====")

    print("Total Words:", word_count)
    print("Total Characters:", character_count)


def extract_job_information():

    job_title = ""
    company = ""
    location = ""

    for line in JD.splitlines():

        if line.startswith("Job Title:"):
            job_title = line.split(":", 1)[1].strip()

        elif line.startswith("Company:"):
            company = line.split(":", 1)[1].strip()

        elif line.startswith("Location:"):
            location = line.split(":", 1)[1].strip()

    print("\n===== EXTRACTED JOB INFORMATION =====")
    print("Job Title:", job_title)
    print("Company:", company)
    print("Location:", location)

    return job_title, company, location


def extract_technical_skills():
    skills = [
        skill
        for skill_list in profile["technical_skills"].values()
        for skill in skill_list
    ]

    required_skills = []

    for skill in skills:
        if skill.lower() in JD.lower():
            required_skills.append(skill)

    print("\n===== REQUIRED TECHNICAL SKILLS =====")

    if required_skills:
        for skill in required_skills:
            print("-", skill)
    else:
        print("No matching technical skills found.")

    return required_skills

    
def extract_job_sections():

    responsibilities = []
    requirements = []
    preferred_skills = []

    current_section = ""

    for line in JD.splitlines():

        line = line.strip()

        # Identify section headings
        if line.lower().startswith("job responsibilities:"):
            current_section = "responsibilities"

        elif line.lower().startswith("requirements:"):
            current_section = "requirements"

        elif line.lower().startswith("preferred skills:"):
            current_section = "preferred_skills"

        # Store bullet points
        elif line.startswith("-"):

            if current_section == "responsibilities":
                responsibilities.append(line[1:].strip())

            elif current_section == "requirements":
                requirements.append(line[1:].strip())

            elif current_section == "preferred_skills":
                preferred_skills.append(line[1:].strip())

    # Display responsibilities
    print("\n===== JOB RESPONSIBILITIES =====")

    if responsibilities:
        for item in responsibilities:
            print("-", item)
    else:
        print("No responsibilities found.")

    # Display requirements
    print("\n===== JOB REQUIREMENTS =====")

    if requirements:
        for item in requirements:
            print("-", item)
    else:
        print("No requirements found.")

    # Display preferred skills
    print("\n===== PREFERRED SKILLS =====")

    if preferred_skills:
        for item in preferred_skills:
            print("-", item)
    else:
        print("No preferred skills found.")

    return responsibilities, requirements, preferred_skills



def extract_all_job_skills():

    # List of technical skills to search for
    skill_catalogue = [
        "Python",
        "Java",
        "JavaScript",
        "React.js",
        "SQL",
        "FastAPI",
        "Flask",
        "REST API",
        "Machine Learning",
        "Deep Learning",
        "TensorFlow",
        "PyTorch",
        "Large Language Models",
        "LLMs",
        "Ollama",
        "OpenVINO",
        "Git",
        "GitHub",
        "Docker",
        "AWS",
        "SQLite",
        "XGBoost",
        "Cybersecurity",
        "Network Security",
        "Wireshark",
        "Snort",
        "TCP/IP"
    ]

    job_skills = []

    # Search for skills in the job description
    for skill in skill_catalogue:

        if skill.lower() in JD.lower():
            job_skills.append(skill)

    # Display detected skills
    print("\n===== ALL JOB SKILLS FOUND =====")

    if job_skills:
        for skill in job_skills:
            print("-", skill)
    else:
        print("No job skills found.")

    return job_skills



def compare_candidate_skills(job_skills):

    # Get candidate skills from candidate profile
    candidate_skills = [
        skill
        for skill_list in profile["technical_skills"].values()
        for skill in skill_list
    ]

    matching_skills = []
    missing_skills = []

    # Compare job skills against candidate skills
    for skill in job_skills:

        if skill.lower() in [s.lower() for s in candidate_skills]:
            matching_skills.append(skill)

        else:
            missing_skills.append(skill)

    # Display matching skills
    print("\n===== MATCHING SKILLS =====")

    if matching_skills:
        for skill in matching_skills:
            print("-", skill)
    else:
        print("No matching skills found.")

    # Display missing skills
    print("\n===== MISSING SKILLS =====")

    if missing_skills:
        for skill in missing_skills:
            print("-", skill)
    else:
        print("No missing skills found.")

    return matching_skills, missing_skills



def calculate_matching_score(matching_skills, job_skills):

    total_skills = len(job_skills)
    total_matching = len(matching_skills)

    # Avoid division by zero
    if total_skills == 0:
        matching_score = 0

    else:
        matching_score = (total_matching / total_skills) * 100

    print("\n===== JOB MATCHING SCORE =====")
    print("Total Job Skills:", total_skills)
    print("Matching Skills:", total_matching)
    print("Missing Skills:", total_skills - total_matching)
    print(f"Matching Score: {matching_score:.2f}%")

    return matching_score


def analyse_skill_gaps(missing_skills):

    # Define learning priorities
    high_priority = [
        "Python",
        "SQL",
        "Machine Learning",
        "TensorFlow",
        "PyTorch",
        "FastAPI",
        "REST API"
    ]

    medium_priority = [
        "Git",
        "GitHub",
        "Docker",
        "AWS",
        "Deep Learning"
    ]

    high_priority_gaps = []
    medium_priority_gaps = []
    other_gaps = []

    # Categorise missing skills
    for skill in missing_skills:

        if skill.lower() in [s.lower() for s in high_priority]:
            high_priority_gaps.append(skill)

        elif skill.lower() in [s.lower() for s in medium_priority]:
            medium_priority_gaps.append(skill)

        else:
            other_gaps.append(skill)

    # Display skill gap report
    print("\n===== SKILL GAP ANALYSIS =====")

    print("\nHigh Priority - Recommended to Learn First:")

    if high_priority_gaps:
        for skill in high_priority_gaps:
            print("-", skill)
    else:
        print("No high-priority skill gaps.")

    print("\nMedium Priority - Recommended to Learn Next:")

    if medium_priority_gaps:
        for skill in medium_priority_gaps:
            print("-", skill)
    else:
        print("No medium-priority skill gaps.")

    print("\nOther Missing Skills:")

    if other_gaps:
        for skill in other_gaps:
            print("-", skill)
    else:
        print("No other skill gaps.")

    return {
        "high_priority": high_priority_gaps,
        "medium_priority": medium_priority_gaps,
        "other": other_gaps
    }


def generate_job_recommendation(
    matching_score,
    missing_skills
):

    # Determine recommendation based on matching score
    if matching_score >= 75:

        recommendation = "Strong Match"
        advice = "Recommended to Apply"

    elif matching_score >= 50:

        recommendation = "Moderate Match"
        advice = "Consider Applying"

    else:

        recommendation = "Low Match"
        advice = "Improve Skills First"

    # Display recommendation
    print("\n===== JOB RECOMMENDATION =====")

    print("Matching Score:", f"{matching_score:.2f}%")
    print("Recommendation:", recommendation)
    print("Advice:", advice)

    print("\n===== FINAL REMARKS =====")

    if missing_skills:

        print("Skills to improve:")

        for skill in missing_skills:
            print("-", skill)

    else:

        print("You have all detected job skills in your profile!")

    # Return recommendation information
    return {
        "recommendation": recommendation,
        "advice": advice
    }
