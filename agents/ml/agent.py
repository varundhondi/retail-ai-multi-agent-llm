"""
ML Engineer Agent.

Analyzes the dataset from a machine learning perspective and
recommends suitable ML approaches without training models.
"""

from __future__ import annotations

import logging
import time

from agents.base_agent import BaseAgent
from domain.models.agent_result import (
    AgentResult,
    Evidence,
    Recommendation,
)
from workflow.state import WorkflowState

logger = logging.getLogger(__name__)


class MLEngineerAgent(BaseAgent):
    """
    Machine Learning Engineer Agent.

    Evaluates dataset readiness for predictive analytics and
    recommends suitable ML techniques.
    """

    def __init__(self) -> None:

        super().__init__(
            agent_id="ml_engineer_agent",
            agent_name="MLEngineerAgent",
            description="Provides machine learning recommendations.",
            version="1.0.0",
        )

    def process(
        self,
        state: WorkflowState,
    ) -> AgentResult:

        start = time.time()

        analytics = state.analytics_report

        findings = []
        recommendations = []
        evidence = []

        # ---------------------------------------------------
        # Dataset Quality
        # ---------------------------------------------------

        quality = analytics.analyzer_results.get(
            "data_quality",
            {},
        )

        score = (
            quality.get("summary", {})
            .get("overall_dataset_health_score", 0)
        )

        if score >= 80:

            findings.append(
                "Dataset is suitable for predictive machine learning."
            )

        elif score >= 60:

            findings.append(
                "Dataset can be used for ML after minor preprocessing."
            )

        else:

            findings.append(
                "Dataset requires significant preprocessing before ML."
            )

            recommendations.append(
                Recommendation(
                    title="Improve Dataset Quality",
                    description="Clean the dataset before model development.",
                    priority="High",
                    expected_impact="Improves model accuracy.",
                )
            )

        evidence.append(
            Evidence(
                title="Dataset Quality",
                description=f"Dataset health score: {score}",
                confidence=0.95,
            )
        )

        # ---------------------------------------------------
        # Missing Values
        # ---------------------------------------------------

        missing = analytics.analyzer_results.get(
            "missing_values",
            {},
        )

        total_missing = (
            missing.get("summary", {})
            .get("total_missing_values", 0)
        )

        if total_missing > 0:

            findings.append(
                "Missing values should be handled before model training."
            )
        # ---------------------------------------------------
        # Correlation Analysis
        # ---------------------------------------------------

        correlation = analytics.analyzer_results.get(
            "correlations",
            {},
        )

        strong = correlation.get(
            "strong_correlations",
            [],
        )

        if strong:

            findings.append(
                "Strong feature relationships detected that can improve predictive models."
            )

        # ---------------------------------------------------
        # Outlier Analysis
        # ---------------------------------------------------

        outliers = analytics.analyzer_results.get(
            "outliers",
            {},
        )

        total_outliers = outliers.get(
            "total_outliers",
            0,
        )

        if total_outliers > 0:

            findings.append(
                "Outliers should be treated before training machine learning models."
            )

            recommendations.append(
                Recommendation(
                    title="Handle Outliers",
                    description="Cap, transform or remove extreme values before model development.",
                    priority="Medium",
                    expected_impact="Improves model robustness.",
                )
            )

        # ---------------------------------------------------
        # Feature Engineering Suggestions
        # ---------------------------------------------------

        findings.append(
            "Feature engineering is recommended to improve predictive performance."
        )

        findings.append(
            "Categorical variables should be encoded before model training."
        )

        findings.append(
            "Numerical features should be scaled where appropriate."
        )

        # ---------------------------------------------------
        # Recommended ML Models
        # ---------------------------------------------------

        recommendations.append(
            Recommendation(
                title="Demand Forecasting",
                description="Use XGBoost or Random Forest Regression for demand prediction.",
                priority="High",
                expected_impact="Improves inventory planning.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Sales Prediction",
                description="Train Gradient Boosting or Random Forest models for future sales forecasting.",
                priority="High",
                expected_impact="Supports business planning.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Customer Churn Prediction",
                description="Use classification models to identify customers likely to leave.",
                priority="Medium",
                expected_impact="Improves customer retention.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Product Recommendation",
                description="Develop recommendation models using collaborative or content-based filtering.",
                priority="Medium",
                expected_impact="Increases customer engagement.",
            )
        )

        recommendations.append(
            Recommendation(
                title="Inventory Optimization",
                description="Predict inventory demand to reduce stockouts and overstock situations.",
                priority="Medium",
                expected_impact="Optimizes operational efficiency.",
            )
        )

        evidence.append(
            Evidence(
                title="ML Readiness Assessment",
                description="Recommendations generated from analytics engine outputs.",
                confidence=0.93,
            )
        )

        summary = (
            "ML Engineer Agent generated "
            f"{len(findings)} findings and "
            f"{len(recommendations)} recommendations."
        )

        return AgentResult(
            agent_name=self.agent_name,
            success=True,
            confidence_score=0.93,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            evidence=evidence,
            execution_time=round(
                time.time() - start,
                3,
            ),
        )