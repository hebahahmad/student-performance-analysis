"""Descriptive education analytics for the synthetic assessment dataset."""
from pathlib import Path

import pandas as pd

from generate_data import DATA_PATH, FIELDS

PERCENT_COLUMNS = ["attendance_pct", "homework_pct", "baseline_score", "endline_score"]


def validate_data(data: pd.DataFrame) -> pd.DataFrame:
    missing = set(FIELDS) - set(data.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    clean = data[FIELDS].copy()
    if clean.empty or clean.isna().any().any():
        raise ValueError("Dataset must contain records with no missing required values.")
    if not clean["student_id"].astype(str).str.fullmatch(r"DEMO-[4-8]-\d{2}").all():
        raise ValueError("Only the synthetic DEMO student IDs are supported.")
    for column in ["grade", *PERCENT_COLUMNS]:
        clean[column] = pd.to_numeric(clean[column], errors="raise")
        if not clean[column].mod(1).eq(0).all():
            raise ValueError(f"{column} must contain integer values.")
        clean[column] = clean[column].astype(int)
    if not clean["grade"].between(4, 8).all():
        raise ValueError("Grade must be between 4 and 8.")
    if not clean["subject"].isin(["Math", "Reading"]).all():
        raise ValueError("Subject must be Math or Reading.")
    for column in PERCENT_COLUMNS:
        if not clean[column].between(0, 100).all():
            raise ValueError(f"{column} must be between 0 and 100.")
    if clean.duplicated(["student_id", "subject"]).any():
        raise ValueError("Duplicate student and subject assessment.")
    consistency = clean.groupby("student_id")[["grade", "attendance_pct", "homework_pct"]].nunique()
    if consistency.gt(1).any().any():
        raise ValueError("Student-level information disagrees across subjects.")
    clean["score_change"] = clean["endline_score"] - clean["baseline_score"]
    return clean


def load_data(path: str | Path = DATA_PATH) -> pd.DataFrame:
    return validate_data(pd.read_csv(path))


def filter_data(data: pd.DataFrame, grades, subjects) -> pd.DataFrame:
    return data[data["grade"].isin(grades) & data["subject"].isin(subjects)].copy()


def student_level(data: pd.DataFrame) -> pd.DataFrame:
    """Combine subject assessments, avoiding double-counting student attendance."""
    return data.groupby("student_id", as_index=False).agg(
        grade=("grade", "first"),
        attendance_pct=("attendance_pct", "first"),
        homework_pct=("homework_pct", "first"),
        average_score_change=("score_change", "mean"),
    )


def summarize(data: pd.DataFrame) -> dict:
    if data.empty:
        return {"students": 0, "assessments": 0, "baseline_mean": None,
                "endline_mean": None, "mean_change": None, "attendance_mean": None,
                "improved_pct": None}
    students = student_level(data)
    return {
        "students": int(students["student_id"].nunique()),
        "assessments": int(len(data)),
        "baseline_mean": float(data["baseline_score"].mean()),
        "endline_mean": float(data["endline_score"].mean()),
        "mean_change": float(data["score_change"].mean()),
        "attendance_mean": float(students["attendance_pct"].mean()),
        "improved_pct": float(data["score_change"].gt(0).mean() * 100),
    }


def by_grade_subject(data: pd.DataFrame) -> pd.DataFrame:
    return data.groupby(["grade", "subject"], as_index=False).agg(
        assessments=("student_id", "size"),
        baseline_mean=("baseline_score", "mean"),
        endline_mean=("endline_score", "mean"),
        mean_change=("score_change", "mean"),
    ).sort_values(["grade", "subject"]).reset_index(drop=True)


def attendance_bands(data: pd.DataFrame) -> pd.DataFrame:
    students = student_level(data)
    students["attendance_band"] = pd.cut(
        students["attendance_pct"], bins=[-1, 84, 94, 100],
        labels=["Below 85%", "85 to 94%", "95 to 100%"],
    )
    return students.groupby("attendance_band", observed=True, as_index=False).agg(
        students=("student_id", "size"),
        mean_change=("average_score_change", "mean"),
    )


def attendance_correlation(data: pd.DataFrame) -> float | None:
    students = student_level(data)
    if len(students) < 2 or students["attendance_pct"].nunique() < 2 or students["average_score_change"].nunique() < 2:
        return None
    return float(students["attendance_pct"].corr(students["average_score_change"]))
