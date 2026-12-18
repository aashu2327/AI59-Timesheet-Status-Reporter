# Project Timesheet Status Reporter (AI-59)

## Project Overview
The Project Timesheet Status Reporter is an AI-assisted dashboard built with Streamlit, Python, Pandas and the Groq API.

It helps project managers review timesheet data, compare project effort against budgets, identify unusual working-hour entries and prepare weekly stakeholder updates.

## Problem Statement
Project managers often need to manually review timesheets and compare the hours spent on projects against their allocated budgets. This application makes that process easier through automated calculations, visual reports and AI-generated explanations.

## Dataset
The project uses a synthetic demonstration dataset containing 220 timesheet records.

The dataset includes these required columns:

- `entry_id`
- `employee`
- `project`
- `task`
- `date`
- `hours`
- `budget_hours`

Sample files:
- `data/timesheets.csv` — original synthetic dataset.
- `data/timesheets_updated.csv` — demonstration dataset with GREEN, AMBER and RED project statuses.

No confidential employee information is used.

## Features
- CSV file upload.
- Required-column and data validation.
- Timesheet data preview.
- Pandas calculations for total hours per project.
- Budget utilisation percentage calculation.
- Rule-based project RAG status classification.
- Detection of entries exceeding 12 hours for human review.
- AI-generated project explanations using Groq.
- AI-generated weekly stakeholder status email.
- Interactive charts and project summary tables.
- Downloadable weekly email output.

## RAG Status Rules
Project status is calculated by Python and Pandas using fixed thresholds.

| Status | Budget utilisation |
|---|---|
| GREEN | Below 80% |
| AMBER | 80% to 100%, inclusive |
| RED | Above 100% |
| RED (zero budget) | Project budget is zero |

The calculated status is authoritative. The AI is only allowed to explain the status and must never change it.

## AI Workflow
1. The user uploads a timesheet CSV file.
2. Python and Pandas validate the data.
3. Pandas calculates project hours and budget utilisation.
4. Python assigns the RAG status using the defined thresholds.
5. A compact project summary and limited task descriptions are sent to the Groq API.
6. The AI generates project explanations and a weekly stakeholder email.
7. The application displays the results for human review.

The AI does not calculate or decide project statuses.

## Model
- AI provider: Groq API
- Model used: `openai/gpt-oss-120b`

The API key is stored in a local `.env` file or in Streamlit Community Cloud Secrets. It is not hardcoded in the application.

## Prompt Engineering
The project includes reusable prompt templates in the `prompts/` folder.

| Prompt file | Purpose |
|---|---|
| `project_summary_prompt.txt` | Summarises project performance and explains calculated statuses. |
| `01_project_status_notification.txt` | Generates polite project status notifications. |
| `02_project_performance_summary.txt` | Analyses project performance across GREEN, AMBER and RED statuses. |
| `03_timesheet_entry_classification.txt` | Classifies unusual timesheet entries and returns structured JSON. |
| `04_streamlit_dashboard_development.txt` | Guides development of the Streamlit timesheet dashboard. |
| `05_debugging_groq_api.txt` | Helps identify and troubleshoot Groq API integration errors. |

### Prompt Engineering Techniques
The prompt templates apply these techniques:

- **Role prompting:** Assigns the AI a specific role, such as project analyst or debugging specialist.
- **Contextual prompting:** Provides the background and purpose of the timesheet reporting application.
- **Task prompting:** Clearly explains what the AI needs to do.
- **Structural prompting:** Specifies the expected output format, such as summaries or JSON.
- **Constraint prompting:** Prevents the AI from changing calculated statuses, inventing information or judging employees.
- **Few-shot prompting:** Uses examples where appropriate to guide the expected output.

## Run Locally

### Requirements
- Python 3.10 or later
- VS Code or another Python editor
- A Groq API key for AI features

### Installation
Open PowerShell in the project folder and run:

```powershell
py -m pip install -r requirements.txt
```

### Configure the API key
1. Copy `.env.example` and rename the copy to `.env`.
2. Add your Groq API key to the `.env` file.
3. Save the file.

Never upload `.env` or share your API key publicly.

### Start the application
Run:

```powershell
py -m streamlit run app.py
```

Open the local URL displayed in the terminal. It is usually:

`http://localhost:8501`

Without an API key, dashboard calculations and CSV functionality should still work. AI features display a message when the key is unavailable.

## Testing
Testing outcomes are documented in `test-log.md`.

Current recorded results:

- Passed: 11
- Partially verified: 1
- Not tested: 3
- Failed: 0

Tests include CSV upload, RAG status thresholds, zero-budget handling, unusual-hour detection, AI-generated explanations and email generation, and email download.

The 24-hour entry is only partially verified because its exact entry-level result still needs confirmation. Missing-column validation, empty-file validation and the no-API-key scenario remain untested.

## Responsible AI
- Use synthetic or masked data only.
- Never upload confidential employee records.
- Do not rank or judge employees.
- Flag unusual timesheet entries for human review instead of automatically deleting them.
- Verify AI-generated explanations and emails before sharing.
- Keep the programmed RAG status authoritative.
- Never expose API keys in source code or public repositories.

## Improvement and Retesting
The project includes an improved project summary prompt in `prompts/project_summary_prompt.txt`.

The improved prompt:
- Reinforces the instruction to preserve the calculated project status.
- Limits the task descriptions sent to the AI.
- Prohibits invented causes, owners and dates.

The test log records the actual testing outcomes. Untested cases are clearly identified rather than reported as successful.

## GitHub and Deployment

### GitHub Repository
[View the AI-59 Project Repository](https://github.com/aashu2327/AI59-Timesheet-Status-Reporter)

### Live Streamlit Application
[Open the Project Timesheet Status Reporter](https://ai59-timesheet-status-reporter-mnh79diuzcrwnbrkatocmh.streamlit.app/)

The application is deployed using Streamlit Community Cloud.

### Deployment Details
- Platform: Streamlit Community Cloud
- Main file: `app.py`
- Branch: `main`
- AI provider: Groq API
- Model: `openai/gpt-oss-120b`

The Groq API key is configured securely through Streamlit Community Cloud Secrets.

Never commit `.env` or a real API key to GitHub.
## Technologies Used
- Python
- Streamlit
- Pandas
- Plotly
- Groq API
- GitHub
- Streamlit Community Cloud