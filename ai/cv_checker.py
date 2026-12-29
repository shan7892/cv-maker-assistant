import json
import re

import streamlit as st

from ai.ai_client import chat_with_llm


def prepare_cv_data(user_cv):
    """
    Prepare CV data for AI analysis.

    Personal contact information is excluded for privacy.
    """

    return {
        "professional_summary": user_cv.get("professional_summary", ""),
        "education": user_cv.get("education", []),
        "experience": user_cv.get("experience", []),
        "skills": user_cv.get("skills", []),
        "projects": user_cv.get("projects", []),
        "certifications": user_cv.get("certifications", []),
    }


def extract_json_response(response_text):
    """Extract JSON from the AI response."""

    if not response_text:
        raise ValueError("The AI returned an empty response.")

    cleaned_text = response_text.strip()

    # Remove Markdown code fences if the model includes them.
    cleaned_text = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        cleaned_text,
        flags=re.IGNORECASE,
    ).strip()

    try:
        return json.loads(cleaned_text)
    except json.JSONDecodeError:
        pass

    # Try finding a JSON object inside the response.
    decoder = json.JSONDecoder()
    start = cleaned_text.find("{")

    if start == -1:
        raise ValueError("The AI response did not contain valid JSON.")

    try:
        result, _ = decoder.raw_decode(cleaned_text[start:])
        return result
    except json.JSONDecodeError as error:
        raise ValueError(
            "Could not understand the AI review response."
        ) from error


def build_follow_up_targets(user_cv):
    """
    Build a list of CV fields that can safely receive follow-up answers.

    The AI can only ask questions about these allowed targets.
    """

    targets = {}

    def add_target(target_id, section, field, label, index=None):
        targets[target_id] = {
            "section": section,
            "field": field,
            "label": label,
            "index": index,
        }

    # Professional summary
    summary = user_cv.get("professional_summary", "")

    if not str(summary).strip():
        add_target(
            "professional_summary",
            "summary",
            "professional_summary",
            "Professional Summary",
        )

    # Education
    for index, record in enumerate(user_cv.get("education", [])):
        if not isinstance(record, dict):
            continue

        for field, label in [
            ("qualification", "Degree or Qualification"),
            ("institution", "Institution"),
            ("graduation_year", "Graduation Year"),
        ]:
            if not str(record.get(field, "")).strip():
                target_id = f"education.{index}.{field}"

                add_target(
                    target_id,
                    "education",
                    field,
                    f"Education {index + 1}: {label}",
                    index,
                )

    # Work experience
    for index, record in enumerate(user_cv.get("experience", [])):
        if not isinstance(record, dict):
            continue

        for field, label in [
            ("company", "Company"),
            ("position", "Position"),
            ("duration", "Duration"),
        ]:
            if not str(record.get(field, "")).strip():
                target_id = f"experience.{index}.{field}"

                add_target(
                    target_id,
                    "experience",
                    field,
                    f"Experience {index + 1}: {label}",
                    index,
                )

        responsibilities = record.get("responsibilities", [])

        if isinstance(responsibilities, list):
            responsibility_text = " ".join(
                str(item) for item in responsibilities
            )
        else:
            responsibility_text = str(responsibilities)

        # Allow additional details when the existing description is short.
        if len(responsibility_text.strip()) < 100:
            target_id = f"experience.{index}.responsibilities"

            add_target(
                target_id,
                "experience",
                "responsibilities",
                f"Experience {index + 1}: Responsibilities",
                index,
            )

    # Projects
    for index, record in enumerate(user_cv.get("projects", [])):
        if not isinstance(record, dict):
            continue

        if not str(record.get("name", "")).strip():
            add_target(
                f"projects.{index}.name",
                "projects",
                "name",
                f"Project {index + 1}: Name",
                index,
            )

        description = str(record.get("description", "")).strip()

        if not description or len(description) < 100:
            add_target(
                f"projects.{index}.description",
                "projects",
                "description",
                f"Project {index + 1}: Description",
                index,
            )

        technologies = record.get("technologies", [])

        if not technologies:
            add_target(
                f"projects.{index}.technologies",
                "projects",
                "technologies",
                f"Project {index + 1}: Technologies",
                index,
            )

    # Skills
    if not user_cv.get("skills"):
        add_target(
            "skills",
            "skills",
            "skills",
            "Technical Skills",
        )

    return targets


def normalize_follow_up_questions(questions, allowed_targets):
    """
    Keep only questions that refer to an approved CV field.
    """

    normalized = []
    used_targets = set()

    if not isinstance(questions, list):
        return normalized

    for item in questions:
        if not isinstance(item, dict):
            continue

        target_id = str(item.get("target_id", "")).strip()
        question = str(item.get("question", "")).strip()

        if not target_id or not question:
            continue

        if target_id not in allowed_targets:
            continue

        if target_id in used_targets:
            continue

        normalized.append({
            "target_id": target_id,
            "question": question,
        })

        used_targets.add(target_id)

        if len(normalized) >= 5:
            break

    return normalized


def analyze_cv(user_cv, allowed_targets):
    """
    Send CV information to the AI and receive a structured quality report.
    """

    cv_data = prepare_cv_data(user_cv)

    targets_for_ai = [
        {
            "target_id": target_id,
            "field": details["label"],
        }
        for target_id, details in allowed_targets.items()
    ]

    system_prompt = """
You are a professional CV reviewer and career advisor.

Review the candidate's CV carefully.

Your responsibilities:
1. Identify strengths in the CV.
2. Identify missing, weak, or unclear sections.
3. Provide practical recommendations.
4. Identify the most important improvements.
5. Ask useful follow-up questions when additional candidate information
   would improve the CV.

IMPORTANT RULES:

- Never invent experience, skills, qualifications, achievements, or results.
- Do not assume the candidate has performed tasks that are not mentioned.
- Do not create fake numbers or achievements.
- Keep recommendations realistic and relevant to the candidate's information.
- Do not ask for personal contact information.
- Follow-up questions must use only the target_id values supplied in the
  user message.
- Never create a new target_id.
- Do not ask a question for a field that is not in the allowed targets.
- A follow-up question should request specific information that the
  candidate can provide.
- Ask no more than five follow-up questions.

Return ONLY a valid JSON object with this exact structure:

{
    "overall_assessment": "A short overall assessment",
    "strengths": [
        "Strength 1",
        "Strength 2"
    ],
    "sections": [
        {
            "section": "Professional Summary",
            "status": "complete",
            "findings": [
                "Finding about this section"
            ],
            "recommendations": [
                "Recommendation for improvement"
            ]
        }
    ],
    "priority_improvements": [
        "Important improvement 1"
    ],
    "follow_up_questions": [
        {
            "target_id": "experience.0.responsibilities",
            "question": "Can you describe the specific development tasks you performed?"
        }
    ]
}

Allowed section statuses:
- complete
- needs_improvement
- missing

If there are no useful follow-up questions, return an empty list.
"""

    user_message = f"""
Review the following CV:

{json.dumps(cv_data, indent=2, ensure_ascii=False)}

These are the only fields you are allowed to target with follow-up questions:

{json.dumps(targets_for_ai, indent=2, ensure_ascii=False)}

Return the review in the required JSON format.
"""

    response = chat_with_llm(
        user_message=user_message,
        system_prompt=system_prompt,
        max_tokens=3500,
        response_format={"type": "json_object"},
        plugins=[{"id": "response-healing"}],
        require_parameters=True,
    )

    report = extract_json_response(response)

    if not isinstance(report, dict):
        raise ValueError("The AI returned an invalid CV report.")

    # Make sure report fields have the expected types.
    if not isinstance(report.get("strengths"), list):
        report["strengths"] = []

    if not isinstance(report.get("sections"), list):
        report["sections"] = []

    if not isinstance(report.get("priority_improvements"), list):
        report["priority_improvements"] = []

    report["follow_up_questions"] = normalize_follow_up_questions(
        report.get("follow_up_questions", []),
        allowed_targets,
    )

    # Validate section statuses.
    valid_statuses = {
        "complete",
        "needs_improvement",
        "missing",
    }

    for section in report["sections"]:
        if not isinstance(section, dict):
            continue

        status = section.get("status", "needs_improvement")

        if status not in valid_statuses:
            section["status"] = "needs_improvement"

        if not isinstance(section.get("findings"), list):
            section["findings"] = []

        if not isinstance(section.get("recommendations"), list):
            section["recommendations"] = []

    if not isinstance(report.get("overall_assessment"), str):
        report["overall_assessment"] = "CV review completed."

    return report


def save_follow_up_answer(user_cv, target, answer):
    """
    Save the candidate's answer into the appropriate CV field.

    Existing facts are not overwritten accidentally.
    """

    answer = answer.strip()

    if not answer:
        return False, "Please enter an answer first."

    section = target["section"]
    field = target["field"]
    index = target["index"]

    if section == "summary":
        current = str(user_cv.get("professional_summary", "")).strip()

        if current:
            return False, "The professional summary already contains information."

        user_cv["professional_summary"] = answer
        return True, "Professional summary updated."

    if section == "education":
        records = user_cv.setdefault("education", [])

        if index is None or index >= len(records):
            return False, "The selected education record could not be found."

        record = records[index]

        if str(record.get(field, "")).strip():
            return False, "This education field already contains information."

        record[field] = answer
        return True, "Education information updated."

    if section == "experience":
        records = user_cv.setdefault("experience", [])

        if index is None or index >= len(records):
            return False, "The selected experience record could not be found."

        record = records[index]

        if field == "responsibilities":
            existing = record.get("responsibilities", [])

            if isinstance(existing, list):
                responsibilities = existing
            elif str(existing).strip():
                responsibilities = [str(existing)]
            else:
                responsibilities = []

            responsibilities.append(answer)
            record["responsibilities"] = responsibilities

            return True, "Work responsibilities updated."

        if str(record.get(field, "")).strip():
            return False, "This experience field already contains information."

        record[field] = answer
        return True, "Work experience information updated."

    if section == "projects":
        records = user_cv.setdefault("projects", [])

        if index is None or index >= len(records):
            return False, "The selected project could not be found."

        record = records[index]

        if field == "description":
            existing = str(record.get("description", "")).strip()

            if existing:
                record["description"] = f"{existing} {answer}"
            else:
                record["description"] = answer

            return True, "Project description updated."

        if field == "technologies":
            existing = record.get("technologies", [])

            if not isinstance(existing, list):
                existing = [str(existing)] if existing else []

            new_technologies = [
                item.strip()
                for item in answer.split(",")
                if item.strip()
            ]

            for technology in new_technologies:
                if technology.lower() not in [
                    item.lower() for item in existing
                ]:
                    existing.append(technology)

            record["technologies"] = existing
            return True, "Project technologies updated."

        if str(record.get(field, "")).strip():
            return False, "This project field already contains information."

        record[field] = answer
        return True, "Project information updated."

    if section == "skills":
        existing = user_cv.setdefault("skills", [])

        if not isinstance(existing, list):
            existing = [str(existing)] if existing else []

        new_skills = [
            item.strip()
            for item in answer.split(",")
            if item.strip()
        ]

        for skill in new_skills:
            if skill.lower() not in [
                item.lower() for item in existing
            ]:
                existing.append(skill)

        user_cv["skills"] = existing
        return True, "Technical skills updated."

    return False, "This CV field is not supported."


def display_quality_report(report, user_cv, allowed_targets):
    """Display the AI report and interactive follow-up questions."""

    st.subheader("CV Quality Report")

    st.info(
        report.get(
            "overall_assessment",
            "Your CV review is complete.",
        )
    )

    # Strengths
    strengths = report.get("strengths", [])

    if strengths:
        st.markdown("### Strengths")

        for strength in strengths:
            st.success(strength)

    # Section-by-section review
    sections = report.get("sections", [])

    if sections:
        st.markdown("### Section Analysis")

        for section in sections:
            if not isinstance(section, dict):
                continue

            section_name = section.get("section", "CV Section")
            status = section.get("status", "needs_improvement")

            with st.expander(
                f"{section_name} — {status.replace('_', ' ').title()}"
            ):
                findings = section.get("findings", [])
                recommendations = section.get("recommendations", [])

                if findings:
                    st.markdown("**Findings**")

                    for finding in findings:
                        st.write(f"- {finding}")

                if recommendations:
                    st.markdown("**Recommendations**")

                    for recommendation in recommendations:
                        st.write(f"- {recommendation}")

    # Priority improvements
    priorities = report.get("priority_improvements", [])

    if priorities:
        st.markdown("### Priority Improvements")

        for priority in priorities:
            st.warning(priority)

    # Actionable follow-up questions
    st.markdown("### Complete Missing Information")

    follow_up_questions = report.get("follow_up_questions", [])

    if not follow_up_questions:
        st.success(
            "The AI did not identify any additional information "
            "that needs to be collected through follow-up questions."
        )

    for number, item in enumerate(follow_up_questions, start=1):
        target_id = item["target_id"]
        question = item["question"]
        target = allowed_targets.get(target_id)

        if not target:
            continue

        with st.form(key=f"follow_up_form_{target_id}"):
            st.markdown(f"**Question {number}:** {question}")
            st.caption(f"CV field: {target['label']}")

            answer = st.text_area(
                "Your answer",
                key=f"follow_up_answer_{target_id}",
                placeholder="Enter accurate information about your experience...",
            )

            submitted = st.form_submit_button("Save Answer to My CV")

            if submitted:
                success, message = save_follow_up_answer(
                    user_cv,
                    target,
                    answer,
                )

                if success:
                    # The old review is no longer valid after a CV update.
                    st.session_state.cv_quality_report = None
                    st.session_state.cv_quality_targets = {}
                    st.session_state.generated_cv_pdf = None

                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)


def render_cv_quality_checker(user_cv):
    """
    Display the AI CV quality checker.

    The candidate must provide consent before their CV content
    is sent to the AI service.
    """

    st.markdown("---")
    st.header("AI CV Quality Checker")

    st.write(
        "Review your CV with AI, identify areas for improvement, "
        "and answer follow-up questions to complete missing information."
    )

    st.warning(
        "Your CV content will be sent to the configured AI service "
        "for analysis. Personal contact information is excluded "
        "from the analysis."
    )

    if "cv_quality_report" not in st.session_state:
        st.session_state.cv_quality_report = None

    if "cv_quality_targets" not in st.session_state:
        st.session_state.cv_quality_targets = {}

    consent_key = (
        f"cv_quality_consent_"
        f"{st.session_state.get('cv_quality_consent_version', 0)}"
    )

    consent = st.checkbox(
        "I agree to send my CV information to the AI service for analysis.",
        key=consent_key,
    )

    has_report = st.session_state.cv_quality_report is not None

    button_label = (
        "Reanalyze My CV" if has_report else "Analyze My CV"
    )

    if st.button(
        button_label,
        disabled=not consent,
        use_container_width=True,
    ):
        try:
            with st.spinner("Analyzing your CV..."):
                targets = build_follow_up_targets(user_cv)

                report = analyze_cv(
                    user_cv,
                    targets,
                )

                st.session_state.cv_quality_report = report
                st.session_state.cv_quality_targets = targets

            st.success("Your CV analysis is complete.")

        except (RuntimeError, ValueError) as error:
            st.error(f"Could not complete the CV analysis: {error}")

        except Exception as error:
            st.error(f"An unexpected error occurred: {error}")

    # Display the saved report.
    report = st.session_state.cv_quality_report

    if report is not None:
        display_quality_report(
            report,
            user_cv,
            st.session_state.cv_quality_targets,
        )