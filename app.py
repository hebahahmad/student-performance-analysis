"""Interactive, descriptive dashboard for fictional education data."""
import streamlit as st

from analysis import (
    attendance_bands, attendance_correlation, by_grade_subject,
    filter_data, load_data, student_level, summarize,
)

st.set_page_config(page_title="Student Performance Analysis", page_icon="📊", layout="wide")
st.title("Student Performance Analysis")
st.caption("Descriptive education analytics | Python · pandas · Streamlit")
st.info("Demonstration only: every student record, assessment and attendance value is synthetic. Do not use this app to make decisions about real students.")

@st.cache_data
def dataset():
    return load_data()


data = dataset()
with st.sidebar:
    st.header("Explore the dataset")
    grades = st.multiselect("Grades", options=sorted(data["grade"].unique()), default=sorted(data["grade"].unique()))
    subjects = st.multiselect("Subjects", options=["Math", "Reading"], default=["Math", "Reading"])
    st.caption("Filters apply to all charts and metrics.")

view = filter_data(data, grades, subjects)
if view.empty:
    st.warning("Select at least one grade and subject to display results.")
    st.stop()

metrics = summarize(view)
a, b, c, d = st.columns(4)
a.metric("Fictional students", f"{metrics['students']:,}")
b.metric("Mean baseline score", f"{metrics['baseline_mean']:.1f}")
c.metric("Mean endline score", f"{metrics['endline_mean']:.1f}", delta=f"{metrics['mean_change']:+.1f} points")
d.metric("Assessments improved", f"{metrics['improved_pct']:.1f}%")
st.caption(f"{metrics['assessments']:,} assessment records · Scores on a 0 to 100 scale · Mean attendance: {metrics['attendance_mean']:.1f}%")

overview, attendance, records = st.tabs(["Assessment growth", "Attendance patterns", "Data & export"])

with overview:
    st.subheader("Baseline and endline scores by grade")
    grade_subject = by_grade_subject(view)
    grade_means = view.groupby("grade")[["baseline_score", "endline_score"]].mean()
    st.bar_chart(grade_means.rename(columns={"baseline_score": "Baseline", "endline_score": "Endline"}), y_label="Mean score")
    st.subheader("Average score change by grade and subject")
    st.bar_chart(grade_subject.pivot(index="grade", columns="subject", values="mean_change"), y_label="Score change (points)")
    st.caption("Change is endline minus baseline. Negative change means the endline is lower.")

with attendance:
    st.subheader("Attendance and score change")
    students = student_level(view)
    correlation = attendance_correlation(view)
    st.metric("Pearson correlation", "Not available" if correlation is None else f"{correlation:.2f}")
    st.scatter_chart(students, x="attendance_pct", y="average_score_change", x_label="Attendance (%)", y_label="Mean score change (points)")
    st.subheader("Mean score change by attendance group")
    bands = attendance_bands(view)
    st.bar_chart(bands.set_index("attendance_band")["mean_change"], y_label="Score change (points)")
    st.dataframe(bands.round(2), hide_index=True, use_container_width=True)
    st.caption("The simulation deliberately creates a relationship between attendance and growth. Correlation is not causation and tells us nothing about real students.")

with records:
    st.subheader("Grouped results")
    st.dataframe(grade_subject.round(2), hide_index=True, use_container_width=True)
    st.download_button("Download grouped results (CSV)", grade_subject.to_csv(index=False), file_name="synthetic_grade_subject_summary.csv", mime="text/csv")
    st.subheader("Fictional assessment records")
    st.dataframe(view, hide_index=True, use_container_width=True)
