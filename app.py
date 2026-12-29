import streamlit as st
import random

from chatbot.validation import validate_answer
from chatbot.cv_data import create_empty_cv

from chatbot.conversation import (
    get_question,
    get_next_step,
    save_answer
)

from cv_generator.generator import create_cv_pdf

from ai.cv_improver import render_cv_improvements
from ai.cv_checker import render_cv_quality_checker


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="CV Maker Assistant",
    page_icon="📄",
    layout="wide"
)


# ==========================================
# 2. LOAD CUSTOM CSS
# ==========================================

def load_css():

    # Load global application and CAPTCHA styling
    with open("style.css", encoding="utf-8") as file:

        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )

    # Load chatbot-specific styling
    with open("chatbot/chatbot_style.css", encoding="utf-8") as file:

        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


load_css()

# ==========================================
# 3. GENERATE CAPTCHA
# ==========================================

def generate_captcha():

    num1 = random.randint(10, 20)
    num2 = random.randint(1, 9)

    st.session_state.captcha_num1 = num1
    st.session_state.captcha_num2 = num2

    st.session_state.captcha_answer = num1 - num2


# ==========================================
# 4. INITIALIZE CAPTCHA
# ==========================================

if "captcha_verified" not in st.session_state:

    st.session_state.captcha_verified = False


# Regenerate CAPTCHA when upgrading from the old version

if st.session_state.get("captcha_version") != 2:

    generate_captcha()

    st.session_state.captcha_version = 2


# ==========================================
# 5. CAPTCHA VERIFICATION
# ==========================================

if not st.session_state.captcha_verified:

    with st.container(key="captcha_card"):

        left_panel, right_panel = st.columns(
            [1, 1],
            gap="small"
        )


        # ==========================================
        # LEFT PANEL
        # ==========================================

        with left_panel:

            with st.container(key="left_panel"):

                # BRAND NAME

                st.html("""
                    <div class="brand-name">
                        CV Maker Assistant
                    </div>
                """)


                # VERSION INFORMATION

                st.caption("VERSION 1.0 • SECURE ACCESS")


                # SECURITY STATUS

                st.html("""
                    <div class="shield-status">

                        <span class="shield-icon">🛡️</span>

                        <div class="shield-details">
                            <strong>Automated Bot Shield</strong>
                            <small>Protection is active</small>
                        </div>

                        <span class="active-badge">ACTIVE</span>

                    </div>
                """)


                # MAIN HEADING

                st.html("""
                    <div class="left-heading">

                        <h1>Quick Human Check</h1>

                        <p>
                            Before we help you build your professional
                            CV, we just need to make sure you're human.
                        </p>

                    </div>
                """)


                # INSTRUCTIONS

                st.html("""
                    <div class="instructions">

                        <h4>HOW IT WORKS</h4>

                        <div class="instruction-item">
                            <span>01</span>
                            <p>Read the mathematical challenge.</p>
                        </div>

                        <div class="instruction-item">
                            <span>02</span>
                            <p>Enter your calculated answer.</p>
                        </div>

                        <div class="instruction-item">
                            <span>03</span>
                            <p>Verify to access your CV maker.</p>
                        </div>

                    </div>
                """)


        # ==========================================
        # RIGHT PANEL
        # ==========================================

        with right_panel:

            with st.container(key="right_panel"):

                # VERIFICATION HEADING

                st.html("""
                    <div class="verification-heading">

                        <div class="step-label">
                            STEP 1 OF 1
                        </div>

                        <h2>Human Verification</h2>

                        <p>
                            Complete the challenge below to continue.
                        </p>

                    </div>
                """)


                # CHALLENGE LABEL

                st.html("""
                    <div class="challenge-label">
                        SOLVE THIS CHALLENGE
                    </div>
                """)


                # MATHEMATICAL CHALLENGE

                st.html(f"""
                    <div class="challenge-box">

                        <div class="number-box">
                            {st.session_state.captcha_num1}
                        </div>

                        <div class="math-operator">−</div>

                        <div class="number-box">
                            {st.session_state.captcha_num2}
                        </div>

                        <div class="math-operator">=</div>

                        <div class="question-box">?</div>

                    </div>
                """)


                # ==========================================
                # NEW CAPTCHA BUTTON
                # ==========================================

                if st.button(
                    "↻ New Problem",
                    key="new_captcha",
                    use_container_width=True
                ):

                    st.session_state.captcha_input = ""

                    generate_captcha()

                    st.rerun()


                # ==========================================
                # ANSWER INPUT
                # ==========================================

                st.html("""
                    <div class="answer-label">
                        YOUR ANSWER
                    </div>
                """)

                captcha_input = st.text_input(
                    "Enter your answer",
                    key="captcha_input",
                    placeholder="Type your answer here..."
                )


                # ==========================================
                # VERIFY CAPTCHA
                # ==========================================

                if st.button(
                    "Verify & Continue →",
                    key="verify_captcha",
                    use_container_width=True,
                    type="primary"
                ):

                    if captcha_input.strip() == str(
                        st.session_state.captcha_answer
                    ):

                        st.session_state.captcha_verified = True

                        st.success("Verification successful!")

                        st.rerun()

                    else:

                        st.error(
                            "Incorrect answer. Please try again."
                        )


                # ==========================================
                # SECURITY MESSAGE
                # ==========================================

                st.html("""
                    <div class="secure-message">
                        🔒 Your session is protected
                    </div>
                """)


    # Stop application execution until CAPTCHA is verified

    st.stop()
# ==========================================
# 2. INITIALIZE TEMPORARY CV INFORMATION
# ==========================================

if "user_cv" not in st.session_state:

    st.session_state.user_cv = create_empty_cv()


# ==========================================
# 3. INITIALIZE CONVERSATION STAGE
# ==========================================

if "conversation_step" not in st.session_state:

    st.session_state.conversation_step = "start"


# ==========================================
# 4. INITIALIZE TEMPLATE SELECTION
# ==========================================

if "selected_template" not in st.session_state:

    st.session_state.selected_template = None


if "template_widget_version" not in st.session_state:

    st.session_state.template_widget_version = 0


# Initialize application navigation
if "current_section" not in st.session_state:

    st.session_state.current_section = "CV Builder"


# ==========================================
# 5. INITIALIZE GENERATED PDF STORAGE
# ==========================================

if "generated_cv_pdf" not in st.session_state:

    st.session_state.generated_cv_pdf = None


# ==========================================
# 6. INITIALIZE AI SUGGESTIONS
# ==========================================

if "ai_suggestions" not in st.session_state:

    st.session_state.ai_suggestions = {}


if "ai_editor_versions" not in st.session_state:

    st.session_state.ai_editor_versions = {}


# ==========================================
# 7. INITIALIZE CV QUALITY CHECKER
# ==========================================

if "cv_quality_report" not in st.session_state:

    st.session_state.cv_quality_report = None


if "cv_quality_consent_version" not in st.session_state:

    st.session_state.cv_quality_consent_version = 0


# ==========================================
# 8. INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": get_question("start")
        }
    ]

# ==========================================
# APPLICATION NAVIGATION
# ==========================================

cv_completed = (
    st.session_state.conversation_step == "complete"
)

with st.container(key="app_navigation"):

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button(
            "✦ CV Builder",
            key="nav_cv_builder",
            use_container_width=True
        ):
            st.session_state.current_section = "CV Builder"

    with col2:
        if st.button(
            "✧ AI Review",
            key="nav_ai_review",
            use_container_width=True,
            disabled=not cv_completed
        ):
            st.session_state.current_section = "AI Review"

    with col3:
        if st.button(
            "▦ Templates",
            key="nav_templates",
            use_container_width=True,
            disabled=not cv_completed
        ):
            st.session_state.current_section = "Templates"

    with col4:
        if st.button(
            "⇩ Export",
            key="nav_export",
            use_container_width=True,
            disabled=not cv_completed
        ):
            st.session_state.current_section = "Export"

# ==========================================
# CHATBOT HEADER
# ==========================================

st.html("""
    <div class="chatbot-header">

        <div class="chatbot-brand">

            <div class="chatbot-brand-icon">
                ✦
            </div>

            <div class="chatbot-brand-details">

                <h2>CV Maker Assistant</h2>

                <p>Your personal AI-powered CV builder</p>

            </div>

        </div>

        <div class="chatbot-status">

            <span class="status-indicator"></span>

            <span>AI ASSISTANT ONLINE</span>

        </div>

    </div>
""")

# ==========================================
# SCREEN 1: CV BUILDER
# ==========================================

if st.session_state.current_section == "CV Builder":

    # ==========================================
    # 10. DISPLAY PREVIOUS CONVERSATION
    # ==========================================

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.write(message["content"])


    # ==========================================
    # 11. RECEIVE USER INPUT
    # ==========================================

    user_input = st.chat_input(
        "Type your message here...",
        disabled=(
            st.session_state.conversation_step == "complete"
        )
    )


    # ==========================================
    # 12. PROCESS USER MESSAGE
    # ==========================================

    if user_input:

        # Save user's message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # Get current conversation stage
        current_step = st.session_state.conversation_step

        # Validate user's answer
        is_valid, feedback = validate_answer(
            current_step,
            user_input
        )

        # --------------------------------------
        # IF ANSWER IS VALID
        # --------------------------------------

        if is_valid:

            # Save information except initial CV request
            if current_step != "start":

                save_answer(
                    st.session_state.user_cv,
                    current_step,
                    user_input
                )

            # Determine the next conversation stage
            next_step = get_next_step(
                current_step,
                user_input
            )

            # Update conversation stage
            st.session_state.conversation_step = next_step

            # Clear previously generated PDF
            st.session_state.generated_cv_pdf = None

            # Generate chatbot response
            response = (
                feedback
                + "\n\n"
                + get_question(next_step)
            )

        # --------------------------------------
        # IF ANSWER IS INVALID
        # --------------------------------------

        else:

            # Keep current conversation stage
            response = (
                feedback
                + "\n\n"
                + get_question(current_step)
            )

        # Save chatbot response
        st.session_state.messages.append({
            "role": "assistant",
            "content": response
        })

        # Display user message
        with st.chat_message("user"):

            st.write(user_input)

        # Display chatbot response
        with st.chat_message("assistant"):

            st.write(response)

        # Refresh navigation when CV collection is completed
        if st.session_state.conversation_step == "complete":
            st.rerun()


# ==========================================
# SCREEN 2: AI REVIEW
# ==========================================

elif st.session_state.current_section == "AI Review":

    st.header("🤖 AI-Powered CV Review")

    st.write(
        "Review your CV for potential improvements and "
        "get suggestions to strengthen its content."
    )

    st.divider()

    render_cv_quality_checker(
        st.session_state.user_cv
    )

    st.divider()

    render_cv_improvements(
        st.session_state.user_cv
    )


# ==========================================
# SCREEN 3: TEMPLATE SELECTION
# ==========================================

elif st.session_state.current_section == "Templates":

    st.header("🎨 Choose Your CV Template")

    st.write(
        "Select the design you want to use for your CV."
    )

    templates = {

        "Professional": "A clean and traditional CV design.",

        "Modern": "A contemporary design for technology professionals.",

        "Minimal": "A simple and clean CV design."

    }

    # Generate a unique widget key
    template_radio_key = (
        f"cv_template_radio_"
        f"{st.session_state.template_widget_version}"
    )

    # Display available templates
    selected_template = st.radio(
        "Select your preferred design:",
        options=list(templates.keys()),
        key=template_radio_key
    )

    # Display template description
    st.caption(
        templates[selected_template]
    )

    # Clear previous PDF if the selected template changes
    if selected_template != st.session_state.selected_template:

        st.session_state.generated_cv_pdf = None

    # Confirm template selection
    if st.button(
        "✅ Confirm Template",
        key="confirm_template"
    ):

        st.session_state.selected_template = selected_template

        st.session_state.generated_cv_pdf = None

        st.success(
            f"{selected_template} template selected successfully."
        )


# ==========================================
# SCREEN 4: EXPORT CV
# ==========================================

elif st.session_state.current_section == "Export":

    st.header("⇩ Export Your CV")

    if st.session_state.selected_template is None:

        st.warning(
            "Please select and confirm a CV template before exporting."
        )

        if st.button(
            "Go to Templates",
            key="go_to_templates"
        ):

            st.session_state.current_section = "Templates"
            st.rerun()

    else:

        st.write(
            f"Selected template: **{st.session_state.selected_template}**"
        )

        if st.session_state.generated_cv_pdf is None:

            if st.button(
                "Generate PDF",
                key="generate_cv_pdf"
            ):

                try:

                    st.session_state.generated_cv_pdf = create_cv_pdf(
                        st.session_state.user_cv,
                        st.session_state.selected_template
                    )

                    st.success(
                        "Your CV has been generated successfully!"
                    )

                except Exception as error:

                    st.error(
                        f"CV generation failed: {error}"
                    )

        if st.session_state.generated_cv_pdf is not None:

            st.success(
                "Your CV is ready to download!"
            )

            st.download_button(
                label="📄 Download Your CV",
                data=st.session_state.generated_cv_pdf,
                file_name="My_CV.pdf",
                mime="application/pdf",
                key="download_cv_button"
            )


# ==========================================
# 16. DISPLAY CV INFORMATION IN SIDEBAR
# ==========================================

st.sidebar.subheader("📋 Your CV Information")

st.sidebar.json(
    st.session_state.user_cv
)


# ==========================================
# 17. DISPLAY CURRENT CONVERSATION STAGE
# ==========================================

st.sidebar.divider()

st.sidebar.write(
    "Current Stage:",
    st.session_state.conversation_step
)


# Display selected template
st.sidebar.write(
    "Selected Template:",
    st.session_state.selected_template or "Not selected"
)


# ==========================================
# 18. DISPLAY AI REVIEW STATUS
# ==========================================

st.sidebar.divider()

st.sidebar.subheader("🤖 AI Review Status")

if st.session_state.ai_suggestions:

    st.sidebar.info(
        f"{len(st.session_state.ai_suggestions)} "
        "AI suggestion(s) awaiting review."
    )

else:

    st.sidebar.success(
        "No pending AI suggestions."
    )


# Display quality report status
if st.session_state.cv_quality_report is not None:

    st.sidebar.success(
        "CV quality analysis completed."
    )

else:

    st.sidebar.write(
        "CV quality analysis: Not completed."
    )


# ==========================================
# 19. RESTART CONVERSATION
# ==========================================

st.sidebar.divider()

if st.sidebar.button("🔄 Start New CV"):

    # Create a fresh CV profile
    st.session_state.user_cv = create_empty_cv()

    # Reset conversation stage
    st.session_state.conversation_step = "start"

    st.session_state.current_section = "CV Builder"

    # Reset selected template
    st.session_state.selected_template = None

    # Reset template widget using a new key
    st.session_state.template_widget_version += 1

    # Clear generated PDF
    st.session_state.generated_cv_pdf = None

    # Clear AI suggestions
    st.session_state.ai_suggestions = {}

    # Clear AI editor versions
    st.session_state.ai_editor_versions = {}

    # Clear previous quality report
    st.session_state.cv_quality_report = None

    # Require fresh quality-check consent
    st.session_state.cv_quality_consent_version += 1

    # Remove previous AI text editor widget states
    for key in list(st.session_state.keys()):

        if key.startswith("ai_editor_"):

            del st.session_state[key]

    # Reset conversation history
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": get_question("start")
        }
    ]

    # Refresh application
    st.rerun()