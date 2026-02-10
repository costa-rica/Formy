# Formy Requirements

## Overview

Formy is a secure, self-hosted research questionnaire app built with FastAPI and Jinja2. It lets an admin create and manage questions, while responses are stored in a SQLite database using SQLAlchemy/SQLModel. Access is restricted through authenticated login with signed cookies or JWT, and registration can be controlled via environment settings. The system links questions and responses through structured tables for flexible data tracking. Formy also supports in-browser audio recording, allowing voice responses to be uploaded and stored on the server alongside form data—making it ideal for structured research with both written and spoken input.

## Project folder structure and codebase organization

The project folder structure is as follows:

- `src/`: Main application code
  - `src/app/`: Application code
    - you can make a limited number of subdirectories like `src/app/routes/`, `src/app/utilities/` and `src/app/models/`. Try to limit the number of subdirectories to 3. But if convention strongly suggests adding a new directory, then add it.
- `docs/`: Documentation
- `venv/`: Virtual environment (for testing)

Please make the codebase modularized so that it is easy to understand and maintain.

## Authentication

### Registration

When a user registers, an email is sent to the user's email address with a verification link. The user clicks the link to verify their email address. The email contains a JWT token that is used to verify the user's email address. This will update the User's table to set `email_verified` to true. The user will then be able to log in. Otherwise they will not be able to log in.

There will be an .env variable `EMAIL_ADMIN_USER` that will be the list of emails allowed to register. This will be a comma separated list of emails. If the email is not in the list, the user will not be able to register.

### Environment Variables

- `URL_BASE_WEBSITE`: NextJS frontend base URL (e.g., `http://localhost:3001` or `https://yourapp.com`)
- Used in all email links to ensure users land on frontend pages

```
NAME_APP=Formy
RUN_ENVIRONMENT=testing
PATH_PROJECT_RESOURCES=/Users/nick/Documents/_project_resources/Formy
AUDIO_FILES_PATH=/Users/nick/Documents/_project_resources/Formy/audio_files
EMAIL_ADMIN_USER=nrodrig1@gmail.com
SECRET_KEY=Secret-key
GMAIL_SMTP_USER=nrodrig1@gmail.com
GMAIL_SMTP_APP_PASSWORD="app password"
GMAIL_SMTP_HOST=smtp.gmail.com
GMAIL_SMTP_PORT=587

# Logging Configuration
PATH_TO_LOGS=/Users/nick/Documents/_logs/Formy
# Logging (optional)
LOG_MAX_SIZE=3
LOG_MAX_FILES=3

```

### Send Verification Email

- Trigger: User registers via `POST /register`
- Email contains link: `{URL_BASE_WEBSITE}/verify?token={jwt_token}`
- JWT token: 30-minute expiration, contains `userId` and `email`
- User record created with `email_verified=false`

### Verify Token Endpoint

**Endpoint:** `GET /verify?token={jwt_token}`

## venv

Create a venv in this project folder for testing.

## Database

### Tables

- Users
- Questions
- Responses

#### Table: Users

- id: int
- username: str
- password: str
- email: str
- is_admin: bool
- email_verified: bool
- created_at: datetime
- updated_at: datetime

#### Table: SurveyedPerson

- id: int
- name: str (optional)
- email: str (optional)
- phone: str (optional)
- created_at: datetime
- updated_at: datetime

#### Table: Questions

- id: int
- question: str
- is_active: bool
- type: str (yes/no, text, multiple choice)
- allows_for_audio: bool (default true)
- options: list of strings (only for multiple choice)
- created_at: datetime
- updated_at: datetime

#### Table: ContractSurveyedPersonQuestionsResponses

- id: int
- surveyed_person_id: int
- question_id: int
- contract_id: int
- created_at: datetime
- updated_at: datetime

#### Table: Responses

- id: int
- question_id: int
- response: str
- audio_file_path_and_filename: str, this will be the path to the audio file on the server
- summary: str
- created_at: datetime
- updated_at: datetime

## Admin Page

The page should be accessible only to admin users. It will allow the admin to create, update, and delete questions.

The admin page will have three sections: the top will be a section that has links to "Questions" and "Responses" pages. These pages will be behind the admin authentication.

### Questions Page

The questions page will have two expandable / collapsable sections: one for questions and the bottom will be a form to create a new question.

#### Questions Table (Top section)

The questions table will have the following columns:

- Question ID
- Question
- Type
- Active

The table should be searchable with a search bar and sortable by any column.

#### New Question Form (Bottom section)

The form should have the following fields:

- Question
- Type
- Active
- Options (only for multiple choice)

The form should have a submit button that will create the question.

### Responses Page

The responses page will have a table of all responses by Surveyed People. The responses will be grouped by Surveyed People.

#### Responses Table

The table will have rows grouped by Surveyed Person. Each row will have the following columns:

- Surveyed Person ID
- Name
- Email
- Phone
- Questions: count of non null questions responses
- Updated At

The "Questions" column will be clickable and open a modal with the responses table.

#### Responses Modal

The responses modal will list all the questions the user answered and their responses. This will look like the form page. If there is an audio file, there will be a play button to play the audio file.

The modal will have the Updated At date at the top.

## Questionaire Page

The page will display all active questions in a form to anyone that visits the page.The user can answer the questions and submit the responses. The responses will be stored in the database.

All questions are optional but if a question is blank or has only " " spaces it will not be saved. All other questions will be saved to the responses table.

Any audio files will be save to the server. There is an AUDIO_FILES_PATH .env variable that will define where the audio files will be saved. The AUDIO_FILES_PATH will contain subdirectories for each day with the format "YYYYMMDD". All files should be saved with the SurveyedPerson ID as the prefix, with 4 leading zeros, question ID as the prefix, with 3 leading zeros, then "\_YYYYMMDD_HHMMSS" then the file name. For example, "SurveyedPerson_0001_Question_001_20260210_123456.mp3". When the files are saved, the full path and filename will be stored in the responses table, audio_file_path_and_filename column.

## Logging

See the docs/requirements/LOGGING_PYTHON_V05.md for how logging is implemented.

## Error Handling

See the docs/requirements/ERROR_REQUIREMENTS.md for how error handling is implemented.

## README.md

See the docs/requirements/README-format.md for how the README.md should be formatted.
