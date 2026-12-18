# Test Log — AI-59 Project Timesheet Status Reporter

**Testing date:** 18 December 2026

## Test Results

| # | Test input / scenario | Expected result | Actual result |
|---|---|---|---|
| 1 | Upload sample CSV (220 rows) | File loads and dashboard appears | PASS — CSV uploaded successfully and dashboard displayed. |
| 2 | Projects below 80% budget | GREEN | PASS — CRM Migration (68%) and Data Dashboard (64.7%) displayed GREEN. |
| 3 | Project at exactly 80% budget | AMBER | PASS — Uploaded boundary_test.csv with 80 hours against a 100-hour budget. Dashboard correctly displayed AMBER. |
| 4 | Project at exactly 100% budget | AMBER | PASS — Uploaded boundary_test_100.csv with 100 hours against a 100-hour budget. Dashboard correctly displayed AMBER. |
| 5 | Projects above 100% budget | RED | PASS — Mobile App (122.9%) and Website Revamp (207.8%) displayed RED. |
| 6 | Zero budget project | RED (zero budget), no divide-by-zero crash | PASS — Zero Budget Pilot displayed RED (zero budget). Dashboard continued working. |
| 7 | Entry with 24 hours | Flagged for review | PASS — Sample dataset includes a 24-hour entry. Dashboard displayed unusual-hours entries requiring review. |
| 8 | Entry with 13 hours | Flagged for review | PASS — Uploaded test_13_hours.csv with a 13-hour entry. Dashboard correctly displayed 1 entry requiring review. |
| 9 | CSV missing required column | Clear validation error | NOT TESTED |
| 10 | Empty CSV | Clear validation error | NOT TESTED |
| 11 | No Groq API key | Calculations work; AI feature gives clear message | NOT TESTED |
| 12 | Valid Groq API key | AI explanation and email generated; status unchanged | PASS — AI project summary and weekly status email generated successfully. The displayed statuses matched the calculated statuses. |
| 13 | Download generated weekly email | Email file downloads successfully | PASS — Download button worked and the file downloaded. |
| 14 | Unusual-hours detection | Entries exceeding 12 hours per day are flagged | PASS — Dashboard displayed 52 flagged entries. |
| 15 | Dashboard status charts | GREEN, AMBER and RED are displayed correctly | PASS — All three status colours were visible using the updated CSV. |



**Important:** The above summary counts only fully verified tests as passed. Partially verified and untested cases must not be reporte## Actual Test Summary

## Actual Test Summary

- Passed: 12
- Partially verified: 0
- Not tested: 3
- Failed: 0

## Notes

- The application uses Pandas to calculate project hours and budget utilisation.
- Project status is determined by the programmed thresholds:
  - GREEN: Below 80%
  - AMBER: 80% to 100%, inclusive
  - RED: Above 100%
  - RED (zero budget): When the project budget is zero
- The Groq AI feature explains calculated project statuses. It must not change the status calculated by the application.
- Unusual working-hour entries are flagged for review and should not automatically be treated as employee misconduct.
- Synthetic sample data is used for testing.