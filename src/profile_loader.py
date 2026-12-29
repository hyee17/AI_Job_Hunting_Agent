
import json

# Load candidate profile
with open("data/candidate_profile.json", "r") as file:
    profile = json.load(file)


# Display candidate information
def display_candidate_info():

    candidate = profile["candidate"]

    print("===== CANDIDATE PROFILE =====")

    print("Degree:", candidate["education"]["degree"])

    print("Specialization:", candidate["education"]["specialization"])

    print("Location:", candidate["location"])

    print("\n===== PREFERRED POSITIONS =====")

    for position in profile["preferred_positions"]:
        print("-", position)


# Display technical skills by category
def display_skills_by_category():

    print("\n===== TECHNICAL SKILLS =====")

    skills = profile["technical_skills"]

    for category, skill_list in skills.items():

        print(f"\n{category}:")

        for skill in skill_list:
            print("-", skill)


# Count total technical skills
def count_total_skills():

    total_skills = 0

    for skill_list in profile["technical_skills"].values():
        total_skills += len(skill_list)

    print("\nTotal Technical Skills:", total_skills)


def search_skill():

    search = input("\nEnter skill: ").strip()

    found = False

    for category, skill_list in profile["technical_skills"].items():

        for skill in skill_list:

            if skill.lower() == search.lower():

                print(f"\nResult: {skill} is found in {category}.")
                found = True
                break

        if found:
            break

    if not found:
        print(f"\nResult: {search} is not found in candidate profile.")