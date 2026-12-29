# Questions for each conversation stage
import streamlit as st


QUESTIONS = {

    "start": "Welcome! Let's create your professional CV. Please type 'Create my CV'.",

    "name": "What is your full name?",

    "email": "What is your email address?",

    "phone": "What is your phone number?",

    "location": "Please provide me your current Location",

    "education_degree": "What is your degree or educational qualification?",

    "education_institution": "Which university or institution did you attend?",

    "education_graduation_year": "What year did you graduate or expect to graduate?",

   "experience_status": "Do you have any work experience? Please answer Yes or No.",

   "experience_company": "Enter company names, separated by commas (e.g., Company A, Company B).",

   "experience_position": "Enter corresponding job positions, separated by commas.",

   "experience_duration": "Enter corresponding work durations, separated by commas (e.g., 3 months, 2 years).",

    "experience_responsibilities": "Enter responsibilities for each company. Use | between responsibilities and ; between companies.",

    "skills": "What are your professional skills? Separate them using commas.",

    "project_name": "What is the name of your project?",

    "project_description": "Describe what your project does and what problem it solves.",

    "project_technologies": "Which technologies or programming languages did you use? Separate them using commas.",

    "summary": "Finally, write a short professional summary about yourself.",

    "complete": "Excellent! We have collected your basic CV information. Let's select a CV template."

}

# Return the question for the current stage

def get_question(current_step):

    return QUESTIONS.get(
        current_step,
        "Sorry, something went wrong."
    )


# Determine the next conversation stage
def get_next_step(current_step, user_input=None):

    steps = {

        "start": "name",

        "name": "email",

        "email": "phone",

        "phone": "location",

        "location":"education_degree",

        "education_degree": "education_institution",

        "education_institution": "education_graduation_year",

        "education_graduation_year": "experience_status",

        "experience_company": "experience_position",

        "experience_position": "experience_duration",

        "experience_duration": "experience_responsibilities",

        "experience_responsibilities": "skills",

        "skills": "project_name",

        "project_name": "project_description",

        "project_description": "project_technologies",

        "project_technologies": "summary",

        "summary": "complete"

    }

    if current_step == "experience_status":

        answer = user_input.strip().lower() if user_input else ""

        if answer == "yes":
            return "experience_company"

        elif answer == "no":
            return "skills"

        else:
            return "experience_status"

    return steps.get(current_step, "complete")



# Save the user's answer in the correct CV section

def save_answer(user_cv, current_step, user_input):

    if current_step == "name":

        user_cv["personal_information"]["name"] = user_input

    elif current_step == "email":

        user_cv["personal_information"]["email"] = user_input

    elif current_step == "phone":

        user_cv["personal_information"]["phone"] = user_input

    elif current_step == "location":

        user_cv["personal_information"]["location"] = user_input

    # EDUCATION

    elif current_step == "education_degree":

        user_cv["education"].append({
            "qualification": user_input,
            "institution": "",
            "graduation_year": "",
            "raw_input": user_input
        })

    elif current_step == "education_institution":

        user_cv["education"][-1]["institution"] = user_input

    elif current_step == "education_graduation_year":

        user_cv["education"][-1]["graduation_year"] = user_input

    # WORK EXPERIENCE

    elif current_step == "experience_company":

       companies = [
           company.strip()
             for company in user_input.split(",")
       ]
       st.session_state["experience_companies"] = companies


    elif current_step == "experience_position":

        positions = [
            position.strip()
            for position in user_input.split(",")
        ]
        st.session_state["experience_positions"] = positions

    elif current_step == "experience_duration":

        durations = [
            duration.strip()
            for duration in user_input.split(",")
        ]
        st.session_state["experience_durations"] = durations

    elif current_step == "experience_responsibilities":

        responsibility_groups = [
            [responsibility.strip() for responsibility in group.split("|") if responsibility.strip()]
            for group in user_input.split(";")
            if group.strip()
        ]
        st.session_state["experience_responsibilities"] = responsibility_groups

        companies = st.session_state.get("experience_companies", [])
        positions = st.session_state.get("experience_positions", [])
        durations = st.session_state.get("experience_durations", [])
        responsibility_groups = st.session_state.get("experience_responsibilities", [])

        if (
            len(companies)
            == len(positions)
            == len(durations)
            == len(responsibility_groups)
        ):
            print("All entries are valid. Proceeding to save the experience.")

            for company, position, duration, responsibilities in zip(
                companies,
                positions,
                durations,
                responsibility_groups
            ):
                user_cv["experience"].append({
                    "company": company,
                    "position": position,
                    "duration": duration,
                    "responsibilities": responsibilities,
                    "raw_input": f"{company}, {position}, {duration}"
                })

        else:
            print("Mismatch in the number of entries. Please ensure that the number of companies, positions, durations, and responsibility groups is the same.")



    # SKILLS

    elif current_step == "skills":

        skills = [
            skill.strip()
            for skill in user_input.split(",")
            if skill.strip()
        ]

        user_cv["skills"].extend(skills)

    # PROJECT NAME

    elif current_step == "project_name":

        user_cv["projects"].append({
            "name": user_input,
            "description": "",
            "technologies": [],
            "raw_input": user_input
        })

    # PROJECT DESCRIPTION

    elif current_step == "project_description":

        user_cv["projects"][-1]["description"] = user_input

    # PROJECT TECHNOLOGIES

    elif current_step == "project_technologies":

        technologies = [
            technology.strip()
            for technology in user_input.split(",")
            if technology.strip()
        ]

        user_cv["projects"][-1]["technologies"] = technologies

    # PROFESSIONAL SUMMARY

    elif current_step == "summary":

        user_cv["professional_summary"] = user_input