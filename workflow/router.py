"""Routing-plan utilities for deterministic multi-agent workflows."""

from __future__ import annotations

import logging
from collections.abc import Collection
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from workflow.planner import AgentName, ExecutionPlan


logger = logging.getLogger(__name__)


class RoutingStage(BaseModel):
    """One sequential or parallel stage in a workflow routing plan."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    stage_number: int = Field(..., ge=1, description="One-based position of this stage in the routing plan.")
    agents: list[AgentName] = Field(..., min_length=1, description="Agents assigned to this execution stage.")
    execution_strategy: Literal["sequential", "parallel"] = Field(
        ..., description="Whether agents in this stage should run in sequence or concurrently."
    )


class RoutingSummary(BaseModel):
    """Summary of requested, routed, inactive, and unavailable agents."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    execution_mode: Literal["sequential", "parallel"] = Field(
        ..., description="Requested routing strategy."
    )
    requested_agents: list[AgentName] = Field(
        default_factory=list, description="Agents requested by the execution plan."
    )
    routed_agents: list[AgentName] = Field(
        default_factory=list, description="Requested agents included in one or more routing stages."
    )
    unavailable_agents: list[AgentName] = Field(
        default_factory=list, description="Requested agents excluded because they are unavailable."
    )
    inactive_agents: list[AgentName] = Field(
        default_factory=list, description="Supported agents not activated by the execution plan."
    )
    stage_count: int = Field(..., ge=0, description="Number of executable routing stages created.")


class RoutingPlan(BaseModel):
    """Pure routing output describing how, but not executing, workflow agents."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    execution_mode: Literal["sequential", "parallel"] = Field(
        ..., description="Routing strategy applied to active and available agents."
    )
    stages: list[RoutingStage] = Field(
        default_factory=list, description="Ordered execution stages containing routed agents."
    )
    routed_agents: list[AgentName] = Field(
        default_factory=list, description="Active and available agents included in routing stages."
    )
    skipped_agents: dict[AgentName, str] = Field(
        default_factory=dict, description="Supported agents excluded from routing and the reason for each exclusion."
    )
    routing_summary: RoutingSummary = Field(..., description="Structured routing outcome summary.")

    @model_validator(mode="after")
    def validate_routing_consistency(self) -> "RoutingPlan":
        """Ensure stages exactly represent the stated routed agents."""
        staged_agents = [agent for stage in self.stages for agent in stage.agents]
        if staged_agents != self.routed_agents:
            raise ValueError("Routing stages must contain routed_agents exactly once and in order.")
        if len(self.routed_agents) != len(set(self.routed_agents)):
            raise ValueError("routed_agents must not contain duplicates.")
        return self


class WorkflowRouter:
    """Build sequential or parallel routing plans from execution plans.

    The router does not import, instantiate, or invoke agent implementations.
    It validates the declared availability set and produces a transport-neutral
    routing plan suitable for any later orchestration mechanism.
    """

    _SUPPORTED_AGENTS: tuple[AgentName, ...] = (
        "DataAnalystAgent",
        "BusinessAnalystAgent",
        "MarketingIntelligenceAgent",
        "RiskAssessmentAgent",
        "MLEngineerAgent",
    )

    def route(
        self,
        execution_plan: ExecutionPlan,
        execution_mode: Literal["sequential", "parallel"] = "sequential",
        available_agents: Collection[AgentName] | None = None,
    ) -> RoutingPlan:
        """Create a routing plan without executing any agents.

        Args:
            execution_plan: Approved agent activation and execution order.
            execution_mode: Whether available agents should be staged serially
                or in one parallel group.
            available_agents: Optional currently available supported agents. If
                omitted, all supported agents are considered available.

        Returns:
            A structured routing plan containing stages, skipped agents, and a
            summary of availability decisions.

        Raises:
            TypeError: If ``execution_plan`` is not an ExecutionPlan.
            ValueError: If execution mode or agent availability declarations are invalid.
            RuntimeError: If routing plan generation cannot be completed.
        """
        if not isinstance(execution_plan, ExecutionPlan):
            raise TypeError("execution_plan must be an ExecutionPlan instance.")
        if execution_mode not in {"sequential", "parallel"}:
            raise ValueError("execution_mode must be either 'sequential' or 'parallel'.")

        logger.info(
            "Starting workflow routing",
            extra={"execution_mode": execution_mode, "requested_agents": execution_plan.execution_order},
        )
        available_agent_set = self._resolve_available_agents(available_agents)
        try:
            routed_agents = [
                agent for agent in execution_plan.execution_order if agent in available_agent_set
            ]
            unavailable_agents = [
                agent for agent in execution_plan.execution_order if agent not in available_agent_set
            ]
            inactive_agents = [
                agent for agent in self._SUPPORTED_AGENTS if agent not in execution_plan.active_agents
            ]
            skipped_agents: dict[AgentName, str] = {
                agent: "Agent is inactive in the execution plan." for agent in inactive_agents
            }
            skipped_agents.update(
                {
                    agent: "Agent is active in the execution plan but is currently unavailable."
                    for agent in unavailable_agents
                }
            )
            stages = self._build_stages(routed_agents, execution_mode)
            routing_plan = RoutingPlan(
                execution_mode=execution_mode,
                stages=stages,
                routed_agents=routed_agents,
                skipped_agents=skipped_agents,
                routing_summary=RoutingSummary(
                    execution_mode=execution_mode,
                    requested_agents=execution_plan.execution_order,
                    routed_agents=routed_agents,
                    unavailable_agents=unavailable_agents,
                    inactive_agents=inactive_agents,
                    stage_count=len(stages),
                ),
            )
            logger.info(
                "Completed workflow routing",
                extra={
                    "routed_agents": routing_plan.routed_agents,
                    "skipped_agent_count": len(routing_plan.skipped_agents),
                    "stage_count": len(routing_plan.stages),
                },
            )
            return routing_plan
        except Exception as exc:  # pragma: no cover - defensive routing boundary
            logger.exception("Workflow routing failed", exc_info=exc)
            raise RuntimeError("Failed to generate workflow routing plan") from exc

    def _resolve_available_agents(
        self, available_agents: Collection[AgentName] | None
    ) -> set[AgentName]:
        """Validate and normalize the available-agent declaration."""
        if available_agents is None:
            return set(self._SUPPORTED_AGENTS)
        if isinstance(available_agents, (str, bytes)):
            raise TypeError("available_agents must be a collection of agent names, not a string.")

        available_agent_set = set(available_agents)
        unsupported_agents = available_agent_set - set(self._SUPPORTED_AGENTS)
        if unsupported_agents:
            unsupported = ", ".join(sorted(unsupported_agents))
            raise ValueError(f"Unsupported agents declared available: {unsupported}.")
        return available_agent_set

    def _build_stages(
        self,
        routed_agents: list[AgentName],
        execution_mode: Literal["sequential", "parallel"],
    ) -> list[RoutingStage]:
        """Create sequential singleton stages or a single parallel stage."""
        if not routed_agents:
            return []
        if execution_mode == "parallel":
            return [
                RoutingStage(
                    stage_number=1,
                    agents=routed_agents,
                    execution_strategy="parallel",
                )
            ]
        return [
            RoutingStage(
                stage_number=index,
                agents=[agent],
                execution_strategy="sequential",
            )
            for index, agent in enumerate(routed_agents, start=1)
        ]

