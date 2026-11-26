"""Visualization endpoint for the FastAPI backend."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, status

from app.core.exceptions import APIException
from app.schemas.visualization import VisualizationRequest, VisualizationResponse
from app.services.visualization_service import VisualizationService
from app.services.workflow_service import WorkflowService

visualization_router = APIRouter()
visualization_service = VisualizationService()


def get_workflow_service() -> WorkflowService:
    """Dependency injection provider for WorkflowService."""
    from app.api.v1.endpoints.workflow import get_workflow_service as _wf_get
    return _wf_get()


@visualization_router.get(
    "/health",
    response_model=dict[str, str],
    status_code=status.HTTP_200_OK,
    summary="Visualization service health",
)
async def visualization_health() -> dict[str, str]:
    """Return the visualization service health status."""
    return {"status": "ok"}


@visualization_router.post(
    "/chart",
    response_model=VisualizationResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Plotly visualization figure",
    description="Generate a JSON-serializable Plotly figure from a dataset.",
)
async def generate_chart(
    body: VisualizationRequest,
    wf_service: WorkflowService | None = Depends(get_workflow_service),
) -> VisualizationResponse:
    """Generate a Plotly chart for an uploaded or target dataset."""
    if not isinstance(wf_service, WorkflowService):
        wf_service = get_workflow_service()

    try:
        df, _ = wf_service._load_dataframe(body.dataset_id, body.file_path)
    except APIException:
        raise
    except Exception as exc:
        raise APIException(f"Failed to load dataset: {exc}", status_code=status.HTTP_400_BAD_REQUEST) from exc

    try:
        fig_dict = visualization_service.render_chart(
            dataframe=df,
            chart_type=body.chart_type,
            column=body.column,
            x_column=body.x_column,
            y_column=body.y_column,
            group_by=body.group_by,
            columns=body.columns,
            values_column=body.values_column,
            names_column=body.names_column,
        )
        return VisualizationResponse(chart_type=body.chart_type, figure=fig_dict)
    except ValueError as exc:
        raise APIException(str(exc), status_code=status.HTTP_400_BAD_REQUEST) from exc
    except Exception as exc:
        raise APIException(f"Visualization generation failed: {exc}", status_code=status.HTTP_500_INTERNAL_SERVER_ERROR) from exc

