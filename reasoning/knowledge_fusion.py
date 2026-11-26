"""
Knowledge Fusion Layer for the Multi-Agent Decision Intelligence Framework.

This module consolidates findings, business recommendations, confidence scores,
and supporting evidence produced across all domain agents into a unified,
traceable domain knowledge structure.
"""

from __future__ import annotations

import logging
from typing import Any

from domain.models.agent_result import AgentResult, Evidence, Recommendation
from workflow.state import AgentOutput, WorkflowState

logger = logging.getLogger(__name__)


class KnowledgeFusion:
    """Fuses multi-agent analytical outputs into unified business knowledge.

    The fusion layer aggregates raw agent findings, deduplicates observations,
    calculates normalized cross-agent confidence scores, extracts all supporting
    evidence, and compiles structured recommendations.
    """

    def __init__(self) -> None:
        """Initialize the KnowledgeFusion engine."""
        self.logger = logger

    def fuse(self, results: list[Any]) -> dict[str, Any]:
        """Fuse agent outputs into a unified business knowledge dictionary.

        Args:
            results: List of AgentResult, AgentOutput, or payload dictionaries.

        Returns:
            A dictionary containing:
                - business_knowledge: Deduplicated list of finding strings.
                - recommendations: List of Recommendation models/dicts.
                - evidence: List of Evidence models/dicts.
                - agent_confidence_scores: Dict mapping agent names to confidence scores.
                - overall_confidence: Weighted average confidence across participating agents.
                - participating_agents: List of agent names involved.
                - fusion_summary: Concise narrative summary of fused knowledge.
        """
        self.logger.info("Starting knowledge fusion across %d agent outputs...", len(results))

        business_knowledge: list[str] = []
        recommendations: list[Any] = []
        evidence: list[Any] = []
        agent_confidence_scores: dict[str, float] = {}
        participating_agents: set[str] = set()

        for item in results:
            agent_name, conf, findings, recs, ev = self._extract_agent_payload(item)

            if agent_name:
                participating_agents.add(agent_name)
                if conf is not None:
                    agent_confidence_scores[agent_name] = float(conf)

            business_knowledge.extend(findings)
            recommendations.extend(recs)
            evidence.extend(ev)

        # Deduplicate findings while preserving order
        unique_findings = self._deduplicate_findings(business_knowledge)

        # Calculate average overall confidence
        overall_confidence = self._compute_overall_confidence(agent_confidence_scores)

        fused_output = {
            "business_knowledge": unique_findings,
            "recommendations": recommendations,
            "evidence": evidence,
            "agent_confidence_scores": agent_confidence_scores,
            "overall_confidence": overall_confidence,
            "participating_agents": sorted(list(participating_agents)),
            "fusion_summary": (
                f"Fused {len(unique_findings)} findings and {len(recommendations)} recommendations "
                f"from {len(participating_agents)} agents with overall confidence {overall_confidence:.2f}."
            ),
        }

        self.logger.info(
            "Knowledge fusion complete. Fused %d unique findings from %d agents.",
            len(unique_findings),
            len(participating_agents),
        )
        return fused_output

    def fuse_state(self, state: WorkflowState) -> dict[str, Any]:
        """Convenience method to fuse all agent outputs directly from a WorkflowState.

        Args:
            state: Shared WorkflowState containing agent_outputs.

        Returns:
            Fused knowledge dictionary.
        """
        collected_results: list[Any] = []
        for outputs in state.agent_outputs.values():
            if isinstance(outputs, list):
                collected_results.extend(outputs)
            else:
                collected_results.append(outputs)

        return self.fuse(collected_results)

    def _extract_agent_payload(
        self, item: Any
    ) -> tuple[str, float | None, list[str], list[Any], list[Any]]:
        """Safely unpack an agent result item regardless of concrete type."""
        agent_name = ""
        confidence = None
        findings: list[str] = []
        recommendations: list[Any] = []
        evidence: list[Any] = []

        if isinstance(item, AgentResult):
            agent_name = item.agent_name
            confidence = item.confidence_score
            findings = item.findings
            recommendations = item.recommendations
            evidence = item.evidence
        elif isinstance(item, AgentOutput):
            agent_name = item.agent_name
            confidence = item.confidence_score
            payload = item.payload or {}
            findings = payload.get("findings", [])
            recommendations = payload.get("recommendations", [])
            evidence = payload.get("evidence", [])
            if confidence is None:
                confidence = payload.get("confidence_score")
        elif isinstance(item, dict):
            agent_name = item.get("agent_name", "")
            confidence = item.get("confidence_score")
            payload = item.get("payload", item)
            findings = payload.get("findings", [])
            recommendations = payload.get("recommendations", [])
            evidence = payload.get("evidence", [])

        return agent_name, confidence, findings, recommendations, evidence

    def _deduplicate_findings(self, findings: list[str]) -> list[str]:
        """Deduplicate finding strings while maintaining sequence."""
        unique: list[str] = []
        seen: set[str] = set()

        for finding in findings:
            if not isinstance(finding, str):
                finding = str(finding)
            cleaned = finding.strip()
            key = cleaned.lower()
            if cleaned and key not in seen:
                seen.add(key)
                unique.append(cleaned)

        return unique

    def _compute_overall_confidence(self, scores: dict[str, float]) -> float:
        """Compute the average confidence score across participating agents."""
        if not scores:
            return 0.0
        total = sum(scores.values())
        return round(total / len(scores), 3)
