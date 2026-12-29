
import requests
import re
import html

from bs4 import BeautifulSoup


def clean_job_description(description):
    if not isinstance(description, str):
        return ""

    description = html.unescape(description)

    # Remove HTML tags
    description = re.sub(r"<[^>]+>", " ", description)

    # Preserve line breaks while cleaning individual lines
    lines = description.splitlines()

    cleaned_lines = []

    for line in lines:
        line = re.sub(r"[ \t]+", " ", line)
        line = line.strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def retrieve_job_description(job_url):

    if not job_url:
        return {
            "success": False,
            "description": "",
            "source": None,
            "status": "missing_url",
            "message": "Job URL is missing."
        }

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 "
            "(KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    try:

        response = requests.get(
            job_url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        for element in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript"
        ]):
            element.decompose()

        page_text = soup.get_text(
            separator=" ",
            strip=True
        )

        description = clean_job_description(page_text)

        if not description:

            return {
                "success": False,
                "description": "",
                "source": job_url,
                "status": "empty_content",
                "message": "No readable page content found."
            }

        return {
            "success": True,
            "description": description,
            "source": job_url,
            "status": "success",
            "message": "Page content retrieved successfully."
        }

    except requests.exceptions.HTTPError as error:

        status_code = error.response.status_code

        return {
            "success": False,
            "description": "",
            "source": job_url,
            "status": f"http_{status_code}",
            "message": f"HTTP error: {error}"
        }

    except requests.exceptions.Timeout:

        return {
            "success": False,
            "description": "",
            "source": job_url,
            "status": "timeout",
            "message": "Request timed out."
        }

    except requests.exceptions.RequestException as error:

        return {
            "success": False,
            "description": "",
            "source": job_url,
            "status": "request_failed",
            "message": f"Request failed: {error}"
        }

    except Exception as error:

        return {
            "success": False,
            "description": "",
            "source": job_url,
            "status": "unexpected_error",
            "message": f"Unexpected error: {error}"
        }


if __name__ == "__main__":

    test_url = "https://my.jooble.org/jdp/-3788117005633383967"

    result = retrieve_job_description(test_url)

    print("\n========== RETRIEVAL TEST ==========")

    print("Success:", result["success"])
    print("Status:", result["status"])
    print("Source:", result["source"])
    print("Message:", result["message"])
    print("Description length:", len(result["description"]))

    print("\nRetrieved content:")
    print(result["description"][:1000])