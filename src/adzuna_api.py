
import os
import requests
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")

BASE_URL = "https://api.adzuna.com/v1/api"


def search_adzuna_jobs(
    keywords,
    location,
    country="my",
    page=1,
    results_per_page=10
):
    """
    Search for jobs using Adzuna API.

    Parameters:
        keywords: Job title or search keywords.
        location: Job location.
        country: Country code, initially testing Malaysia (my).
        page: Search result page.
        results_per_page: Number of jobs to retrieve.
    """

    # Check API credentials
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        raise ValueError(
            "Adzuna API credentials are missing. "
            "Please check your .env file."
        )

    # Construct API endpoint
    url = f"{BASE_URL}/jobs/{country}/search/{page}"

    # API request parameters
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "results_per_page": results_per_page,
        "what": keywords,
        "where": location,
        "full_time": 1,
        "content-type": "application/json"
    }

    print("\nConnecting to Adzuna API...")
    print("Keywords:", keywords)
    print("Location:", location)
    print("Country:", country.upper())

    # Send GET request
    response = requests.get(
        url,
        params=params,
        timeout=30
    )

    # Check HTTP response
    response.raise_for_status()

    # Convert JSON response into Python dictionary
    data = response.json()

    # Extract job listings
    jobs = data.get("results", [])

    print("\nAdzuna API connection successful!")
    print("Total jobs found:", data.get("count", 0))
    print("Jobs retrieved:", len(jobs))

    return jobs


def display_adzuna_jobs(jobs):

    print("\n===== ADZUNA JOB LISTINGS =====")

    if not jobs:
        print("No job listings found.")
        return

    for index, job in enumerate(jobs, start=1):

        title = job.get("title", "Not available")

        company = job.get("company", {}).get(
            "display_name", "Not available"
        )

        location = job.get("location", {}).get(
            "display_name", "Not available"
        )

        description = job.get("description", "Not available")

        job_link = job.get("redirect_url", "Not available")

        salary_min = job.get("salary_min")
        salary_max = job.get("salary_max")

        print(f"\nJob {index}")
        print("Title:", title)
        print("Company:", company)
        print("Location:", location)
        print("Description length:", len(description))
        print("\nFull Description:")
        print(description)

        if salary_min is not None or salary_max is not None:
            print("Salary:", salary_min, "-", salary_max)
        else:
            print("Salary: Not available")

        print("Application Link:", job_link)
        print("-" * 60)


# Test Adzuna API independently
if __name__ == "__main__":

    try:
        jobs = search_adzuna_jobs(
            keywords="Junior AI Engineer",
            location="Singapore",
            country="sg",
            results_per_page=10
        )

        display_adzuna_jobs(jobs)

    except requests.exceptions.HTTPError as error:
        print("\nAdzuna API returned an HTTP error.")
        print("Status code:", error.response.status_code)
        print("Response:", error.response.text[:500])

    except requests.exceptions.RequestException as error:
        print("\nNetwork or API request error:", error)

    except (ValueError, KeyError) as error:
        print("\nConfiguration or response error:", error)
