
from src.ai_job_analyzer import extract_job_skills_by_section

job_description = """
Job Title: Junior AI Engineer

Requirements:

- Python programming is required.
- Knowledge of SQL is essential.
- Understanding of LLMs is a strong plus.
- Experience with RAG is preferred.
- Familiarity with AI Agents is nice to have.
- Docker knowledge is mandatory.

Preferred Skills:

- Experience with TensorFlow is a bonus.
- Knowledge of PyTorch is desirable.

Job Responsibilities:

- Develop AI applications.
- Build backend services.
"""

result = extract_job_skills_by_section(job_description)

print("\n========================================")
print(" OPTIONAL SKILL DETECTION TEST")
print("========================================")

print("\nRequired Skills:")
for skill in result["required_skills"]:
    print("-", skill)

print("\nPreferred Skills:")
for skill in result["preferred_skills"]:
    print("-", skill)
