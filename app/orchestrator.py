"""
Main Workflow Orchestrator.

Coordinates the complete execution of the
Retail Multi-Agent Decision Intelligence Framework.
"""

from __future__ import annotations

import asyncio
import logging
import re
from typing import Any

from analytics.dataset_validator import DatasetValidator
from domain.models.agent_result import AgentResult
from reasoning.collaborative_reasoner import CollaborativeReasoner
from reasoning.conflict_resolver import ConflictResolver
from reasoning.knowledge_fusion import KnowledgeFusion
from verification.evidence_verifier import EvidenceVerifier
from workflow.planner import TaskPlanner
from workflow.router import WorkflowRouter
from workflow.state import AgentOutput, WorkflowState

logger = logging.getLogger(__name__)


def _to_agent_result(item: Any) -> AgentResult:
    """Adapt WorkflowState AgentOutput or raw payload dict into an AgentResult instance."""
    if isinstance(item, AgentResult):
        return item
    if isinstance(item, AgentOutput):
        payload = item.payload or {}
        return AgentResult(
            agent_name=item.agent_name,
            success=payload.get("success", True),
            confidence_score=item.confidence_score if item.confidence_score is not None else payload.get("confidence_score", 0.0),
            summary=payload.get("summary", f"{item.agent_name} completed execution."),
            findings=payload.get("findings", []),
            recommendations=payload.get("recommendations", []),
            evidence=payload.get("evidence", []),
            metadata=payload.get("metadata", {}),
            execution_time=payload.get("execution_time", 0.0),
        )
    if isinstance(item, dict):
        payload = item.get("payload", item)
        return AgentResult(
            agent_name=item.get("agent_name", "agent"),
            success=payload.get("success", True),
            confidence_score=item.get("confidence_score", payload.get("confidence_score", 0.0)),
            summary=payload.get("summary", "Agent completed execution."),
            findings=payload.get("findings", []),
            recommendations=payload.get("recommendations", []),
            evidence=payload.get("evidence", []),
            metadata=payload.get("metadata", {}),
            execution_time=payload.get("execution_time", 0.0),
        )
    return AgentResult(
        agent_name=str(getattr(item, "agent_name", "agent")),
        summary=str(item),
    )


class WorkflowOrchestrator:
    """Executes the complete decision intelligence pipeline end-to-end."""

    def __init__(
        self,
        dataset_understanding_agent: Any,
        analytics_engine: Any,
        agents: dict[str, Any],
        decision_agent: Any = None,
    ) -> None:
        """Initialize orchestrator dependencies and reasoning engines."""
        self.dataset_understanding_agent = dataset_understanding_agent
        self.analytics_engine = analytics_engine

        self.dataset_validator = DatasetValidator()
        self.task_planner = TaskPlanner()
        self.router = WorkflowRouter()

        self.reasoner = CollaborativeReasoner()
        self.conflict_resolver = ConflictResolver()
        self.knowledge_fusion = KnowledgeFusion()
        self.evidence_verifier = EvidenceVerifier()

        self.agents = agents
        self.decision_agent = decision_agent

    def run(self, state: WorkflowState) -> WorkflowState:
        """Run the end-to-end multi-agent workflow state machine.

        Args:
            state: Initialized WorkflowState with dataset metadata/dataframe.

        Returns:
            Fully processed WorkflowState with reports, agent findings, reasoning outputs, and recommendations.
        """
        logger.info("Starting decision intelligence workflow orchestration...")

        # 1. Dataset Understanding
        state = self.dataset_understanding_agent.execute(state)

        # 2. Analytics Engine Execution
        state = self.analytics_engine.execute(state)

        # 3. Ensure Dataset Validation Report is available
        if state.validation_report is None:
            df = state.dataset_metadata.get("dataframe")
            if df is not None:
                dataset_name = state.dataset_metadata.get("dataset_name", "dataset")
                state.validation_report = self.dataset_validator.validate_dataframe(df, dataset_name=dataset_name)

        # 4. Task Planning & Routing
        execution_plan = self.task_planner.plan(
            state.dataset_profile,
            state.validation_report,
            state.analytics_report,
        )

        routing_plan = self.router.route(execution_plan)

        # 5. Specialized Agent Execution
        for stage in routing_plan.stages:
            for agent_name in stage.agents:
                agent = self._lookup_agent(agent_name)
                if agent is not None:
                    state = agent.execute(state)
                else:
                    logger.warning("Agent '%s' declared in routing plan but not registered.", agent_name)

        # 6. Result Collection & Adaptation
        collected_results: list[AgentResult] = []
        for outputs in state.agent_outputs.values():
            if isinstance(outputs, list):
                for item in outputs:
                    collected_results.append(_to_agent_result(item))
            else:
                collected_results.append(_to_agent_result(outputs))

        # 7. Multi-Agent Reasoning, Conflict Resolution & Synthesis
        collaborative_output = self.reasoner.reason(collected_results)
        conflict_output = self.conflict_resolver.resolve(collected_results)
        fused_knowledge = self.knowledge_fusion.fuse(collected_results)
        verified_output = self.evidence_verifier.verify(fused_knowledge)

        # Record reasoning outputs into state (safely supporting dict attributes)
        if not hasattr(state, "shared_results"):
            state.dataset_metadata["shared_results"] = {
                "collaborative_reasoning": collaborative_output,
                "conflict_resolution": conflict_output,
                "knowledge_fusion": fused_knowledge,
                "verification": verified_output,
            }
        else:
            state.shared_results = {
                "collaborative_reasoning": collaborative_output,
                "conflict_resolution": conflict_output,
                "knowledge_fusion": fused_knowledge,
                "verification": verified_output,
            }

        # 8. Decision Synthesis & CEO Agent
        if self.decision_agent is not None:
            state = self.decision_agent.execute(state)

        logger.info("Decision intelligence workflow completed successfully.")
        return state

    async def run_async(self, state: WorkflowState) -> WorkflowState:
        """Run the end-to-end multi-agent workflow state machine with async parallel agent execution.

        Args:
            state: Initialized WorkflowState with dataset metadata/dataframe.

        Returns:
            Fully processed WorkflowState with reports, agent findings, reasoning outputs, and recommendations.
        """
        logger.info("Starting async parallel decision intelligence workflow orchestration...")

        # 1. Dataset Understanding
        state = await asyncio.to_thread(self.dataset_understanding_agent.execute, state)

        # 2. Analytics Engine Execution
        state = await asyncio.to_thread(self.analytics_engine.execute, state)

        # 3. Ensure Dataset Validation Report is available
        if state.validation_report is None:
            df = state.dataset_metadata.get("dataframe")
            if df is not None:
                dataset_name = state.dataset_metadata.get("dataset_name", "dataset")
                state.validation_report = self.dataset_validator.validate_dataframe(df, dataset_name=dataset_name)

        # 4. Task Planning & Routing
        execution_plan = self.task_planner.plan(
            state.dataset_profile,
            state.validation_report,
            state.analytics_report,
        )
        routing_plan = self.router.route(execution_plan)

        # 5. Parallel Specialized Agent Execution
        for stage in routing_plan.stages:
            stage_agents = [self._lookup_agent(name) for name in stage.agents if self._lookup_agent(name) is not None]
            if stage_agents:
                # Execute all agents in this stage concurrently
                tasks = [asyncio.to_thread(agent.execute, state) for agent in stage_agents]
                await asyncio.gather(*tasks, return_exceptions=False)

        # 6. Result Collection & Adaptation
        collected_results: list[AgentResult] = []
        for outputs in state.agent_outputs.values():
            if isinstance(outputs, list):
                for item in outputs:
                    collected_results.append(_to_agent_result(item))
            else:
                collected_results.append(_to_agent_result(outputs))

        # 7. Multi-Agent Reasoning, Conflict Resolution & Synthesis
        collaborative_output = self.reasoner.reason(collected_results)
        conflict_output = self.conflict_resolver.resolve(collected_results)
        fused_knowledge = self.knowledge_fusion.fuse(collected_results)
        verified_output = self.evidence_verifier.verify(fused_knowledge)

        shared_data = {
            "collaborative_reasoning": collaborative_output,
            "conflict_resolution": conflict_output,
            "knowledge_fusion": fused_knowledge,
            "verification": verified_output,
        }

        if not hasattr(state, "shared_results"):
            state.dataset_metadata["shared_results"] = shared_data
        else:
            state.shared_results = shared_data

        # 8. Decision Synthesis & CEO Agent
        if self.decision_agent is not None:
            state = await asyncio.to_thread(self.decision_agent.execute, state)

        logger.info("Async parallel decision intelligence workflow completed successfully.")
        return state

    def _lookup_agent(self, agent_name: str) -> Any | None:
        """Find an agent by exact name or snake_case key."""
        if agent_name in self.agents:
            return self.agents[agent_name]

        snake_name = self._to_snake_case(agent_name)
        if snake_name in self.agents:
            return self.agents[snake_name]

        for agent in self.agents.values():
            if getattr(agent, "agent_name", "") == agent_name or getattr(agent, "agent_id", "") == snake_name:
                return agent

        return None

    def _to_snake_case(self, name: str) -> str:
        """Convert CamelCase to snake_case."""
        s = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
        return re.sub("([a-z0-9])([A-Z])", r"\1_\2", s).lower()