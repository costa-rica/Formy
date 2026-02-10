# Formy — Build TODO

## Phase 1: Project Setup

- [x] Create virtual environment: `python -m venv venv`
- [x] Create `requirements.txt` with all dependencies:
  - `fastapi`, `uvicorn[standard]`
  - `jinja2`, `python-multipart`
  - `sqlmodel` (includes SQLAlchemy)
  - `python-dotenv`
  - `loguru`
  - `python-jose[cryptography]` (JWT)
  - `passlib[bcrypt]` (password hashing)
  - `itsdangerous` (signed session cookies)
  - `aiofiles` (async file I/O for audio uploads)
- [x] Install dependencies into venv: `venv/bin/pip install -r requirements.txt`
- [x] Create directory structure:
  - `src/app/`
  - `src/app/routes/`
  - `src/app/models/`
  - `src/app/utilities/`
  - `src/app/templates/`
  - `src/app/static/`
- [x] Create `.env.example` with all env variables documented (values blank for secrets)
- [x] Add `URL_BASE_WEBSITE` to `.env` and `.env.example` (base URL of the app, used in email links)

---

## Phase 2: Core Infrastructure

- [x] Create `src/app/utilities/config.py` — load and validate all env vars at startup; fatal error (exit non-zero) if required vars are missing or invalid
- [x] Create `src/app/utilities/logging_setup.py` — configure Loguru per `LOGGING_PYTHON_V05.md`:
  - Development: terminal only, DEBUG level
  - Testing: terminal + file, INFO level, rotation
  - Production: file only, INFO level, rotation
  - Enable `backtrace=True`, `diagnose=True`, `enqueue=True` (testing/production)
  - Install `sys.excepthook` for uncaught exceptions
  - Flush logs before exit
- [x] Create `src/app/utilities/error_handlers.py` — standard JSON error response helper per `ERROR_REQUIREMENTS.md`; include common error codes (`VALIDATION_ERROR`, `AUTH_FAILED`, `FORBIDDEN`, `NOT_FOUND`, `CONFLICT`, `INTERNAL_ERROR`)
- [x] Create `src/app/main.py` — FastAPI app entry point:
  - Initialize logging and config on startup (lifespan)
  - Mount static files (`/static`)
  - Mount Jinja2 templates
  - Register all routers
  - Register global exception handlers

---

## Phase 3: Database Models

- [x] Create `src/app/models/database.py` — SQLite engine and session dependency (SQLModel)
- [x] Create `src/app/models/user.py` — `Users` table:
  - `id`, `username`, `password` (hashed), `email`, `is_admin`, `email_verified`, `created_at`, `updated_at`
- [x] Create `src/app/models/surveyed_person.py` — `SurveyedPerson` table:
  - `id`, `name` (optional), `email` (optional), `phone` (optional), `created_at`, `updated_at`
- [x] Create `src/app/models/question.py` — `Questions` table:
  - `id`, `question`, `is_active`, `type` (yes/no / text / multiple choice), `allows_for_audio` (default `true`), `options` (JSON column, multiple choice only), `created_at`, `updated_at`
- [x] Create `src/app/models/response.py` — `Responses` table:
  - `id`, `response`, `audio_file_path_and_filename`, `summary`, `created_at`, `updated_at`
- [x] Create `src/app/models/junction.py` — `ContractSurveyedPersonQuestionsResponses` table:
  - `id`, `surveyed_person_id` (FK → SurveyedPerson), `question_id` (FK → Questions), `response_id` (FK → Responses), `created_at`, `updated_at`
- [x] Wire up `create_all` in app startup to initialize all tables on first run

---

## Phase 4: Authentication

- [x] Create `src/app/utilities/auth.py`:
  - Password hashing and verification (bcrypt via passlib)
  - JWT creation and decoding (python-jose) — 30-min expiry, contains `userId` and `email`
  - Signed session cookie helpers (itsdangerous)
  - Auth dependency for protected routes (reads session cookie, returns current user)
  - Admin-only dependency (checks `is_admin` flag)
- [x] Create `src/app/utilities/email.py` — Gmail SMTP email sender:
  - Send verification email with link: `{URL_BASE_WEBSITE}/verify?token={jwt_token}`
  - Use `GMAIL_SMTP_USER`, `GMAIL_SMTP_APP_PASSWORD`, `GMAIL_SMTP_HOST`, `GMAIL_SMTP_PORT`
- [x] Create `src/app/routes/auth.py`:
  - `GET /login` — render login page
  - `POST /login` — validate credentials, check `email_verified`, set session cookie, redirect
  - `GET /register` — render registration page
  - `POST /register` — check `EMAIL_ADMIN_USER` whitelist, create user (`email_verified=false`), send verification email
  - `GET /verify` — decode JWT token, set `email_verified=true`, redirect to login
  - `POST /logout` — clear session cookie, redirect to login
- [x] Create `src/app/templates/login.html`
- [x] Create `src/app/templates/register.html`

---

## Phase 5: Admin — Questions Management

- [ ] Create `src/app/routes/admin.py` — admin routes (all protected by admin-only dependency):
  - `GET /admin` — redirect to `/admin/questions`
  - `GET /admin/questions` — render questions page with all questions
  - `POST /admin/questions` — create new question
  - `PUT /admin/questions/{id}` — update question (question text, type, active status, options)
  - `DELETE /admin/questions/{id}` — delete question
- [ ] Create `src/app/templates/admin/questions.html`:
  - Top nav with links to "Questions" and "Responses" pages
  - Collapsible section: questions table with columns (ID, Question, Type, Active)
  - Client-side search bar filtering the questions table
  - Client-side column sorting on all table columns
  - Inline edit/delete actions per row
  - Collapsible section: new question form (Question, Type, Active toggle, Options field shown only for multiple choice)

---

## Phase 6: Admin — Responses View

- [ ] Add responses routes to `src/app/routes/admin.py`:
  - `GET /admin/responses` — query all surveyed people with response counts via junction table
- [ ] Create `src/app/templates/admin/responses.html`:
  - Top nav with links to "Questions" and "Responses" pages
  - Table grouped by surveyed person: columns (ID, Name, Email, Phone, Questions count, Updated At)
  - "Questions" count cell is clickable — opens a modal
  - Modal: shows all question/response pairs for that surveyed person (mirroring questionnaire layout); audio responses include an inline `<audio>` player
  - Modal header shows the Updated At timestamp
- [ ] Add a route to serve audio files (or mount audio directory as static) so the admin modal can play back recordings

---

## Phase 7: Questionnaire Page

- [ ] Create `src/app/utilities/audio.py`:
  - Build daily subdirectory path: `{AUDIO_FILES_PATH}/YYYYMMDD/`
  - Create subdirectory if it does not exist
  - Build filename: `SurveyedPerson_{id:04d}_Question_{qid:03d}_YYYYMMDD_HHMMSS.mp3`
  - Save uploaded audio file and return full path + filename
- [ ] Create `src/app/routes/questionnaire.py`:
  - `GET /` — render questionnaire form with all active questions
  - `POST /submit` — process form submission:
    - Create `SurveyedPerson` record (name, email, phone from form)
    - For each answered question (skip blank / whitespace-only responses):
      - Create `Responses` record
      - If audio file provided, save via `audio.py`, store path in `audio_file_path_and_filename`
      - Create `ContractSurveyedPersonQuestionsResponses` record linking surveyed person, question, and response
    - Redirect to a thank-you / confirmation page
- [ ] Create `src/app/templates/questionnaire.html`:
  - SurveyedPerson info fields at the top (name, email, phone — all optional)
  - Render each active question with the appropriate input (yes/no radio, text textarea, multiple choice radio/checkboxes)
  - For questions where `allows_for_audio=true`, show an in-browser audio recorder per question:
    - Record button, stop button, playback, and hidden file input for upload
    - Implemented with the Web MediaRecorder API (JavaScript)
  - Submit button
- [ ] Create `src/app/templates/thank_you.html` — confirmation page after submission

---

## Phase 8: Base Templates & Static Assets

- [ ] Create `src/app/templates/base.html` — shared layout (HTML skeleton, nav, CSS/JS includes)
- [ ] Add CSS (either a local stylesheet in `src/app/static/` or a CDN link such as Bootstrap or Tailwind) for consistent styling across all pages
- [ ] Ensure all templates extend `base.html`

---

## Phase 9: README

- [ ] Write `README.md` at project root per `docs/requirements/README-format.md`:
  - Project Overview
  - Setup (venv creation, pip install)
  - Usage (how to run with uvicorn)
  - Project Structure (tree)
  - .env variables
  - References to docs files
