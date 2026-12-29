import unittest
from pathlib import Path

import pandas as pd

from analysis import (
    attendance_bands, attendance_correlation, by_grade_subject, filter_data,
    load_data, student_level, summarize, validate_data,
)
from generate_data import generate_rows


class StudentAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_data()

    def test_fictional_dataset_size(self):
        self.assertEqual(len(self.data), 400)
        self.assertEqual(self.data["student_id"].nunique(), 200)
        self.assertEqual(set(self.data["subject"]), {"Math", "Reading"})

    def test_dataset_is_reproducible(self):
        expected = validate_data(pd.DataFrame(generate_rows()))
        pd.testing.assert_frame_equal(expected.reset_index(drop=True), self.data.reset_index(drop=True))

    def test_score_change(self):
        self.assertTrue((self.data["score_change"] == self.data["endline_score"] - self.data["baseline_score"]).all())

    def test_filters(self):
        result = filter_data(self.data, [4], ["Math"])
        self.assertEqual(len(result), 40)
        self.assertEqual(set(result["grade"]), {4})
        self.assertEqual(set(result["subject"]), {"Math"})

    def test_summary_does_not_double_count_students(self):
        stats = summarize(self.data)
        self.assertEqual(stats["students"], 200)
        self.assertEqual(stats["assessments"], 400)
        self.assertAlmostEqual(stats["mean_change"], stats["endline_mean"] - stats["baseline_mean"])

    def test_empty_filter(self):
        stats = summarize(filter_data(self.data, [], []))
        self.assertEqual(stats["students"], 0)
        self.assertIsNone(stats["mean_change"])

    def test_invalid_score(self):
        invalid = self.data.copy()
        invalid.loc[0, "baseline_score"] = 101
        with self.assertRaises(ValueError):
            validate_data(invalid)

    def test_duplicate_and_inconsistent_student(self):
        duplicate = pd.concat([self.data, self.data.head(1)], ignore_index=True)
        with self.assertRaises(ValueError):
            validate_data(duplicate)
        inconsistent = self.data.copy()
        inconsistent.loc[0, "attendance_pct"] = (int(inconsistent.loc[1, "attendance_pct"]) + 1) % 101
        with self.assertRaises(ValueError):
            validate_data(inconsistent)

    def test_grouped_results(self):
        grouped = by_grade_subject(self.data)
        self.assertEqual(len(grouped), 10)
        self.assertEqual(int(grouped["assessments"].sum()), 400)
        self.assertTrue(grouped["assessments"].eq(40).all())

    def test_published_report_matches_analysis(self):
        path = Path(__file__).resolve().parents[1] / "reports" / "grade_subject_summary.csv"
        expected = pd.read_csv(path)
        pd.testing.assert_frame_equal(expected, by_grade_subject(self.data))

    def test_student_level_attendance_and_correlation(self):
        students = student_level(self.data)
        self.assertEqual(len(students), 200)
        self.assertEqual(int(attendance_bands(self.data)["students"].sum()), 200)
        self.assertTrue(-1 <= attendance_correlation(self.data) <= 1)

    def test_single_student_correlation(self):
        self.assertIsNone(attendance_correlation(self.data.head(2)))


if __name__ == "__main__":
    unittest.main()
