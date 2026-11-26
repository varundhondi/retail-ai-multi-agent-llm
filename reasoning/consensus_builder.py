"""
Knowledge Fusion Engine.

Combines validated outputs from multiple agents into
a unified business knowledge representation.
"""

from __future__ import annotations

import logging
from collections import Counter

from domain.models.agent_result import AgentResult

logger = logging.getLogger(__name__)


class KnowledgeFusion:
    """
    Fuses validated knowledge from multiple agents.
    """

    def __init__(self):
        self.logger = logger

    def fuse(self, results: list[AgentResult]) -> dict:
        """
        Merge validated agent outputs into unified business knowledge.
        """

        self.logger.info("Starting knowledge fusion...")

        all_findings = []
        all_recommendations = []
        all_evidence = []

        for result in results:

            all_findings.extend(result.findings)
            all_recommendations.extend(result.recommendations)
            all_evidence.extend(result.evidence)

        unique_findings = list(dict.fromkeys(all_findings))

        confidence = self._calculate_confidence(results)

        themes = self._identify_common_themes(unique_findings)

        return {

            "business_knowledge": unique_findings,

            "recommendations": all_recommendations,

            "evidence": all_evidence,

            "common_themes": themes,

            "overall_confidence": confidence,

            "participating_agents": len(results),
        }

    def _calculate_confidence(
        self,
        results: list[AgentResult],
    ) -> float:

        if not results:
            return 0.0

        total = sum(r.confidence_score for r in results)

        return round(total / len(results), 3)

    def _identify_common_themes(
        self,
        findings: list[str],
    ) -> list[str]:

        words = []

        for finding in findings:

            words.extend(
                word.lower()
                for word in finding.split()
                if len(word) > 4
            )

        counter = Counter(words)

        return [
            word
            for word, _ in counter.most_common(10)
        ]