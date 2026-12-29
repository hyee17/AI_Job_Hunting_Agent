
import sqlite3
import json
import hashlib
from pathlib import Path


# ==========================================
# 1. DATABASE CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "job_tracker.db"

APPLICATION_STATUSES = [
    "Not Applied",
    "Applied",
    "Interview",
    "Rejected",
    "Offered"
]


# ==========================================
# 2. CREATE DATABASE AND TABLE
# ==========================================

def initialize_database():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            job_key TEXT UNIQUE,

            source TEXT,
            title TEXT,
            company TEXT,
            location TEXT,
            description TEXT,
            salary TEXT,
            employment_type TEXT,
            link TEXT,

            search_category TEXT,
            matched_roles TEXT,
            detected_location TEXT,
            experience_level TEXT,
            work_modes TEXT,
            detected_employment TEXT,

            matching_score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            score_breakdown TEXT,

            application_status TEXT DEFAULT 'Not Applied',
            notes TEXT DEFAULT '',

            date_added TEXT DEFAULT CURRENT_TIMESTAMP,
            last_updated TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()

    print("Database initialized successfully!")


# ==========================================
# 3. GENERATE UNIQUE JOB IDENTIFIER
# ==========================================

def generate_job_key(job):
    title = job.get("title", "").strip().lower()
    company = job.get("company", "").strip().lower()
    location = job.get("location", "").strip().lower()
    link = job.get("link", "").strip().lower()

    if title and company:
        unique_value = f"{title}|{company}|{location}"
    else:
        unique_value = link or f"{title}|{company}|{location}"

    return hashlib.sha256(
        unique_value.encode("utf-8")
    ).hexdigest()


# ==========================================
# 4. SAVE JOB LISTINGS
# ==========================================

def save_jobs(jobs):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    saved_count = 0
    updated_count = 0

    for job in jobs:
        job_key = generate_job_key(job)

        cursor.execute(
            "SELECT id FROM jobs WHERE job_key = ?",
            (job_key,)
        )

        existing_job = cursor.fetchone()

        cursor.execute("""
            INSERT INTO jobs (
                job_key,
                source,
                title,
                company,
                location,
                description,
                salary,
                employment_type,
                link,
                search_category,
                matched_roles,
                detected_location,
                experience_level,
                work_modes,
                detected_employment,
                matching_score,
                matched_skills,
                missing_skills,
                score_breakdown
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

            ON CONFLICT(job_key) DO UPDATE SET
                source = excluded.source,
                title = excluded.title,
                company = excluded.company,
                location = excluded.location,
                description = excluded.description,
                salary = excluded.salary,
                employment_type = excluded.employment_type,
                link = excluded.link,
                search_category = excluded.search_category,
                matched_roles = excluded.matched_roles,
                detected_location = excluded.detected_location,
                experience_level = excluded.experience_level,
                work_modes = excluded.work_modes,
                detected_employment = excluded.detected_employment,
                matching_score = excluded.matching_score,
                matched_skills = excluded.matched_skills,
                missing_skills = excluded.missing_skills,
                score_breakdown = excluded.score_breakdown,
                last_updated = CURRENT_TIMESTAMP
        """, (
            job_key,
            job.get("source", ""),
            job.get("title", ""),
            job.get("company", ""),
            job.get("location", ""),
            job.get("description", ""),
            job.get("salary", ""),
            job.get("employment_type", ""),
            job.get("link", ""),
            job.get("search_category", ""),
            json.dumps(job.get("matched_roles", [])),
            job.get("detected_location", ""),
            job.get("experience_level", ""),
            json.dumps(job.get("work_modes", [])),
            job.get("detected_employment", ""),
            job.get("matching_score", 0),
            json.dumps(job.get("matched_skills", [])),
            json.dumps(job.get("missing_skills", [])),
            json.dumps(job.get("score_breakdown", {}))
        ))

        if existing_job:
            updated_count += 1
        else:
            saved_count += 1

    connection.commit()
    connection.close()

    print("\nJob database update completed.")
    print("New jobs saved:", saved_count)
    print("Existing jobs updated:", updated_count)
    print("Total processed:", len(jobs))


# ==========================================
# 5. RETRIEVE SAVED JOBS
# ==========================================

def get_saved_jobs(status=None):
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    if status:
        cursor.execute("""
            SELECT * FROM jobs
            WHERE application_status = ?
            ORDER BY matching_score DESC
        """, (status,))
    else:
        cursor.execute("""
            SELECT * FROM jobs
            ORDER BY matching_score DESC
        """)

    jobs = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return jobs


# ==========================================
# 6. UPDATE APPLICATION STATUS
# ==========================================

def update_application_status(job_id, new_status):
    if new_status not in APPLICATION_STATUSES:
        print("Invalid application status.")
        print("Available statuses:", APPLICATION_STATUSES)
        return False

    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE jobs
        SET application_status = ?,
            last_updated = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (new_status, job_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    if updated:
        print(f"Job ID {job_id} status updated to: {new_status}")
    else:
        print(f"Job ID {job_id} was not found.")

    return updated


# ==========================================
# 7. DISPLAY SAVED JOBS
# ==========================================

def display_saved_jobs(jobs):
    if not jobs:
        print("\nNo saved jobs found.")
        return

    print("\n========================================")
    print("             SAVED JOB LIST")
    print("========================================")

    for job in jobs:
        print("\nJob ID:", job["id"])
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Location:", job["location"])
        print("Matching Score:", job["matching_score"], "%")
        print("Application Status:", job["application_status"])
        print("Job Link:", job["link"])
        print("-" * 50)


# ==========================================
# 8. APPLICATION PROGRESS SUMMARY
# ==========================================

def get_application_summary():
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT application_status, COUNT(*)
        FROM jobs
        GROUP BY application_status
    """)

    results = cursor.fetchall()
    connection.close()

    summary = {
        status: 0
        for status in APPLICATION_STATUSES
    }

    for status, count in results:
        summary[status] = count

    print("\n========================================")
    print("       APPLICATION PROGRESS")
    print("========================================")

    total = sum(summary.values())

    print("Total Saved Jobs:", total)

    for status, count in summary.items():
        print(f"{status}: {count}")

    return summary


# ==========================================
# 10. UPDATE APPLICATION NOTES
# ==========================================

def update_job_notes(job_id, notes):
    connection = sqlite3.connect(DATABASE_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE jobs
        SET notes = ?,
            last_updated = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (notes, job_id))

    connection.commit()

    updated = cursor.rowcount > 0

    connection.close()

    if updated:
        print(f"Notes updated successfully for Job ID {job_id}.")
    else:
        print(f"Job ID {job_id} was not found.")

    return updated
    
# ==========================================
# 9. TEST DATABASE FUNCTIONS
# ==========================================

if __name__ == "__main__":
    initialize_database()

    jobs = get_saved_jobs()
    display_saved_jobs(jobs)

    get_application_summary()
