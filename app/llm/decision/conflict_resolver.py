"""
Conflict Resolver for mediating competing agent proposals using empirical evidence weights.
"""

from __future__ import annotations

import logging
from typing import Any

from app.llm.decision.decision_models import ConflictResolution
from app.llm.recommendation.recommendation_models import StrategicRecommendation
from app.llm.validation.evidence_registry import EvidenceRegistry

logger = logging.getLogger(__name__)


class ConflictResolver:
    """
    Mediates trade-offs and conflicts between competing agent recommendations using
    deterministic evidence confidence and risk weighting.
    """

    def resolve_conflicts(
        self, recommendations: list[StrategicRecommendation], registry: EvidenceRegistry
    ) -> list[ConflictResolution]:
        """
        Identify and mediate strategic conflicts between agent recommendations.

        Args:
            recommendations: List of validated strategic recommendations.
            registry: Verified EvidenceRegistry instance.

        Returns:
            list[ConflictResolution]: List of documented conflict resolutions.
        """
        resolutions: list[ConflictResolution] = []

        mkt_rec = next((r for r in recommendations if r.responsible_agent == "MarketingIntelligenceAgent"), None)
        risk_rec = next((r for r in recommendations if r.responsible_agent == "RiskAssessmentAgent"), None)

        if mkt_rec and risk_rec:
            res = self._mediate_agent_conflict(mkt_rec, risk_rec, registry)
            resolutions.append(res)

        logger.info(f"Mediated {len(resolutions)} strategic agent trade-offs successfully.")
        return resolutions

    def _mediate_agent_conflict(
        self, mkt_rec: StrategicRecommendation, risk_rec: StrategicRecommendation, registry: EvidenceRegistry
    ) -> ConflictResolution:
        """Mediate strategic trade-off between Marketing and Risk recommendations dynamically."""
        mkt_conf = mkt_rec.confidence_score
        risk_conf = risk_rec.confidence_score

        if risk_conf >= mkt_conf:
            winning_evidence = risk_rec.supporting_evidence_ids[0] if risk_rec.supporting_evidence_ids else "ev-quality"
            resolution_text = (
                f"Prioritize operational risk controls ('{risk_rec.title}') while executing targeted "
                f"rollout of marketing initiative ('{mkt_rec.title}') under strict monitoring."
            )
        else:
            winning_evidence = mkt_rec.supporting_evidence_ids[0] if mkt_rec.supporting_evidence_ids else "ev-corr"
            resolution_text = (
                f"Proceed with marketing growth initiative ('{mkt_rec.title}') while incorporating "
                f"risk mitigation controls ('{risk_rec.title}') to protect operational health."
            )

        reasoning = (
            f"Risk Assessment evidence (confidence={risk_conf:.2f}) evaluated data variance and operational stability. "
            f"Marketing Intelligence evidence (confidence={mkt_conf:.2f}) evaluated feature correlation and growth lift. "
            f"CEO Agent resolved trade-off based on confidence weighting and risk boundary enforcement."
        )

        return ConflictResolution(
            topic=f"Strategy Alignment: {mkt_rec.title[:35]} vs {risk_rec.title[:35]}",
            marketing_proposal=f"Marketing proposes: {mkt_rec.title} - {mkt_rec.business_objective}",
            risk_objection=f"Risk Assessment cautions: {risk_rec.title} - {risk_rec.business_objective}",
            ceo_resolution=resolution_text,
            winning_evidence_id=winning_evidence,
            reasoning=reasoning,
        )
