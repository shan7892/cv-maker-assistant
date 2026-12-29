import streamlit as st

from ai.ai_client import improve_cv_text


# ==========================================
# 1. INITIALIZE AI REVIEW STORAGE
# ==========================================

def initialize_ai_review():

    if "ai_suggestions" not in st.session_state:

        st.session_state.ai_suggestions = {}

    if "ai_editor_versions" not in st.session_state:

        st.session_state.ai_editor_versions = {}


# ==========================================
# 2. DISPLAY AI IMPROVEMENT FOR ONE SECTION
# ==========================================

def render_ai_review(
    field_id,
    title,
    original_text,
    section,
    context=None,
    update_function=None
):

    if not original_text or not original_text.strip():

        return

    suggestions = st.session_state.ai_suggestions

    versions = st.session_state.ai_editor_versions

    st.markdown(f"### {title}")

    # --------------------------------------
    # GENERATE AI SUGGESTION
    # --------------------------------------

    if field_id not in suggestions:

        if st.button(
            f"✨ Improve {title} with AI",
            key=f"improve_{field_id}"
        ):

            try:

                with st.spinner("AI is improving your content..."):

                    suggestion = improve_cv_text(
                        original_text,
                        section,
                        context=context
                    )

                if not suggestion:

                    st.error("AI returned an empty suggestion.")

                    return

                suggestions[field_id] = suggestion

                st.rerun()

            except (RuntimeError, ValueError) as error:

                st.error(f"AI improvement failed: {error}")

        return

    # --------------------------------------
    # DISPLAY ORIGINAL CONTENT
    # --------------------------------------

    st.write("**Original Information:**")

    st.info(original_text)

    # --------------------------------------
    # DISPLAY EDITABLE AI SUGGESTION
    # --------------------------------------

    version = versions.get(field_id, 0)

    editor_key = f"ai_editor_{field_id}_{version}"

    st.write("**AI-Improved Information:**")

    edited_text = st.text_area(
        "Review and edit the AI suggestion before applying:",
        value=suggestions[field_id],
        key=editor_key,
        height=130
    )

    col1, col2 = st.columns(2)

    # --------------------------------------
    # APPLY AI IMPROVEMENT
    # --------------------------------------

    with col1:

        if st.button(
            "✅ Apply Improvement",
            key=f"apply_{field_id}_{version}"
        ):

            approved_text = edited_text.strip()

            if not approved_text:

                st.warning("The content cannot be empty.")

            else:

                # Update original CV information
                update_function(approved_text)

                # Remove previous suggestion
                suggestions.pop(field_id, None)

                # Create a fresh editor key next time
                versions[field_id] = version + 1

                # Clear previously generated PDF
                if "generated_cv_pdf" in st.session_state:

                    st.session_state.generated_cv_pdf = None

                st.success("AI improvement applied successfully!")

                st.rerun()

    # --------------------------------------
    # KEEP ORIGINAL CONTENT
    # --------------------------------------

    with col2:

        if st.button(
            "Keep Original",
            key=f"reject_{field_id}_{version}"
        ):

            suggestions.pop(field_id, None)

            versions[field_id] = version + 1

            st.info("Original information has been retained.")

            st.rerun()



# ==========================================
# 3. MAIN CV IMPROVEMENT INTERFACE
# ==========================================

def render_cv_improvements(user_cv):

    cv_context = []

    # ======================================
    # EDUCATION CONTEXT
    # ======================================

    education = user_cv.get("education", [])

    for item in education:

        if not isinstance(item, dict):
            continue

        qualification = item.get("qualification", "")
        institution = item.get("institution", "")
        graduation_year = item.get("graduation_year", "")

        cv_context.append(
            f"Education: {qualification} from {institution}, "
            f"graduated in {graduation_year}"
        )

    # ======================================
    # SKILLS CONTEXT
    # ======================================

    skills = user_cv.get("skills", [])

    if isinstance(skills, list):
        cv_context.append(f"Skills: {', '.join(str(skill) for skill in skills)}")
    else:
        cv_context.append(f"Skills: {skills}")

         # ======================================
         # EXPERIENCE CONTEXT
         # ======================================

    experiences = user_cv.get("experience", [])

    for item in experiences:

        if not isinstance(item, dict):
            continue

        company = item.get("company", "")
        position = item.get("position", "")
        duration = item.get("duration", "")
        responsibilities = item.get("responsibilities", [])

        if isinstance(responsibilities, list):

            responsibilities_text = "\n".join(
                str(responsibility)
                for responsibility in responsibilities
            )

        else:

            responsibilities_text = str(responsibilities or "")

        cv_context.append(
            f"Experience at {company} as {position} "
            f"for {duration}. Responsibilities: {responsibilities_text}"
        )
         # ======================================
         # PROJECT CONTEXT
         # ======================================

    projects = user_cv.get("projects", [])

    for item in projects:

        if not isinstance(item, dict):
            continue

        project_name = item.get("name", "")
        project_description = item.get("description", "")
        project_technologies = item.get("technologies", [])

        if isinstance(project_technologies, list):

            technologies_text = ", ".join(
                str(technology) for technology in project_technologies
            )

        else:

            technologies_text = str(project_technologies or "")

        cv_context.append(
            f"Project: {project_name}. "
            f"Description: {project_description}. "
            f"Technologies: {technologies_text}"
        )
    # ======================================
    # INITIALIZE AI REVIEW
    # ======================================
    initialize_ai_review()

    st.subheader("🤖 AI-Powered CV Improvement")

    st.write(
        "Review your CV sections and use AI to improve "
        "their professional presentation."
    )

    # ======================================
    # PROFESSIONAL SUMMARY
    # ======================================

    st.divider()

    summary = user_cv.get("professional_summary", "")

    if summary:

        render_ai_review(
            field_id="summary",
            title="Professional Summary",
            original_text=summary,
            section="professional summary",
            context=cv_context,
            update_function=lambda text: user_cv.update({
                "professional_summary": text
            })
        )

    # ======================================
    # WORK EXPERIENCE
    # ======================================

    st.divider()

    st.markdown("## 💼 Work Experience")


    # Display individual work experiences

    valid_experiences = [
        item for item in experiences
        if isinstance(item, dict)
    ]

    if not valid_experiences:

        st.info("No work experience information available.")

    else:

        for index, experience_item in enumerate(experiences):

            if not isinstance(experience_item, dict):
                continue

            responsibilities = experience_item.get("responsibilities", [])

            if isinstance(responsibilities, list):

                original_text = "\n".join(
                    str(responsibility)
                    for responsibility in responsibilities
                )

            else:

                original_text = str(responsibilities or "")

            if not original_text.strip():
                continue

            company = experience_item.get("company", "")
            position = experience_item.get("position", "")

            heading = f"Experience {index + 1}"

            if position:
                heading += f" - {position}"

            if company:
                heading += f" at {company}"

            def update_responsibilities(text, record=experience_item):

                record["responsibilities"] = [text]

            render_ai_review(
                field_id=f"experience_{index}",
                title=heading,
                original_text=original_text,
                section="work experience responsibilities",
                update_function=update_responsibilities
            )

    # ======================================
    # PROJECT DESCRIPTIONS
    # ======================================

    st.divider()

    st.markdown("## 🚀 Project Descriptions")


    # Display individual projects

    valid_projects = [
        item for item in projects
        if isinstance(item, dict)
    ]

    if not valid_projects:

        st.info("No project information available.")

    else:

        for index, project in enumerate(projects):

            if not isinstance(project, dict):
                continue

            original_description = project.get("description", "")

            if not isinstance(original_description, str):
                continue

            if not original_description.strip():
                continue

            project_name = project.get(
                "name",
                f"Project {index + 1}"
            )

            def update_project_description(text, record=project):

                record["description"] = text

            render_ai_review(
                field_id=f"project_{index}",
                title=project_name,
                original_text=original_description,
                section="project description",
                context=None,
                update_function=update_project_description
            )
