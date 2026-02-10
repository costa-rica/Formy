# Formy

Self-hosted research questionnaire app built with FastAPI and Jinja2. Admins create and manage survey questions; participants fill out the form and optionally record audio responses. All data is stored in SQLite.

## Setup

1. Create and activate the virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and fill in all values.
4. Create the directories referenced in `.env` (`PATH_PROJECT_RESOURCES`, `AUDIO_FILES_PATH`, `PATH_TO_LOGS`).

## Usage

Run the development server from the project root:
```
venv/bin/uvicorn src.app.main:app --reload --port 8000
```

- Questionnaire (public): `http://localhost:8000/`
- Admin login: `http://localhost:8000/login`
- Admin questions: `http://localhost:8000/admin/questions`
- Admin responses: `http://localhost:8000/admin/responses`

To register an admin account, the email must be in the `EMAIL_ADMIN_USER` whitelist. After registering, verify the emailed link before logging in.

## Project Structure

```
Formy/
├── src/
│   └── app/
│       ├── models/
│       │   ├── database.py          # SQLite engine and session
│       │   ├── user.py              # Users table
│       │   ├── surveyed_person.py   # SurveyedPerson table
│       │   ├── question.py          # Questions table
│       │   ├── response.py          # Responses table
│       │   └── junction.py          # Junction table (person↔question↔response)
│       ├── routes/
│       │   ├── auth.py              # login, register, verify, logout
│       │   ├── admin.py             # admin questions and responses
│       │   └── questionnaire.py     # public questionnaire form
│       ├── templates/
│       │   ├── base.html
│       │   ├── login.html
│       │   ├── register.html
│       │   ├── questionnaire.html
│       │   ├── thank_you.html
│       │   └── admin/
│       │       ├── questions.html
│       │       └── responses.html
│       ├── utilities/
│       │   ├── config.py            # env var loading and validation
│       │   ├── logging_setup.py     # Loguru configuration
│       │   ├── error_handlers.py    # standard JSON error responses
│       │   ├── auth.py              # password, JWT, session cookie helpers
│       │   ├── email.py             # Gmail SMTP sender
│       │   └── audio.py             # audio file saving
│       ├── static/
│       │   └── style.css
│       └── main.py                  # FastAPI app entry point
├── docs/
│   └── requirements/
├── requirements.txt
├── .env
├── .env.example
└── README.md
```

## .env

```
NAME_APP=Formy
RUN_ENVIRONMENT=development
URL_BASE_WEBSITE=http://localhost:8000
PATH_PROJECT_RESOURCES=
AUDIO_FILES_PATH=
EMAIL_ADMIN_USER=
SECRET_KEY=
GMAIL_SMTP_USER=
GMAIL_SMTP_APP_PASSWORD=
GMAIL_SMTP_HOST=smtp.gmail.com
GMAIL_SMTP_PORT=587
PATH_TO_LOGS=
LOG_MAX_SIZE=5
LOG_MAX_FILES=5
```

## References

- [Logging requirements](docs/requirements/LOGGING_PYTHON_V05.md)
- [Error handling requirements](docs/requirements/ERROR_REQUIREMENTS.md)
- [README format guide](docs/requirements/README-format.md)
- [Full requirements](docs/requirements/REQUIREMENTS.md)
