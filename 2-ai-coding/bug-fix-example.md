# AI Coding Sample — Bug and Fix

## Bug
A project with `budget_hours = 0` can cause division-by-zero or an invalid utilisation percentage.

## Fix
The app checks whether the budget is greater than zero before dividing. A zero-budget project is visibly flagged as `RED (zero budget)` and the app explains that utilisation cannot be calculated.

## How I found it
I used the assignment's required zero-budget edge case and checked that the dashboard did not crash.
