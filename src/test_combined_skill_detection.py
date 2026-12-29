
from src.ai_job_analyzer import extract_job_skills_by_section

job_description = """
Job Title: AI Engineer

Requirements:

- Python and SQL are required, while RAG is a strong plus.
- Knowledge of Docker is essential, but familiarity
  with Kubernetes is preferred.
- Experience with LLMs and AI Agents is desirable.
- Java programming is mandatory.

Preferred Skills:

- TensorFlow or PyTorch would be an advantage.

Job Responsibilities:

- Develop AI applications.
"""

result = extract_job_skills_by_section(job_description)

print("\nRequired Skills:")
print(result["required_skills"])

print("\nPreferred Skills:")
print(result["preferred_skills"])
