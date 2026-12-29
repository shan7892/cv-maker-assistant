from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable
)


# Available CV templates
TEMPLATES = {

    "Professional": {
        "primary": colors.HexColor("#17365D"),
        "accent": colors.HexColor("#4472C4")
    },

    "Modern": {
        "primary": colors.HexColor("#087E8B"),
        "accent": colors.HexColor("#25A18E")
    },

    "Minimal": {
        "primary": colors.HexColor("#333333"),
        "accent": colors.HexColor("#777777")
    }

}


def create_cv_pdf(user_cv, selected_template):

    # Create temporary PDF storage
    buffer = BytesIO()

    # Select template
    theme = TEMPLATES.get(
        selected_template,
        TEMPLATES["Professional"]
    )

    # Create PDF document
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    # Get personal information
    personal_info = user_cv.get("personal_information", {})

    name = personal_info.get("name", "Your Name")

    email = personal_info.get("email", "")
    phone = personal_info.get("phone", "")
    location = personal_info.get("location", "")

    # Create styles
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CVName",
        parent=styles["Title"],
        fontSize=23,
        textColor=theme["primary"],
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="Contact",
        parent=styles["Normal"],
        fontSize=9,
        alignment=TA_CENTER,
        textColor=colors.grey,
        spaceAfter=15
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=theme["primary"],
        spaceBefore=12,
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        name="CVBody",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        spaceAfter=5
    ))

    # Store PDF content
    content = []

    # Add candidate name
    content.append(
        Paragraph(escape(str(name)), styles["CVName"])
    )

    # Add contact details
    contact_details = [
        value for value in [email, phone, location]
        if value
    ]

    if contact_details:

        contact_text = " | ".join(
            escape(str(value))
            for value in contact_details
        )

        content.append(
            Paragraph(contact_text, styles["Contact"])
        )

    content.append(
        HRFlowable(
            width="100%",
            color=theme["accent"],
            thickness=1
        )
    )

    content.append(Spacer(1, 10))

    # ==================================
    # PROFESSIONAL SUMMARY
    # ==================================

    summary = user_cv.get("professional_summary", "")

    if summary:

        content.append(
            Paragraph(
                "PROFESSIONAL SUMMARY",
                styles["SectionHeading"]
            )
        )

        content.append(
            Paragraph(
                escape(str(summary)),
                styles["CVBody"]
            )
        )

    # ==================================
    # EDUCATION
    # ==================================

    education = user_cv.get("education", [])

    if education:

        content.append(
            Paragraph("EDUCATION", styles["SectionHeading"])
        )

        for item in education:

            if isinstance(item, dict):

                qualification = item.get("qualification") or item.get("raw_input", "")

                institution = item.get("institution", "")

                graduation_year = item.get("graduation_year", "")

                content.append(
                    Paragraph(
                        f"<b>{escape(str(qualification))}</b>",
                        styles["CVBody"]
                    )
                )

                details = [
                    value for value in [institution, graduation_year]
                    if value
                ]

                if details:

                    content.append(
                        Paragraph(
                            escape(" | ".join(details)),
                            styles["CVBody"]
                        )
                    )

            else:

                content.append(
                    Paragraph(
                        escape(str(item)),
                        styles["CVBody"]
                    )
                )

    # ==================================
    # WORK EXPERIENCE
    # ==================================

    experience = user_cv.get("experience", [])

    if experience:

        content.append(
            Paragraph("WORK EXPERIENCE", styles["SectionHeading"])
        )

        for item in experience:

            if isinstance(item, dict):

                position = item.get("position", "")

                company = item.get("company", "")

                duration = item.get("duration", "")

                raw_input = item.get("raw_input", "")

                heading = " - ".join(
                    value for value in [position, company]
                    if value
                )

                if heading:

                    content.append(
                        Paragraph(
                            f"<b>{escape(heading)}</b>",
                            styles["CVBody"]
                        )
                    )

                if duration:

                    content.append(
                        Paragraph(
                            escape(str(duration)),
                            styles["CVBody"]
                        )
                    )

                responsibilities = item.get("responsibilities", [])

                if responsibilities:

                    for responsibility in responsibilities:

                        content.append(
                            Paragraph(
                                "- " + escape(str(responsibility)),
                                styles["CVBody"]
                            )
                        )

                elif raw_input and not heading:

                    content.append(
                        Paragraph(
                            escape(str(raw_input)),
                            styles["CVBody"]
                        )
                    )

            else:

                content.append(
                    Paragraph(
                        escape(str(item)),
                        styles["CVBody"]
                    )
                )

    # ==================================
    # TECHNICAL SKILLS
    # ==================================

    skills = user_cv.get("skills", [])

    if skills:

        content.append(
            Paragraph("TECHNICAL SKILLS", styles["SectionHeading"])
        )

        for skill in skills:

            content.append(
                Paragraph(
                    "- " + escape(str(skill)),
                    styles["CVBody"]
                )
            )

    # ==================================
    # PROJECTS
    # ==================================

    projects = user_cv.get("projects", [])

    if projects:

        content.append(
            Paragraph("PROJECTS", styles["SectionHeading"])
        )

        for item in projects:

            if isinstance(item, dict):

                project_name = item.get("name") or item.get("raw_input", "")

                description = item.get("description", "")

                technologies = item.get("technologies", [])

                content.append(
                    Paragraph(
                        f"<b>{escape(str(project_name))}</b>",
                        styles["CVBody"]
                    )
                )

                if description:

                    content.append(
                        Paragraph(
                            escape(str(description)),
                            styles["CVBody"]
                        )
                    )

                if technologies:

                    technology_text = ", ".join(technologies)

                    content.append(
                        Paragraph(
                            "Technologies: " + escape(technology_text),
                            styles["CVBody"]
                        )
                    )

            else:

                content.append(
                    Paragraph(
                        escape(str(item)),
                        styles["CVBody"]
                    )
                )

    # ==================================
    # CERTIFICATIONS
    # ==================================

    certifications = user_cv.get("certifications", [])

    if certifications:

        content.append(
            Paragraph("CERTIFICATIONS", styles["SectionHeading"])
        )

        for certification in certifications:

            content.append(
                Paragraph(
                    "- " + escape(str(certification)),
                    styles["CVBody"]
                )
            )

    # Generate PDF
    document.build(content)

    return buffer.getvalue()