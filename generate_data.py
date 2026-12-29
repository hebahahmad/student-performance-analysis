"""Generate a deterministic, entirely fictional student assessment dataset."""
import csv
from pathlib import Path

FIELDS = [
    "student_id", "grade", "subject", "attendance_pct", "homework_pct",
    "baseline_score", "endline_score",
]
DATA_PATH = Path(__file__).resolve().parent / "data" / "synthetic_student_assessments.csv"


class DemoRandom:
    """Simple seeded integer generator for a reproducible teaching example."""
    def __init__(self, seed=42):
        self.state = seed

    def integer(self, low, high):
        self.state = (1664525 * self.state + 1013904223) % (2 ** 32)
        return low + self.state % (high - low + 1)


def generate_rows(seed=42):
    rng = DemoRandom(seed)
    rows = []
    for grade in range(4, 9):
        for number in range(1, 41):
            student_id = f"DEMO-{grade}-{number:02d}"
            attendance = rng.integer(72, 100)
            homework = rng.integer(55, 100)
            for subject in ("Math", "Reading"):
                baseline = rng.integer(40, 90)
                # This deliberately simulated relationship is not evidence about real students.
                change = 3 + (attendance - 80) // 5 + (homework - 70) // 10 + rng.integer(-8, 12)
                endline = max(0, min(100, baseline + change))
                rows.append({
                    "student_id": student_id, "grade": grade, "subject": subject,
                    "attendance_pct": attendance, "homework_pct": homework,
                    "baseline_score": baseline, "endline_score": endline,
                })
    return rows


def write_dataset(path=DATA_PATH, seed=42):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(generate_rows(seed))


if __name__ == "__main__":
    write_dataset()
    print(f"Generated 400 fictional assessment records at {DATA_PATH}")
