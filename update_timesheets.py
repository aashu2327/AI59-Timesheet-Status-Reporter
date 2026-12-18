import pandas as pd
from pathlib import Path

source = Path("data/timesheets.csv")
output = Path("data/timesheets_updated.csv")

if not source.exists():
    raise FileNotFoundError("Could not find data/timesheets.csv. Run this script from your project folder.")

df = pd.read_csv(source)
required = {"entry_id", "employee", "project", "task", "date", "hours", "budget_hours"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"Missing required columns: {sorted(missing)}")

budget_by_project = {
    "CRM Migration": 500,
    "Customer Portal": 400,
    "Data Dashboard": 600,
    "Mobile App": 240,
    "Website Revamp": 180,
    "Zero Budget Pilot": 0,
}

unknown = set(df["project"].dropna().unique()) - set(budget_by_project)
if unknown:
    raise ValueError(f"Unexpected project names: {sorted(unknown)}")

df["budget_hours"] = df["project"].map(budget_by_project)
df.to_csv(output, index=False)

print(f"Created {output} with {len(df)} rows.")
print("Project totals and expected statuses:")
summary = df.groupby("project", as_index=False).agg(
    total_hours=("hours", "sum"),
    budget_hours=("budget_hours", "first")
)
summary["budget_used_pct"] = summary.apply(
    lambda r: None if r["budget_hours"] == 0 else 100 * r["total_hours"] / r["budget_hours"],
    axis=1
)
def status(row):
    if row["budget_hours"] == 0:
        return "RED (zero budget)"
    pct = row["budget_used_pct"]
    if pct < 80:
        return "GREEN"
    if pct <= 100:
        return "AMBER"
    return "RED"
summary["status"] = summary.apply(status, axis=1)
print(summary.to_string(index=False))
