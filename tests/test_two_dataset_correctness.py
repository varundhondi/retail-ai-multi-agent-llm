"""
Automated unit test verifying that two distinct datasets generate 100% dynamic,
dataset-grounded, non-identical recommendations, conflict resolutions, and evidence traces.
"""

from __future__ import annotations

import asyncio
import os
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from app.services.workflow_service import WorkflowService


class TestTwoDatasetCorrectness(unittest.TestCase):
    """Test suite ensuring strict dataset-grounded dynamic behavior across multiple datasets."""

    def setUp(self) -> None:
        self.service = WorkflowService()
        self.temp_dir = tempfile.TemporaryDirectory()

        # Create Dataset A: Store Sales & Promotions
        self.path_a = Path(self.temp_dir.name) / "store_sales_a.csv"
        df_a = pd.DataFrame(
            {
                "Store": [1, 2, 3, 4, 5] * 10,
                "Weekly_Sales": [15000, 22000, 18000, 45000, 31000] * 10,
                "Promotions": [500, 1200, 800, 3500, 2100] * 10,
                "Unemployment": [7.5, 6.8, 8.1, 5.2, 6.0] * 10,
            }
        )
        df_a.to_csv(self.path_a, index=False)

        # Create Dataset B: E-Commerce Customer Invoices
        self.path_b = Path(self.temp_dir.name) / "ecommerce_b.csv"
        df_b = pd.DataFrame(
            {
                "InvoiceNo": [536365, 536366, 536367, 536368, 536369] * 10,
                "UnitPrice": [2.55, 3.75, 4.25, 1.25, 8.50] * 10,
                "Quantity": [6, 12, 2, 80, 1] * 10,
                "CustomerID": [17850, 17850, 13047, 13047, None] * 10,
            }
        )
        df_b.to_csv(self.path_b, index=False)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_dynamic_recommendation_uniqueness(self) -> None:
        """Assert that running two distinct datasets yields non-identical recommendations and evidence."""

        async def _run_test():
            res_a = await self.service.execute_workflow(
                dataset_id="test_ds_a",
                file_path=str(self.path_a),
                dataset_name="store_sales_a.csv",
            )
            res_b = await self.service.execute_workflow(
                dataset_id="test_ds_b",
                file_path=str(self.path_b),
                dataset_name="ecommerce_b.csv",
            )

            report_a = self.service.get_executive_report(res_a.workflow_id)
            report_b = self.service.get_executive_report(res_b.workflow_id)

            # 1. Assert Recommendation Titles are Dataset-Specific
            titles_a = [r.get("title") for r in report_a.ceo_recommendations]
            titles_b = [r.get("title") for r in report_b.ceo_recommendations]
            self.assertNotEqual(titles_a, titles_b, "Recommendation titles must differ between datasets")

            # 2. Assert Column Citations correspond to actual columns
            sales_found = any("Weekly_Sales" in t or "Weekly_Sales" in str(r.get("description")) for r, t in zip(report_a.ceo_recommendations, titles_a))
            invoice_found = any("InvoiceNo" in t or "InvoiceNo" in str(r.get("description")) for r, t in zip(report_b.ceo_recommendations, titles_b))
            self.assertTrue(sales_found, "Dataset A recommendations must cite Weekly_Sales")
            self.assertTrue(invoice_found, "Dataset B recommendations must cite InvoiceNo")

            # 3. Assert Conflict Topics differ dynamically
            topics_a = [c.get("topic") for c in report_a.resolved_conflicts]
            topics_b = [c.get("topic") for c in report_b.resolved_conflicts]
            self.assertNotEqual(topics_a, topics_b, "Conflict resolution topics must differ between datasets")

            # 4. Assert Business Knowledge / Key Findings contain specific correlation values
            corr_a_found = any("Weekly Sales Vs Promotions Correlation" in bk for bk in report_a.business_knowledge)
            corr_b_found = any("Invoiceno Vs Customerid Correlation" in bk for bk in report_b.business_knowledge)
            self.assertTrue(corr_a_found, "Dataset A business knowledge must contain Weekly Sales correlation")
            self.assertTrue(corr_b_found, "Dataset B business knowledge must contain InvoiceNo correlation")

        asyncio.run(_run_test())


if __name__ == "__main__":
    unittest.main()
