"""
Unit tests for deterministic Analytics Engine and profiling components.
"""

import unittest
import pandas as pd

from analytics.dataset_validator import DatasetValidator
from analytics.engine import AnalyticsEngine
from workflow.state import WorkflowState


class TestAnalyticsEngine(unittest.TestCase):
    """Test suite for analytics profiling and data quality checks."""

    def setUp(self):
        self.df = pd.DataFrame({
            "Store_ID": [101, 102, 103, 104, 105],
            "Sales": [12000, 15500, 9800, 24000, 18200],
            "Promo_Spend": [1500, 2200, 900, 4500, 3100],
            "Footfall": [450, 520, 380, 890, 670],
        })

    def test_dataset_validator(self):
        validator = DatasetValidator()
        report = validator.validate_dataframe(self.df, dataset_name="test_store")
        self.assertIsNotNone(report)
        self.assertEqual(report.row_count, 5)

    def test_analytics_engine(self):
        engine = AnalyticsEngine()
        state = WorkflowState(dataset_metadata={"dataframe": self.df})
        state = engine.execute(state)
        self.assertIsNotNone(state.analytics_report)
        self.assertIn("statistics", state.analytics_report.analyzer_results)


if __name__ == "__main__":
    unittest.main()
