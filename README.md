# CV Maker Assistant

An AI-powered CV creation application built with Python and Streamlit. It helps users create professional CVs through a conversational interface, review their CV content using AI, improve descriptions, select templates, and download their CVs as PDF documents.

## Features

- **Conversational CV Builder:** Collects personal, educational, professional, and project information through a guided conversation.
- **Input Validation:** Validates user information and rejects unrelated prompts before making AI requests.
- **AI-Powered CV Review:** Reviews CV content and provides quality feedback.
- **AI Content Improvement:** Suggests improvements to professional summaries, work responsibilities, and project descriptions.
- **Multiple CV Templates:** Provides three selectable templates: Professional, Modern, and Minimal.
- **PDF Generation:** Generates downloadable CV documents.
- **CAPTCHA Verification:** Includes a CAPTCHA challenge before accessing the application.
- **Interactive Navigation:** Separate sections for CV Builder, AI Review, Templates, and Export.

## Technologies Used

- Python 3.12
- Streamlit
- OpenRouter API
- ReportLab
- Requests
- Python Dotenv
- Phonenumbers

## Project Structure

```text
cv_maker_assistant/
├── ai/
│   ├── __init__.py
│   ├── ai_client.py
│   ├── cv_checker.py
│   └── cv_improver.py
├── chatbot/
│   ├── chatbot_style.css
│   ├── conversation.py
│   ├── cv_data.py
│   └── validation.py
├── cv_generator/
│   └── generator.py
├── app.py
├── style.css
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shan7892/cv-maker-assistant.git
cd cv-maker-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

### 3. Activate the virtual environment

On Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root directory.

Add your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
```

Never publish your actual API key.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## AI Integration

The application uses the OpenRouter API to provide AI-powered CV checking and content improvement.

Users can receive feedback on their CV content and suggestions to improve its professional presentation.

## Data Storage

CV information is maintained temporarily using Streamlit session state. The application does not use a permanent database for storing CV information.

## Author

Developed as part of the Bitech Python & AI Development Internship.
