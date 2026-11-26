"""Tests for the dataset validation service."""

from __future__ import annotations

import numpy as np
import pandas as pd

from analytics.dataset_validator import DatasetValidator
from domain.models.dataset_validation_models import DatasetValidationReport


def test_validate_dataframe_returns_structured_report_for_invalid_data() -> None:
    """A malformed dataset should produce a structured validation report with issues."""
    df = pd.DataFrame(
        {
            "customer_id": [1, 2, 2, 4],
            "sales": [100.0, np.nan, 100.0, 300.0],
            "region": ["North", "South", "North", ""],
            "": ["A", "B", "A", "C"],
        }
    )
    df.iloc[1, 1] = np.inf

    validator = DatasetValidator()
    report = validator.validate_dataframe(df, dataset_name="sales_export")

    assert isinstance(report, DatasetValidationReport)
    assert report.row_count == 4
    assert report.column_count == 4
    assert report.validation_status == "failed"
    assert any(issue.code == "duplicate_rows" for issue in report.issues)
    assert any(issue.code == "blank_columns" for issue in report.issues)
    assert report.data_quality_summary.high_null_columns >= 1
