"""Tests for the dataset understanding agent."""

from __future__ import annotations

import pandas as pd

from agents.dataset_understanding.agent import DatasetUnderstandingAgent
from domain.models.dataset_profile_models import DatasetProfile


def test_infers_profile_from_retail_dataframe() -> None:
    """A retail-like dataset should yield a structured profile with retail domain heuristics."""
    df = pd.DataFrame(
        {
            "customer_id": [1, 2, 3, 4],
            "purchase_amount": [100.0, 150.0, 200.0, 250.0],
            "region": ["North", "South", "East", "West"],
            "purchase_date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
            "is_return": [False, True, False, False],
        }
    )

    agent = DatasetUnderstandingAgent()
    profile = agent.build_profile(
        dataframe=df,
        validation_report=None,
        dataset_metadata={"source": "crm", "description": "Retail sales transactions"},
        dataset_name="retail_sales",
    )

    assert isinstance(profile, DatasetProfile)
    assert profile.domain == "Retail"
    assert profile.candidate_target_columns
    assert profile.candidate_kpi_columns
    assert profile.primary_business_entities
    assert profile.recommended_analyses
    assert 0 <= profile.complexity_score <= 100
    assert 0 <= profile.analysis_readiness_score <= 100
