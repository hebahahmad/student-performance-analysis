"""Export a reproducible descriptive report from the bundled synthetic data."""
import argparse
from pathlib import Path

from analysis import attendance_correlation, by_grade_subject, load_data, summarize


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/grade_subject_summary.csv")
    args = parser.parse_args()
    data = load_data()
    result = summarize(data)
    for key, value in result.items():
        print(f"{key}: {value:.2f}" if isinstance(value, float) else f"{key}: {value}")
    correlation = attendance_correlation(data)
    print(f"attendance_correlation: {correlation:.3f}" if correlation is not None else "attendance_correlation: unavailable")
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    by_grade_subject(data).to_csv(path, index=False)
    print(f"Saved grouped results to {path}")


if __name__ == "__main__":
    main()
