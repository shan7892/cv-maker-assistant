import re
import phonenumbers
from datetime import datetime

# ==========================================
# 1. CHECK IRRELEVANT USER INPUT
# ==========================================

def is_irrelevant_input(user_input, current_step):

    text = user_input.strip().lower()

    # Allow numeric information in these CV fields
    numeric_steps = [
        "phone",
        "education_graduation_year",
        "experience_duration"
    ]

    # Reject mathematical expressions
    if current_step not in numeric_steps:

        if re.fullmatch(r"[\d\s()+*/%=.\-]+", text):
            return True

    # Reject basic mathematical questions
    math_patterns = [
        r"^(what is|how much is|calculate|solve)\s+[\d\s()+*/%=.\-]+\??$",

        r"^\d+\s*(plus|minus|times|multiplied by|divided by)\s*\d+\??$"
    ]

    for pattern in math_patterns:

        if re.search(pattern, text):
            return True

    # Reject clearly unrelated requests
    irrelevant_patterns = [
        r"\bhow (do i|to) make coffee\b",
        r"\btell me (a )?joke\b",
        r"\bwhat(?:'s| is) the weather\b",
        r"\bshow me (a )?recipe\b"
    ]

    for pattern in irrelevant_patterns:

        if re.search(pattern, text):
            return True

    return False


# ==========================================
# 2. VALIDATE USER ANSWERS
# ==========================================

def validate_answer(current_step, user_input):

    user_input = user_input.strip()
    text = user_input.lower()

    # Reject empty messages
    if not user_input:

        return False, "Please enter your answer."

    # Reject irrelevant input
    if is_irrelevant_input(user_input, current_step):

        return False, "Sorry! Please provide information relevant to your CV."

    # ======================================
    # INITIAL CV REQUEST
    # ======================================

    if current_step == "start":

        negative_patterns = [
            r"\b(?:do\s*not|don't|dont|cannot|can't|cant|no|never)\b.*"
            r"\b(?:want|need|create|make|build|generate)\b.*"
            r"\b(?:cv|resume|résumé|curriculum vitae)\b",
            r"\b(?:not interested|no need|don't need|do not need)\b",
        ]

        if any(re.search(pattern, text) for pattern in negative_patterns):
            return False, "Understood. I will not create a CV."

        cv_patterns = [
            r"^(?:create|make|build|generate)\s+(?:me\s+)?(?:a\s+|an\s+)?"
            r"(?:cv|resume|résumé|curriculum vitae)(?:\s+please)?[.!?]?$",
            r"^i\s+(?:want|need)\s+(?:to\s+(?:create|make|build|generate)\s+)?"
            r"(?:me\s+)?(?:a\s+|an\s+)?(?:cv|resume|résumé|curriculum vitae)[.!?]?$",
            r"^(?:cv|resume|résumé|curriculum vitae)[.!?]?$",
        ]

        if any(re.search(pattern, text) for pattern in cv_patterns):
            return True, "CV-related request accepted."

        return False, "Sorry! I can only help with CV creation."

    # ======================================
    # VALIDATE NAME
    # ======================================

    elif current_step == "name":

        if (
            len(user_input) >= 2
            and any(char.isalpha() for char in user_input)
            and all(char.isalpha() or char in " .'-" for char in user_input)
        ):

            return True, "Name accepted."

        else:

            return False, "Please enter a valid name."

    # ======================================
    # VALIDATE EMAIL
    # ======================================

    elif current_step == "email":

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if re.fullmatch(email_pattern, user_input):

            return True, "Email accepted."

        else:

            return False, "Please enter a valid email address."

    # ======================================
    # VALIDATE PHONE NUMBER
    # ======================================

    elif current_step == "phone":

       if not user_input.startswith("+"):
         return False, "Please include your country code, starting with + (e.g. +92...)."

       try:
        parsed_number = phonenumbers.parse(user_input, None)

        if phonenumbers.is_valid_number(parsed_number):
            return True, "Phone number accepted."

        return False, "Please enter a valid international phone number."

       except phonenumbers.NumberParseException:
        return False, "Please enter a valid international phone number."

    # ======================================
    # VALIDATE Location
    # ======================================
    elif current_step == "location":

        if(
            len(user_input)>=2
            and any(char.isalpha() for char in user_input)
            and all(char.isalnum() or char in " .,'-/" for char in user_input)
           ):
            return True, "Location accepted."

        else:

            return False, "Please Provide a valid Location."
    # ======================================
    # VALIDATE EDUCATIONAL QUALIFICATION
    # ======================================

    elif current_step == "education_degree":

      if (
        len(user_input) >= 3
        and any(char.isalpha() for char in user_input)
        and all(
            char.isalnum() or char in " ().,'-"
            for char in user_input
        )
    ):
        return True, "Educational qualification accepted."

      else:
        return False, "Please enter a valid degree or qualification."

    # ======================================
    # VALIDATE UNIVERSITY / INSTITUTION
    # ======================================

    elif current_step == "education_institution":

      if (
        len(user_input) >= 3
        and any(char.isalpha() for char in user_input)
        and all(
            char.isalnum() or char in " ().,'&/-"
            for char in user_input
        )
    ):
        return True, "Institution accepted."

      else:
        return False, "Please enter a valid university or institution name."
    # ======================================
    # VALIDATE GRADUATION YEAR
    # ======================================

    elif current_step == "education_graduation_year":
        try:
            year = int(user_input)

            current_year = datetime.now().year
            if 1990 <= year <= current_year + 5:

                return True, "Graduation year accepted."

            return False, "Please enter a valid four-digit graduation year."

        except ValueError:
            return False, "Please enter a valid four-digit graduation year."
    # ======================================
    # VALIDATE WORK EXPERIENCE STATUS
    # ======================================

    elif current_step == "experience_status":

        if text in ["yes", "no"]:

            return True, "Work experience status accepted."

        else:

            return False, "Please answer Yes or No."

    # ======================================
    # VALIDATE COMPANY NAME
    # ======================================

    elif current_step == "experience_company":

       if (
        len(user_input) >= 2
        and any(char.isalpha() for char in user_input)
        and all(
            char.isalnum() or char in " ().,'&/-"
            for char in user_input
        )
    ):
        return True, "Company name accepted."

       else:
        return False, "Please enter a valid company name."

    # ======================================
    # VALIDATE JOB POSITION
    # ======================================

    elif current_step == "experience_position":

        if (
            len(user_input) >= 2
            and any(char.isalpha() for char in user_input)
        ):

            return True, "Job position accepted."

        else:

            return False, "Please enter a valid job position."

    # ======================================
# VALIDATE EMPLOYMENT DURATION
# ======================================

    elif current_step == "experience_duration":

         durations = user_input.split(",")

         if any(not duration.strip() for duration in durations):
            return False, "Please enter a valid duration without empty entries."

         durations = [
            duration.strip()
            for duration in durations
        ]

         for duration in durations:

             match = re.fullmatch(
             r"((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2}|present|current)",
             duration,
             re.IGNORECASE
             )

             if match:
                start_year = int(match.group(1))
                end_value = match.group(2).lower()

                if end_value not in ["present", "current"]:
                   end_year = int(end_value)

                   if start_year > end_year:
                      return False, "Starting year cannot be later than ending year."

                continue

         valid_duration = re.fullmatch(
            r"\d+\s*(day|days|week|weeks|month|months|year|years)",
            duration,
            re.IGNORECASE
         )

         if not valid_duration:
            return False, "Please enter valid durations, such as 3 months or 2025-2026."

         return True, "Employment duration accepted."

    # ======================================
    # VALIDATE RESPONSIBILITIES
    # ======================================

    elif current_step == "experience_responsibilities":

        if (
            5 <= len(user_input) <= 1000
            and any(char.isalpha() for char in user_input)
        ):

            return True, "Responsibilities accepted."

        else:

            return False, "Please describe your responsibilities."

    # ======================================
    # VALIDATE SKILLS
    # ======================================

    elif current_step == "skills":

        skills = [
            skill.strip()
            for skill in user_input.split(",")
            if skill.strip()
        ]

        if (
            skills
            and all(any(char.isalpha() for char in skill) for skill in skills)
        ):

            return True, "Skills accepted."

        else:

            return False, "Please enter valid skills separated by commas."

    # ======================================
    # VALIDATE PROJECT NAME
    # ======================================

    elif current_step == "project_name":

        if (
            len(user_input) >= 3
            and any(char.isalpha() for char in user_input)
        ):

            return True, "Project name accepted."

        else:

            return False, "Please enter a valid project name."

    # ======================================
    # VALIDATE PROJECT DESCRIPTION
    # ======================================

    elif current_step == "project_description":

        if (
            10 <= len(user_input) <= 1000
            and any(char.isalpha() for char in user_input)
        ):

            return True, "Project description accepted."

        else:

            return False, "Please provide a more detailed project description."

    # ======================================
    # VALIDATE PROJECT TECHNOLOGIES
    # ======================================

    elif current_step == "project_technologies":

        technologies = [
            item.strip()
            for item in user_input.split(",")
            if item.strip()
        ]

        if (
            technologies
            and all(
                any(char.isalpha() for char in technology)
                for technology in technologies
            )
        ):

            return True, "Project technologies accepted."

        else:

            return False, "Please enter valid technologies separated by commas."

    # ======================================
    # VALIDATE PROFESSIONAL SUMMARY
    # ======================================

    elif current_step == "summary":

        if (
            3 <= len(user_input) <= 1000
            and any(char.isalpha() for char in user_input)
        ):

            return True, "Professional summary accepted."

        else:

            return False, "Please provide a valid professional summary."

    # ======================================
    # INVALID CONVERSATION STAGE
    # ======================================

    else:

        return False, "Invalid conversation stage."