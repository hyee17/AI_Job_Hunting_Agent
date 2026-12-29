
import os
import requests
from dotenv import load_dotenv

# Load credentials from .env
load_dotenv()

JOOBLE_MY_API_KEY = os.getenv("JOOBLE_MY_API_KEY")

BASE_URL = "https://my.jooble.org/api/"


def search_jooble_jobs(
    keywords,
    location,
    page=1,
    results_per_page=10
):
    """
    Search for jobs using Jooble Malaysia API.
    """

    # Check API credentials
    if not JOOBLE_MY_API_KEY:
        raise ValueError(
            "Jooble Malaysia API key is missing. "
            "Please check your .env file."
        )

    # Construct API endpoint
    url = f"{BASE_URL}{JOOBLE_MY_API_KEY}"

    # Prepare JSON request body
    payload = {
        "keywords": keywords,
        "location": location,
        "page": page,
        "ResultOnPage": results_per_page,
        "companysearch": False
    }

    print("\nConnecting to Jooble Malaysia API...")
    print("Keywords:", keywords)
    print("Location:", location)

    # Send POST request
    response = requests.post(
        url,
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=30
    )

    # Check HTTP response
    response.raise_for_status()

    # Convert JSON response into Python dictionary
    data = response.json()

    # Extract job listings
    jobs = data.get("jobs", [])

    print("\nJooble API connection successful!")
    print("Total jobs found:", data.get("totalCount", 0))
    print("Jobs retrieved:", len(jobs))

    return jobs


def display_jooble_jobs(jobs):

    print("\n===== JOOBLE JOB LISTINGS =====")

    if not jobs:
        print("No job listings found.")
        return

    for index, job in enumerate(jobs, start=1):

        title = job.get("title", "Not available")
        company = job.get("company", "Not available")
        location = job.get("location", "Not available")
        description = job.get("snippet", "Not available")
        salary = job.get("salary", "Not available")
        employment_type = job.get("type", "Not available")
        job_link = job.get("link", "Not available")

        print(f"\nJob {index}")
        print("Title:", title)
        print("Company:", company)
        print("Location:", location)
        print("Description:", description[:300])
        print("Salary:", salary)
        print("Employment Type:", employment_type)
        print("Application Link:", job_link)

        print("-" * 60)


# Test Jooble API independently
if __name__ == "__main__":

    try:
        jobs = search_jooble_jobs(
            keywords="Junior AI Engineer",
            location="Kuala Lumpur",
            results_per_page=10
        )

        display_jooble_jobs(jobs)

    except requests.exceptions.HTTPError as error:
        print("\nJooble API returned an HTTP error.")
        print("Status code:", error.response.status_code)
        print("Response:", error.response.text[:500])

    except requests.exceptions.RequestException as error:
        # Avoid printing the exception URL because it may contain the API key.
        print("\nNetwork or API request error:", type(error).__name__)

    except (ValueError, KeyError) as error:
        print("\nConfiguration or response error:", error)
