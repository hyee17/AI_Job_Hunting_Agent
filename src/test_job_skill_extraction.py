from src.ai_job_analyzer import (
    extract_job_skills_by_section,
    get_section_text
)

job_description = """
Junior-Mid AI Analyst

QUALIFICATIONS AND EXPERIENCES:

The "Must-Haves":

• Education: Minimum Bachelor's degree in Computer Science,
Data Science, Engineering, Mathematics or Information Technology.

• Experience: 2-4 years of experience in AI-related Business
Analysis, Data Analysis or Technical Consulting.

• Programming & Technical Literacy: Foundational programming
skills (e.g., Python, SQL) for data manipulation and querying.

• Applied AI/ML Knowledge: Understanding of Large Language
Models (LLMs), Retrieval-Augmented Generation (RAG), and AI Agents.

The "Bonus Points":

• Technical Pivot: Background as a Junior Data Scientist,
AI Engineer, or Software Developer.

DUTIES AND RESPONSIBILITIES:

• Work with clients to analyze business challenges.
• Identify AI/ML use cases.
• Explore client data.
"""
preferred_text = get_section_text(
    job_description,
    "Bonus Points",
    ["Job Responsibilities", "Duties and Responsibilities"]
)

print("\nBonus Points Section:")
print(preferred_text)

result = extract_job_skills_by_section(job_description)

print("\n========================================")
print("       SKILL EXTRACTION TEST")
print("========================================")

print("\nRequired Skills:")
for skill in result["required_skills"]:
    print("-", skill)

print("\nPreferred Skills:")
for skill in result["preferred_skills"]:
    print("-", skill)
