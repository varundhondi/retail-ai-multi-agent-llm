"""
Collaborative Reasoning Layer.

Responsible for collecting outputs from multiple agents,
identifying agreements and conflicts, merging evidence,
and producing unified business knowledge.
"""

from __future__ import annotations

import logging
from typing import List

from domain.models.agent_result import AgentResult


logger = logging.getLogger(__name__)


class CollaborativeReasoner:
    """
    Combines the outputs of multiple agents into a unified reasoning result.
    """

    def __init__(self):
        self.logger = logger

    def reason(self, results: List[AgentResult]) -> dict:
        """
        Perform collaborative reasoning across all agent outputs.
        """

        self.logger.info("Starting collaborative reasoning...")

        findings = []
        recommendations = []
        evidence = []

        for result in results:

            findings.extend(result.findings)

            recommendations.extend(result.recommendations)

            evidence.extend(result.evidence)

        findings = self._remove_duplicates(findings)

        return {
            "findings": findings,
            "recommendations": recommendations,
            "evidence": evidence,
            "participating_agents": len(results),
        }

    def _remove_duplicates(self, items):

        unique = []

        seen = set()

        for item in items:

            key = str(item)

            if key not in seen:

                unique.append(item)

                seen.add(key)

        return unique