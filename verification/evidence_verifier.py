"""
Evidence Verification Layer.

Verifies that every finding and recommendation produced by
the multi-agent system is supported by sufficient evidence.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


class EvidenceVerifier:
    """
    Verifies evidence supporting agent findings and recommendations.
    """

    def __init__(self) -> None:
        self.logger = logger

    def verify(self, fused_knowledge: dict[str, Any]) -> dict[str, Any]:
        """
        Verify all findings using available evidence.

        Args:
            fused_knowledge:
                Output produced by the KnowledgeFusion engine.

        Returns:
            Verified knowledge with confidence scores.
        """

        self.logger.info("Starting evidence verification...")

        verified_findings = []

        evidence = fused_knowledge.get("evidence", [])

        findings = fused_knowledge.get("business_knowledge", [])

        for finding in findings:

            supporting = self._find_supporting_evidence(
                finding,
                evidence,
            )

            confidence = self._calculate_confidence(
                supporting
            )

            verified_findings.append({

                "finding": finding,

                "verified": len(supporting) > 0,

                "confidence": confidence,

                "supporting_evidence": supporting

            })

        return {

            "verified_findings": verified_findings,

            "overall_confidence": self._overall_confidence(
                verified_findings
            )

        }

    def _find_supporting_evidence(
        self,
        finding: str,
        evidence: list[Any]
    ) -> list[Any]:

        supporting = []

        for item in evidence:

            if isinstance(item, dict):

                text = str(item.get("description", "")).lower()

            else:

                text = str(item).lower()

            if any(
                word in text
                for word in finding.lower().split()
            ):

                supporting.append(item)

        return supporting

    def _calculate_confidence(
        self,
        supporting: list[Any]
    ) -> float:

        if not supporting:

            return 0.0

        return min(
            1.0,
            0.5 + (len(supporting) * 0.1)
        )

    def _overall_confidence(
        self,
        verified: list[dict]
    ) -> float:

        if not verified:

            return 0.0

        total = sum(
            item["confidence"]
            for item in verified
        )

        return round(
            total / len(verified),
            3,
        )