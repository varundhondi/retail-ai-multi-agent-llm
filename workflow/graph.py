"""Framework-neutral workflow graph configuration utilities."""

from __future__ import annotations

import logging
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


logger = logging.getLogger(__name__)


class GraphNode(BaseModel):
    """A logical workflow node independent of an orchestration framework."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    node_id: str = Field(..., min_length=1, description="Stable framework-neutral node identifier.")
    display_name: str = Field(..., min_length=1, description="Human-readable node name.")
    node_type: Literal["service", "planner", "agent", "collaboration", "verification", "decision"] = Field(
        ..., description="Logical role of the workflow node."
    )
    description: str = Field(..., min_length=1, description="Responsibility owned by the node.")
    reads_state: list[str] = Field(default_factory=list, description="WorkflowState fields the node is expected to read.")
    writes_state: list[str] = Field(default_factory=list, description="WorkflowState fields the node is expected to update.")


class GraphEdge(BaseModel):
    """A directed logical transition between two workflow nodes."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    source_node_id: str = Field(..., min_length=1, description="Identifier of the originating node.")
    target_node_id: str = Field(..., min_length=1, description="Identifier of the destination node.")
    transition_type: Literal["direct", "conditional"] = Field(
        ..., description="Whether the transition always occurs or depends on workflow state."
    )
    condition: str | None = Field(
        default=None, description="State-based condition for conditional transitions."
    )
    description: str = Field(..., min_length=1, description="Human-readable explanation of the transition.")

    @model_validator(mode="after")
    def validate_condition(self) -> "GraphEdge":
        """Require conditions for conditional edges and reject them for direct edges."""
        if self.transition_type == "conditional" and not self.condition:
            raise ValueError("Conditional graph edges require a condition.")
        if self.transition_type == "direct" and self.condition is not None:
            raise ValueError("Direct graph edges must not define a condition.")
        return self


class GraphConfiguration(BaseModel):
    """Complete logical graph definition suitable for future adapter layers."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    graph_name: str = Field(..., min_length=1, description="Name of the workflow graph configuration.")
    entry_node_id: str = Field(..., min_length=1, description="Node at which workflow execution begins.")
    terminal_node_ids: list[str] = Field(..., min_length=1, description="Nodes that complete workflow execution.")
    nodes: list[GraphNode] = Field(..., min_length=1, description="Logical nodes in the workflow.")
    edges: list[GraphEdge] = Field(default_factory=list, description="Directed logical edges connecting workflow nodes.")

    @model_validator(mode="after")
    def validate_graph_references(self) -> "GraphConfiguration":
        """Ensure node identifiers and edge references form a valid graph contract."""
        node_ids = [node.node_id for node in self.nodes]
        if len(node_ids) != len(set(node_ids)):
            raise ValueError("Graph node identifiers must be unique.")
        known_node_ids = set(node_ids)
        if self.entry_node_id not in known_node_ids:
            raise ValueError("entry_node_id must reference a configured node.")
        if not set(self.terminal_node_ids).issubset(known_node_ids):
            raise ValueError("terminal_node_ids must reference configured nodes.")
        for edge in self.edges:
            if edge.source_node_id not in known_node_ids or edge.target_node_id not in known_node_ids:
                raise ValueError("Graph edges must reference configured nodes.")
        return self


class GraphBuilder:
    """Build the static logical graph for the multi-agent decision workflow.

    This builder contains no LangGraph types or APIs. A future integration layer
    can translate the returned nodes and edges directly into an executable graph
    while preserving the workflow's clean architecture boundaries.
    """

    def build(self) -> GraphConfiguration:
        """Build and return the complete framework-neutral graph configuration.

        Returns:
            A validated graph configuration describing all workflow nodes and
            logical direct or conditional transitions.

        Raises:
            RuntimeError: If graph configuration construction unexpectedly fails.
        """
        logger.info("Building framework-neutral workflow graph configuration")
        try:
            configuration = GraphConfiguration(
                graph_name="retail_decision_intelligence_workflow",
                entry_node_id="dataset_understanding",
                terminal_node_ids=["decision_intelligence"],
                nodes=self._build_nodes(),
                edges=self._build_edges(),
            )
            logger.info(
                "Built workflow graph configuration",
                extra={"nodes": len(configuration.nodes), "edges": len(configuration.edges)},
            )
            return configuration
        except Exception as exc:  # pragma: no cover - defensive configuration boundary
            logger.exception("Workflow graph configuration build failed", exc_info=exc)
            raise RuntimeError("Failed to build workflow graph configuration") from exc

    def _build_nodes(self) -> list[GraphNode]:
        """Define all fixed workflow nodes and their shared-state contracts."""
        return [
            GraphNode(
                node_id="dataset_understanding",
                display_name="Dataset Understanding",
                node_type="service",
                description="Builds the deterministic dataset profile and readiness context.",
                reads_state=["dataset_metadata", "validation_report"],
                writes_state=["dataset_profile", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="analytics_engine",
                display_name="Analytics Engine",
                node_type="service",
                description="Produces the unified deterministic analytics report.",
                reads_state=["dataset_metadata", "dataset_profile", "validation_report"],
                writes_state=["analytics_report", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="task_planner",
                display_name="Task Planner",
                node_type="planner",
                description="Determines which specialized agents should be activated.",
                reads_state=["dataset_profile", "validation_report", "analytics_report"],
                writes_state=["active_agents", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="data_analyst_agent",
                display_name="Data Analyst Agent",
                node_type="agent",
                description="Interprets core data patterns and analytical findings.",
                reads_state=["dataset_profile", "validation_report", "analytics_report", "shared_observations"],
                writes_state=["agent_outputs", "shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="business_analyst_agent",
                display_name="Business Analyst Agent",
                node_type="agent",
                description="Transforms analytics findings into business-performance insights.",
                reads_state=["dataset_profile", "analytics_report", "shared_observations"],
                writes_state=["agent_outputs", "shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="marketing_intelligence_agent",
                display_name="Marketing Intelligence Agent",
                node_type="agent",
                description="Generates customer, segment, and market-focused intelligence.",
                reads_state=["dataset_profile", "analytics_report", "shared_observations"],
                writes_state=["agent_outputs", "shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="risk_assessment_agent",
                display_name="Risk Assessment Agent",
                node_type="agent",
                description="Assesses data, operational, and business-risk implications.",
                reads_state=["dataset_profile", "validation_report", "analytics_report", "shared_observations"],
                writes_state=["agent_outputs", "shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="ml_engineer_agent",
                display_name="ML Engineer Agent",
                node_type="agent",
                description="Assesses predictive-modeling readiness and ML opportunities.",
                reads_state=["dataset_profile", "validation_report", "analytics_report", "shared_observations"],
                writes_state=["agent_outputs", "shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="collaborative_reasoning",
                display_name="Collaborative Reasoning",
                node_type="collaboration",
                description="Synthesizes specialized agent outputs into shared multi-agent findings.",
                reads_state=["agent_outputs", "shared_observations", "confidence_scores"],
                writes_state=["shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="evidence_verification",
                display_name="Evidence Verification",
                node_type="verification",
                description="Validates that recommendations are supported by available evidence.",
                reads_state=["analytics_report", "agent_outputs", "shared_observations", "confidence_scores"],
                writes_state=["shared_observations", "confidence_scores", "execution_history", "errors"],
            ),
            GraphNode(
                node_id="decision_intelligence",
                display_name="Decision Intelligence",
                node_type="decision",
                description="Produces final prioritized, evidence-backed recommendations.",
                reads_state=["dataset_profile", "analytics_report", "agent_outputs", "shared_observations", "confidence_scores"],
                writes_state=["final_recommendations", "execution_history", "errors"],
            ),
        ]

    def _build_edges(self) -> list[GraphEdge]:
        """Define direct setup flow, conditional agent fan-out, and convergence."""
        agent_edges = [
            GraphEdge(
                source_node_id="task_planner",
                target_node_id=node_id,
                transition_type="conditional",
                condition=f"{agent_name} is included in the TaskPlanner execution plan.",
                description=f"Route to {agent_name} only when the planner activates it.",
            )
            for node_id, agent_name in (
                ("data_analyst_agent", "DataAnalystAgent"),
                ("business_analyst_agent", "BusinessAnalystAgent"),
                ("marketing_intelligence_agent", "MarketingIntelligenceAgent"),
                ("risk_assessment_agent", "RiskAssessmentAgent"),
                ("ml_engineer_agent", "MLEngineerAgent"),
            )
        ]
        convergence_edges = [
            GraphEdge(
                source_node_id=node_id,
                target_node_id="collaborative_reasoning",
                transition_type="direct",
                description="Contribute the agent output to collaborative multi-agent reasoning.",
            )
            for node_id in (
                "data_analyst_agent",
                "business_analyst_agent",
                "marketing_intelligence_agent",
                "risk_assessment_agent",
                "ml_engineer_agent",
            )
        ]
        return [
            GraphEdge(
                source_node_id="dataset_understanding",
                target_node_id="analytics_engine",
                transition_type="direct",
                description="Run analytics after the dataset profile is available.",
            ),
            GraphEdge(
                source_node_id="analytics_engine",
                target_node_id="task_planner",
                transition_type="direct",
                description="Plan specialized work after analytics results are available.",
            ),
            *agent_edges,
            *convergence_edges,
            GraphEdge(
                source_node_id="collaborative_reasoning",
                target_node_id="evidence_verification",
                transition_type="direct",
                description="Verify synthesized findings before final decision intelligence.",
            ),
            GraphEdge(
                source_node_id="evidence_verification",
                target_node_id="decision_intelligence",
                transition_type="direct",
                description="Generate final recommendations from verified evidence.",
            ),
        ]
