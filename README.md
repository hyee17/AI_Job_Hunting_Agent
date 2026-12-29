# AI Job Hunting Agent

An Agentic AI-powered job hunting assistant designed to simplify and automate the job search process through job discovery, job description analysis, resume matching, job suitability evaluation, and application tracking.

## Overview

The AI Job Hunting Agent is a Python-based project that aims to help job seekers discover suitable career opportunities based on their qualifications, technical skills, experience, and career preferences.

The system integrates job search APIs and Large Language Models (LLMs) to analyze job opportunities, evaluate candidate suitability, and assist with job hunting decisions.

This project is currently under development, with ongoing improvements towards a more autonomous Agentic AI workflow.

## Key Features

- **Candidate Profile Management** – Loads candidate information, education, technical skills, experience, and preferred career areas.
- **Job Description Analysis** – Extracts job requirements, technical skills, qualifications, and relevant information.
- **Automated Job Search** – Retrieves job opportunities through Jooble and Adzuna APIs.
- **Resume Matching** – Compares candidate qualifications and skills against job requirements.
- **AI-Powered Analysis** – Uses Ollama and LLMs to support job description analysis and resume evaluation.
- **Job Suitability Evaluation** – Assesses how suitable a job opportunity is for the candidate.
- **Job Application Tracking** – Stores and manages job application records using SQLite.
- **Skill Detection** – Identifies required, combined, and optional skills from job descriptions.

## Technologies Used

| Category | Technologies |
|---|---|
| Programming Language | Python |
| AI / LLM | Ollama, Large Language Models |
| Job Search APIs | Jooble API, Adzuna API |
| Database | SQLite |
| Environment Management | Python dotenv |
| Testing | Python unittest / pytest (as applicable) |

## Project Structure

```text
AI_Job_Hunting_Agent/
│
├── data/
│   ├── candidate_profile.json
│   ├── sample_job_description.txt
│   └── job_tracker.db
│
├── src/
│   ├── __init__.py
│   ├── profile_loader.py
│   ├── job_analyzer.py
│   ├── adzuna_api.py
│   ├── jooble_api.py
│   ├── job_search.py
│   ├── job_tracker.py
│   ├── job_tracker_menu.py
│   ├── agent_tools.py
│   ├── ai_agent.py
│   ├── ai_job_analyzer.py
│   ├── ai_resume_matcher.py
│   ├── job_description_checker.py
│   ├── job_description_retriever.py
│   ├── job_suitability.py
│   ├── ollama_client.py
│   ├── resume_matcher.py
│   └── tests/
│       └── ...
│
├── .env.example
├── .gitignore
├── main.py
├── requirements.txt
└── README.md
```

*Note: The structure above describes the current project components. The test files are maintained in `src/` until they are reorganized.*

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/AI_Job_Hunting_Agent.git
cd AI_Job_Hunting_Agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your own API credentials and configure your Ollama connection.

### 5. Run the application

```bash
python main.py
```

## Configuration

The application uses external job search APIs and a locally running Ollama service.

- **Jooble API:** Job opportunity retrieval.
- **Adzuna API:** Job opportunity retrieval.
- **Ollama:** Local LLM integration for AI-powered analysis.

API credentials must be configured locally. Never commit your actual `.env` file.

## Development Roadmap

- [x] Candidate profile loading
- [x] Job description analysis
- [x] Resume and job matching
- [x] Job search API integration
- [x] Job application tracking
- [x] Initial Ollama integration
- [x] Skill detection and job suitability components
- [ ] Improve Agentic AI decision-making
- [ ] Enhance autonomous job discovery and recommendations
- [ ] Improve multi-step agent workflows
- [ ] Develop a user-friendly interface
- [ ] Expand automated testing

## Project Status

**Ongoing Development**

This project is continuously being improved with the goal of developing an intelligent job hunting assistant that can perform multiple job search and evaluation tasks with minimal manual intervention.

## Author

Developed as a personal AI and software engineering portfolio project.

## Disclaimer

This project is intended for educational and personal productivity purposes. Job listings, matching scores, and AI-generated recommendations should be independently reviewed before making career decisions.