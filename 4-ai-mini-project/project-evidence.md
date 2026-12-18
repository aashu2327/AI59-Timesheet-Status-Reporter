# AI-59 Mini-Project Evidence

## Problem statement
Project managers need to analyse timesheets and prepare a weekly project status report without manually calculating effort and budget usage.

## Workflow
1. Upload CSV.
2. Validate required columns and values.
3. Use Pandas to calculate project hours and budget usage.
4. Apply coded RAG thresholds.
5. Flag daily entries above 12 hours.
6. Send only compact project facts and a limited sample of task descriptions to Groq.
7. Display AI explanations and draft a stakeholder email.
8. Human reviews all flagged entries and AI text.

## Prompts
See `../prompts/project_summary_prompt.txt`.

## Sample input/output
Input: Included synthetic `data/timesheets.csv` (220 rows).
Output: Project-level total hours, budget usage, rule-based status, long-day flags and downloadable summary. Actual numeric results should be captured from the running app.

## Testing
See `../test-log.md`; fill in actual results after execution.

## Responsible AI
Use synthetic/masked data, do not rank employees, flag suspicious entries for review, and verify AI text. Python owns the RAG decision.
