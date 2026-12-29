
# --------------------------------------------------
# INTELLIGENT JOB SUITABILITY RANKING
# --------------------------------------------------

def normalize_text(value):
    """Convert a value into normalized lowercase text."""

    if value is None:
        return ""

    if isinstance(value, list):
        value = " ".join(str(item) for item in value)

    return " ".join(str(value).lower().split())


# --------------------------------------------------
# 1. EXPERIENCE SUITABILITY SCORE
# --------------------------------------------------

def score_experience_suitability(experience_result):

    if not isinstance(experience_result, dict):
        return None, "Unknown"

    suitability = normalize_text(
        experience_result.get("suitability")
    )

    scores = {
        "suitable": 100,
        "potentially suitable": 75,
        "experience gap": 40,
        "not suitable": 0
    }

    if suitability not in scores:
        return None, "Unknown"

    return scores[suitability], suitability.title()


# --------------------------------------------------
# 2. EDUCATION COMPATIBILITY SCORE
# --------------------------------------------------

def score_education_compatibility(
    education_requirements,
    candidate_profile
):

    if not education_requirements:
        return None, "Unknown"

    candidate = candidate_profile.get("candidate", {})
    education = candidate.get("education", {})

    candidate_education = normalize_text(
        " ".join([
            str(education.get("degree", "")),
            str(education.get("specialization", "")),
            str(education.get("university", ""))
        ])
    )

    requirement = normalize_text(education_requirements)

    if not candidate_education or not requirement:
        return None, "Unknown"

    # Check whether a master's degree is explicitly mandatory.

    master_required = any(
        phrase in requirement
        for phrase in [
            "master's degree required",
            "master degree required",
            "must have a master's",
            "must hold a master's"
        ]
    )

    if master_required and "master" not in candidate_education:
        return 0, "Incompatible"

    # Check whether the candidate has a relevant qualification.

    relevant_fields = [
        "computer science",
        "artificial intelligence",
        "data science",
        "cybersecurity",
        "information technology",
        "software engineering"
    ]

    candidate_has_degree = any(
        word in candidate_education
        for word in ["bachelor", "master", "degree", "diploma"]
    )

    if not candidate_has_degree:
        return None, "Unknown"

    field_match = any(
        field in requirement and field in candidate_education
        for field in relevant_fields
    )

    if field_match:
        return 100, "Compatible"

    # A general bachelor's requirement is compatible with a
    # candidate who holds a bachelor's degree.

    general_degree_required = any(
        phrase in requirement
        for phrase in [
            "bachelor's degree",
            "bachelor degree",
            "bachelor or master",
            "bachelor's or master's"
        ]
    )

    if general_degree_required and "bachelor" in candidate_education:
        return 100, "Compatible"

    # Avoid assuming incompatibility when the requirement is unclear.

    return None, "Unknown"


# --------------------------------------------------
# 3. LOCATION COMPATIBILITY SCORE
# --------------------------------------------------

def score_location_compatibility(
    job_location,
    candidate_profile
):

    if not job_location:
        return None, "Unknown"

    candidate = candidate_profile.get("candidate", {})
    preferences = candidate_profile.get("preferences", {})

    # Collect the candidate's preferred locations.

    preferred_locations = []

    for key in ["location", "locations", "target_locations"]:
        value = preferences.get(key)

        if isinstance(value, list):
            preferred_locations.extend(value)

        elif isinstance(value, str) and value.strip():
            preferred_locations.append(value)

    candidate_location = candidate.get("location")

    if candidate_location:
        preferred_locations.append(candidate_location)

    if not preferred_locations:
        return None, "Unknown"

    job_location_text = normalize_text(job_location)

    preferred_locations = [
        normalize_text(location)
        for location in preferred_locations
        if location
    ]

    # Exact or partial location match.

    for location in preferred_locations:

        if (
            location in job_location_text
            or job_location_text in location
        ):
            return 100, "Preferred Location"

    # Recognize country-level compatibility.

    location_countries = {
        "malaysia": "malaysia",
        "singapore": "singapore"
    }

    job_country = None

    for country in location_countries:
        if country in job_location_text:
            job_country = country
            break

    preferred_countries = set()

    for location in preferred_locations:
        for country in location_countries:
            if country in location:
                preferred_countries.add(country)

    if job_country and job_country in preferred_countries:
        return 100, "Preferred Country"

    return 0, "Outside Preferred Location"


# --------------------------------------------------
# 4. EMPLOYMENT TYPE COMPATIBILITY SCORE
# --------------------------------------------------


def score_employment_compatibility(
    employment_type,
    candidate_profile
):

    if not employment_type:
        return None, "Unknown"

    preferences = candidate_profile.get("preferences", {})

    preferred_types = preferences.get("employment_type", [])

    if isinstance(preferred_types, str):
        preferred_types = [preferred_types]

    if not preferred_types:
        return None, "Unknown"

    def normalize_employment_type(value):

        value = normalize_text(value)

        aliases = {
            "full time": "full-time",
            "fulltime": "full-time",
            "part time": "part-time",
            "parttime": "part-time",
            "internship": "internship",
            "contract": "contract",
            "freelance": "freelance",
            "temporary": "temporary"
        }

        return aliases.get(value, value)

    job_type = normalize_employment_type(employment_type)

    preferred_types = [
        normalize_employment_type(item)
        for item in preferred_types
    ]

    if job_type in preferred_types:
        return 100, "Matches Preference"

    return 0, "Does Not Match Preference"


# --------------------------------------------------
# 5. CALCULATE OVERALL JOB SUITABILITY
# --------------------------------------------------

def calculate_job_suitability(
    job_listing,
    job_analysis,
    resume_match,
    candidate_profile
):

    # Scoring weights.

    weights = {
        "technical_match": 50,
        "experience": 25,
        "education": 10,
        "location": 10,
        "employment_type": 5
    }

    # Retrieve existing technical matching score.

    technical_score = resume_match.get("match_percentage")

    if not isinstance(technical_score, (int, float)):
        technical_score = None

    # Retrieve experience suitability.

    experience_result = resume_match.get(
        "experience_suitability", {}
    )

    experience_score, experience_status = (
        score_experience_suitability(experience_result)
    )

    # Evaluate education.

    education_score, education_status = (
        score_education_compatibility(
            job_analysis.get("education_requirements"),
            candidate_profile
        )
    )

    # Evaluate location.

    location = (
        job_listing.get("location")
        or job_analysis.get("location")
    )

    location_score, location_status = (
        score_location_compatibility(
            location,
            candidate_profile
        )
    )

    # Evaluate employment type.

    employment_type = (
        job_listing.get("employment_type")
        or job_analysis.get("employment_type")
    )

    employment_score, employment_status = (
        score_employment_compatibility(
            employment_type,
            candidate_profile
        )
    )

    # Collect component scores.

    components = {
        "technical_match": {
            "score": technical_score,
            "weight": weights["technical_match"],
            "status": "Evaluated" if technical_score is not None else "Unknown"
        },
        "experience": {
            "score": experience_score,
            "weight": weights["experience"],
            "status": experience_status
        },
        "education": {
            "score": education_score,
            "weight": weights["education"],
            "status": education_status
        },
        "location": {
            "score": location_score,
            "weight": weights["location"],
            "status": location_status
        },
        "employment_type": {
            "score": employment_score,
            "weight": weights["employment_type"],
            "status": employment_status
        }
    }

    # Exclude unknown categories from the calculation.

    weighted_total = 0
    available_weight = 0

    for component in components.values():

        score = component["score"]

        if score is None:
            continue

        weighted_total += (
            score * component["weight"]
        )

        available_weight += component["weight"]

    if available_weight == 0:

        overall_score = None
        coverage = 0

    else:

        overall_score = round(
            weighted_total / available_weight,
            2
        )

        coverage = round(
            available_weight / sum(weights.values()) * 100,
            2
        )

    # Determine recommendation.

    if overall_score is None:

        recommendation = "Not Evaluated"

    elif experience_status == "Not Suitable":

        recommendation = "Not Recommended"

    elif experience_status == "Experience Gap":

        recommendation = "Lower Priority"

    elif overall_score >= 80:

        recommendation = "Strongly Consider"

    elif overall_score >= 65:

        recommendation = "Consider Applying"

    elif overall_score >= 50:

        recommendation = "Lower Priority"

    else:

        recommendation = "Not Recommended"

    return {
        "overall_suitability_score": overall_score,
        "recommendation": recommendation,
        "evaluation_coverage": coverage,
        "components": components
    }
