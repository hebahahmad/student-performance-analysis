from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest


class DashboardTests(unittest.TestCase):
    def test_dashboard_loads_and_filters(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "200")
        app.multiselect[0].set_value([4]).run()
        app.multiselect[1].set_value(["Math"]).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "40")
        app.multiselect[1].set_value([]).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.warning), 1)


if __name__ == "__main__":
    unittest.main()
