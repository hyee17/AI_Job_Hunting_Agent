
from src.job_tracker import (
    initialize_database,
    get_saved_jobs,
    display_saved_jobs,
    update_application_status,
    update_job_notes,
    get_application_summary,
    APPLICATION_STATUSES
)


# ==========================================
# 1. DISPLAY MAIN MENU
# ==========================================

def display_menu():
    print("\n========================================")
    print("          AI JOB TRACKING SYSTEM")
    print("========================================")
    print("1. View All Saved Jobs")
    print("2. Search Jobs")
    print("3. Filter Jobs by Application Status")
    print("4. Update Application Status")
    print("5. Add / Edit Application Notes")
    print("6. View Application Progress")
    print("7. Exit")
    print("========================================")


# ==========================================
# 2. VIEW ALL SAVED JOBS
# ==========================================

def view_all_jobs():
    jobs = get_saved_jobs()
    display_saved_jobs(jobs)


# ==========================================
# 3. SEARCH JOBS
# ==========================================

def search_jobs():
    keyword = input(
        "\nEnter job title or company name to search: "
    ).strip().lower()

    if not keyword:
        print("Please enter a search keyword.")
        return

    jobs = get_saved_jobs()

    matching_jobs = [
        job for job in jobs
        if keyword in job["title"].lower()
        or keyword in job["company"].lower()
    ]

    print("\nSearch Results:", len(matching_jobs))

    display_saved_jobs(matching_jobs)


# ==========================================
# 4. FILTER JOBS BY STATUS
# ==========================================

def filter_jobs_by_status():
    print("\nAvailable Application Statuses:")

    for index, status in enumerate(
        APPLICATION_STATUSES, start=1
    ):
        print(f"{index}. {status}")

    try:
        choice = int(input("\nSelect application status: "))

        if choice < 1 or choice > len(APPLICATION_STATUSES):
            print("Invalid selection.")
            return

        selected_status = APPLICATION_STATUSES[choice - 1]

        jobs = get_saved_jobs(status=selected_status)

        print(f"\nJobs with status: {selected_status}")
        display_saved_jobs(jobs)

    except ValueError:
        print("Please enter a valid number.")


# ==========================================
# 5. UPDATE APPLICATION STATUS
# ==========================================

def change_application_status():
    try:
        job_id = int(input("\nEnter Job ID: "))

        # Check whether the job exists
        jobs = get_saved_jobs()

        selected_job = next(
            (job for job in jobs if job["id"] == job_id),
            None
        )

        if selected_job is None:
            print("Job ID not found.")
            return

        print("\nSelected Job:")
        print("Title:", selected_job["title"])
        print("Company:", selected_job["company"])
        print("Current Status:", selected_job["application_status"])

        print("\nAvailable Statuses:")

        for index, status in enumerate(
            APPLICATION_STATUSES, start=1
        ):
            print(f"{index}. {status}")

        choice = int(input("\nSelect new status: "))

        if choice < 1 or choice > len(APPLICATION_STATUSES):
            print("Invalid status selection.")
            return

        new_status = APPLICATION_STATUSES[choice - 1]

        update_application_status(job_id, new_status)

    except ValueError:
        print("Please enter a valid number.")


# ==========================================
# 6. ADD / EDIT APPLICATION NOTES
# ==========================================

def edit_application_notes():
    try:
        job_id = int(input("\nEnter Job ID: "))

        jobs = get_saved_jobs()

        selected_job = next(
            (job for job in jobs if job["id"] == job_id),
            None
        )

        if selected_job is None:
            print("Job ID not found.")
            return

        print("\nSelected Job:")
        print("Title:", selected_job["title"])
        print("Company:", selected_job["company"])

        print("\nCurrent Notes:")
        print(selected_job["notes"] or "No notes available.")

        print("\nEnter your new notes.")
        print("Leave the input empty to clear existing notes.")

        notes = input("\nNotes: ").strip()

        update_job_notes(job_id, notes)

    except ValueError:
        print("Please enter a valid Job ID.")


# ==========================================
# 7. VIEW APPLICATION PROGRESS
# ==========================================

def view_application_progress():
    get_application_summary()


# ==========================================
# 8. MAIN PROGRAM
# ==========================================

def main():
    initialize_database()

    print("\nWelcome to AI Job Tracking System!")

    while True:
        display_menu()

        choice = input("Enter your choice (1-7): ").strip()

        if choice == "1":
            view_all_jobs()

        elif choice == "2":
            search_jobs()

        elif choice == "3":
            filter_jobs_by_status()

        elif choice == "4":
            change_application_status()

        elif choice == "5":
            edit_application_notes()

        elif choice == "6":
            view_application_progress()

        elif choice == "7":
            print("\nThank you for using AI Job Tracking System!")
            print("Goodbye!")
            break

        else:
            print("\nInvalid option. Please select 1-7.")


# ==========================================
# 9. RUN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
