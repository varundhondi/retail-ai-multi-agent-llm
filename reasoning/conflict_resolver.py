"""
Conflict Resolution Layer.

Detects and resolves conflicting conclusions produced
by multiple AI agents.
"""

from __future__ import annotations

import logging

from domain.models.agent_result import AgentResult

logger = logging.getLogger(__name__)


class ConflictResolver:
    """
    Resolves conflicts between multiple agent outputs.
    """

    def __init__(self):
        self.logger = logger

    def resolve(self, results: list[AgentResult]) -> dict:
        """
        Resolve conflicting findings using confidence scores.
        """

        self.logger.info("Resolving agent conflicts...")

        resolved = {}
        conflicts = []

        for result in results:

            for finding in result.findings:

                key = finding.strip().lower()

                if key not in resolved:

                    resolved[key] = result

                else:

                    previous = resolved[key]

                    if (
                        result.confidence_score
                        > previous.confidence_score
                    ):

                        conflicts.append(
                            {
                                "replaced": previous.agent_name,
                                "selected": result.agent_name,
                                "finding": finding,
                            }
                        )

                        resolved[key] = result

        return {
            "resolved_findings": [
                value.summary
                for value in resolved.values()
            ],
            "conflicts": conflicts,
        }