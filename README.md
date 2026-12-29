# Student Performance Analysis

[![Tests](https://github.com/hebahahmad/student-performance-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/hebahahmad/student-performance-analysis/actions/workflows/tests.yml)

An interactive data science portfolio project that explores how assessment scores change over time in a **fictional** education dataset. It demonstrates a reproducible analytics workflow with Python, pandas, descriptive statistics, and Streamlit.

## Project questions

- How do average baseline and endline scores compare?
- How does score change vary by grade and subject?
- What descriptive association exists between attendance and score change in the simulation?
- How can an educator communicate grouped results without counting each student twice?

## Dataset

The included data contains 200 entirely fictional students in grades 4 through 8, each with Math and Reading assessments, for 400 records. It contains no real student names, school information, or records.

| Field | Meaning |
| --- | --- |
| student_id | Fictional DEMO identifier |
| grade | Grade 4 through 8 |
| subject | Math or Reading |
| attendance_pct | Simulated attendance rate (0 to 100) |
| homework_pct | Simulated homework completion rate (0 to 100) |
| baseline_score | Simulated initial assessment score (0 to 100) |
| endline_score | Simulated follow-up assessment score (0 to 100) |
| score_change | Derived endline minus baseline score |

`generate_data.py` recreates the bundled CSV with a reproducible seed. The simulation deliberately relates growth to attendance and homework, with random variation. Consequently, measured associations are characteristics of the simulation, not evidence about real students or education policy.

## Example full-dataset results

These figures are computed from the bundled synthetic data, not a school's records:

| Metric | Value |
| --- | ---: |
| Fictional students | 200 |
| Assessment records | 400 |
| Mean baseline score | 64.68 |
| Mean endline score | 70.53 |
| Mean score change | 5.85 points |
| Assessments with improved scores | 75.0% |

See [grouped grade and subject results](reports/grade_subject_summary.csv).

## Interactive dashboard

- Filter grades and subjects.
- View baseline, endline, mean change and improvement rates.
- Compare score changes by grade and subject.
- Explore attendance via a scatter plot and grouped descriptive analysis.
- Download grouped analysis as CSV.

## Run locally

Use Python 3.11.

```bash
git clone https://github.com/hebahahmad/student-performance-analysis.git
cd student-performance-analysis
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in Windows PowerShell, or `source .venv/bin/activate` on macOS/Linux.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Regenerate the sample dataset and run the terminal report:

```bash
python generate_data.py
python report.py
```

## Testing

```bash
python -m unittest discover -s tests -v
```

GitHub Actions checks syntax, data reproducibility, filtering, feature derivation, data validation, aggregation, attendance analysis, and the dashboard interaction.

## Repository structure

```text
analysis.py                            # Validation and descriptive analysis
app.py                                 # Interactive dashboard
generate_data.py                       # Reproducible synthetic-data generator
report.py                              # Command-line report
data/synthetic_student_assessments.csv # Fictional data
reports/grade_subject_summary.csv      # Group-level analysis output
tests/                                 # Automated tests
```

## Interpretation and limitations

- This is a **descriptive analysis**, not a predictive model or student risk-scoring system.
- Averages summarize assessment rows; distinct-student counts and attendance averages are computed at student level.
- An association in synthetic data is not evidence of causation or educational effectiveness.
- Do not use the app to evaluate, rank or make consequential decisions about real children.
- Future extensions: add documented statistical uncertainty, more data-quality checks, SQL queries, and a separately licensed public aggregate dataset.

## Portfolio

Hebah Ahmad | Education and Data Science
