import os
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title="Project Timesheet Status Reporter", page_icon="📊", layout="wide")

REQUIRED = ["entry_id", "employee", "project", "task", "date", "hours", "budget_hours"]

def validate_data(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        return False, "Missing required columns: " + ", ".join(missing)
    if df.empty:
        return False, "The uploaded CSV is empty."
    try:
        df = df.copy()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df["hours"] = pd.to_numeric(df["hours"], errors="coerce")
        df["budget_hours"] = pd.to_numeric(df["budget_hours"], errors="coerce")
    except Exception:
        return False, "Could not convert date, hours or budget_hours into the required formats."
    if df[["date", "hours", "budget_hours"]].isna().any().any():
        return False, "Some dates, hours or budget values are blank or invalid."
    if (df["hours"] < 0).any() or (df["budget_hours"] < 0).any():
        return False, "Hours and budget_hours cannot be negative."
    return True, "File validated successfully."

def calculate_projects(df):
    summary = df.groupby("project", as_index=False).agg(
        total_hours=("hours", "sum"),
        budget_hours=("budget_hours", "max"),
        entries=("entry_id", "count"),
        task_count=("task", "count")
    )
    summary["budget_used_pct"] = summary.apply(
        lambda r: (r["total_hours"] / r["budget_hours"] * 100) if r["budget_hours"] > 0 else float("inf"),
        axis=1
    )
    def status(pct):
        if pct == float("inf"):
            return "RED (zero budget)"
        if pct < 80:
            return "GREEN"
        if pct <= 100:
            return "AMBER"
        return "RED"
    summary["status"] = summary["budget_used_pct"].apply(status)
    return summary

def get_ai_client():
    try:
        from groq import Groq
        key = st.secrets.get("GROQ_API_KEY", None)
    except Exception:
        key = None
    key = key or os.getenv("GROQ_API_KEY")
    if not key:
        return None, "GROQ_API_KEY is not set. Add it to .env or Streamlit Secrets."
    try:
        from groq import Groq
        return Groq(api_key=key), None
    except Exception as e:
        return None, f"Could not initialise Groq: {e}"

def ask_groq(prompt):
    client, error = get_ai_client()
    if error:
        return None, error
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You are a careful project reporting assistant. Use only the supplied facts. Never change a supplied RAG status. Do not rank or judge employees. Mention uncertainty when relevant."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2,
            max_tokens=700
        )
        result = response.choices[0].message.content
        if not result or not result.strip():
            return None, "The AI returned an empty response."
        return result.strip(), None
    except Exception as e:
        return None, f"Groq API error: {e}"

st.title("📊 Project Timesheet Status Reporter")
st.caption("Upload timesheets, review project effort and budget risk, and draft a weekly stakeholder update.")

with st.sidebar:
    st.header("1. Upload timesheet")
    uploaded = st.file_uploader("Choose a CSV file", type=["csv"])
    st.caption("Use the included data/timesheets.csv sample to try the app.")
    st.divider()
    st.header("2. AI settings")
    st.caption("Add GROQ_API_KEY to a local .env file or Streamlit app Secrets to enable AI summaries and email drafting.")

if uploaded is not None:
    try:
        raw_df = pd.read_csv(uploaded)
    except Exception as e:
        st.error(f"Could not read this CSV: {e}")
        st.stop()
else:
    sample_path = Path(__file__).parent / "data" / "timesheets.csv"
    if sample_path.exists():
        raw_df = pd.read_csv(sample_path)
        st.info("Showing the included sample dataset. Upload your own CSV from the sidebar to replace it.")
    else:
        st.warning("Upload a CSV file to begin.")
        st.stop()

ok, message = validate_data(raw_df)
if not ok:
    st.error(message)
    st.stop()

df = raw_df.copy()
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["hours"] = pd.to_numeric(df["hours"], errors="coerce")
df["budget_hours"] = pd.to_numeric(df["budget_hours"], errors="coerce")

st.success(message)
with st.expander("Preview uploaded data", expanded=False):
    st.dataframe(df.head(20), width="stretch")

summary = calculate_projects(df)
long_days = df[df["hours"] > 12].copy()
zero_budget = summary[summary["budget_hours"] == 0]

total_hours = float(df["hours"].sum())
project_count = int(df["project"].nunique())
risk_count = int(summary["status"].str.startswith("RED").sum() + (summary["status"] == "AMBER").sum())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total hours logged", f"{total_hours:,.1f}")
c2.metric("Projects", project_count)
c3.metric("Projects needing attention", risk_count)
c4.metric("Entries over 12 hours", len(long_days))

st.subheader("Project budget and status")
display_summary = summary.copy()
display_summary["budget_used_pct"] = display_summary["budget_used_pct"].replace(float("inf"), float("nan"))
display_summary["budget_used_pct"] = display_summary["budget_used_pct"].round(1)
st.dataframe(display_summary, width="stretch")

left, right = st.columns(2)
with left:
    st.subheader("Effort by project")
    
chart = px.bar(
    summary,
    x="project",
    y="total_hours",
    color="status",
    title="Total hours logged",
    color_discrete_map={
        "GREEN": "#2E8B57",
        "AMBER": "#F4B400",
        "RED": "#D62728",
        "RED (zero budget)": "#8B0000"
    }
)
st.plotly_chart(chart, width="stretch")

with right:
    st.subheader("Budget utilisation")
    chart2 = px.bar(
        display_summary,
        x="project",
        y="budget_used_pct",
        color="status",
        title="Budget used (%)",
        range_y=[0, max(110, float(display_summary["budget_used_pct"].fillna(0).max()) * 1.15)],
        color_discrete_map={
            "GREEN": "#2E8B57",
            "AMBER": "#F4B400",
            "RED": "#D62728",
            "RED (zero budget)": "#8B0000"
        }
    )
    st.plotly_chart(chart2, width="stretch")


st.subheader("Entries requiring review")
if long_days.empty:
    st.success("No entries above 12 hours were found.")
else:
    st.warning(f"{len(long_days)} entry/entries exceed 12 hours. Review them; they have not been deleted.")
    st.dataframe(long_days, width="stretch")
if not zero_budget.empty:
    st.warning("One or more projects have zero budget hours. Their utilisation cannot be divided by zero, so they are flagged RED (zero budget).")
    st.dataframe(zero_budget[["project", "total_hours", "budget_hours", "status"]], width="stretch")

st.divider()
st.header("AI-generated project explanations")
st.caption("The status is calculated by Python. AI is only asked to explain the already-computed status.")
if st.button("Generate AI project summaries", type="primary"):
    explanations = []
    for _, row in summary.iterrows():
        tasks = df.loc[df["project"] == row["project"], "task"].astype(str).head(30).tolist()
        pct = "undefined (zero budget)" if row["budget_hours"] == 0 else f"{row['budget_used_pct']:.1f}%"
        prompt = f"""Explain this project status in 2-3 concise sentences for a project manager.
Project: {row['project']}
Tasks recorded (sample, maximum 30): {tasks}
Total hours: {row['total_hours']:.1f}
Budget hours: {row['budget_hours']:.1f}
Budget used: {pct}
Computed status (must not be changed): {row['status']}
Explain the status using only these facts. If budget is zero, explicitly say utilisation cannot be calculated."""
        answer, error = ask_groq(prompt)
        explanations.append((row["project"], row["status"], answer, error))
    for project, status_value, answer, error in explanations:
        st.markdown(f"**{project} — {status_value}**")
        if error:
            st.warning(error)
        else:
            st.write(answer)

st.header("Weekly stakeholder email")
if st.button("Draft weekly status email"):
    compact = summary[["project", "total_hours", "budget_hours", "status"]].to_dict(orient="records")
    prompt = f"""Draft a professional, concise weekly project status email for stakeholders.
Use only these project facts: {compact}
Include a subject line, greeting, short project status bullets, risks requiring review, and a polite closing.
Preserve each supplied status exactly. Do not invent dates, causes, owners, deadlines or achievements."""
    email, error = ask_groq(prompt)
    if error:
        st.warning(error)
        st.info("The calculations and dashboard still work without the AI key. Add the key to enable email drafting.")
    else:
        st.session_state["weekly_email"] = email

if "weekly_email" in st.session_state:
    st.text_area("Email preview", st.session_state["weekly_email"], height=260)
    st.download_button("Download weekly email", st.session_state["weekly_email"],
                       file_name="weekly_project_status_email.txt", mime="text/plain")

csv_bytes = summary.to_csv(index=False).encode("utf-8")
st.download_button("Download project status table (CSV)", csv_bytes,
                   file_name="project_status_summary.csv", mime="text/csv")

st.caption("Responsible AI: use masked employee IDs, do not rank or judge individuals, review flagged entries, and verify AI-generated text before sending.")
