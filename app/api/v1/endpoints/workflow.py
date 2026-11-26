"""
FastAPI router for Workflow & Multi-Agent Decision Intelligence endpoints.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, File, UploadFile, status

from app.schemas.workflow import (
    AnalyzeRequest,
    AnalyzeResponse,
    DatasetUploadResponse,
    ExecutiveReportResponse,
    WorkflowExecuteRequest,
    WorkflowStatusResponse,
)
from app.services.workflow_service import WorkflowService

workflow_router = APIRouter()

# Global singleton service instance for in-memory session persistence
_workflow_service = WorkflowService()


def get_workflow_service() -> WorkflowService:
    """Dependency injection provider for WorkflowService."""
    return _workflow_service


@workflow_router.post(
    "/upload-dataset",
    response_model=DatasetUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload a dataset file",
    description="Upload a CSV or Excel file for decision intelligence analytics.",
)
async def upload_dataset(
    file: UploadFile = File(...),
    service: WorkflowService | None = Depends(get_workflow_service),
) -> DatasetUploadResponse:
    """Upload dataset file and return structured dataset identity metadata."""
    srv = service if isinstance(service, WorkflowService) else get_workflow_service()
    return await srv.upload_dataset(file)


@workflow_router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_200_OK,
    summary="Analyze and profile dataset",
    description="Run dataset understanding and deterministic analytics engine.",
)
async def analyze_dataset(
    body: AnalyzeRequest,
    service: WorkflowService | None = Depends(get_workflow_service),
) -> AnalyzeResponse:
    """Run deterministic profiling and analytics engine on uploaded dataset."""
    srv = service if isinstance(service, WorkflowService) else get_workflow_service()
    return srv.analyze_dataset(
        dataset_id=body.dataset_id,
        file_path=body.file_path,
        dataset_name=body.dataset_name,
    )


@workflow_router.post(
    "/execute-workflow",
    response_model=WorkflowStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute multi-agent workflow",
    description="Trigger end-to-end multi-agent workflow decision pipeline.",
)
async def execute_workflow(
    body: WorkflowExecuteRequest,
    service: WorkflowService | None = Depends(get_workflow_service),
) -> WorkflowStatusResponse:
    """Trigger full multi-agent framework execution from dataset to decision report."""
    srv = service if isinstance(service, WorkflowService) else get_workflow_service()
    return await srv.execute_workflow(
        dataset_id=body.dataset_id,
        file_path=body.file_path,
        dataset_name=body.dataset_name,
        description=body.description,
    )


@workflow_router.get(
    "/workflow/{workflow_id}",
    response_model=WorkflowStatusResponse,
    status_code=status.HTTP_200_OK,
    summary="Get workflow status",
    description="Retrieve execution status, active agents, and audit logs.",
)
async def get_workflow_status(
    workflow_id: str,
    service: WorkflowService | None = Depends(get_workflow_service),
) -> WorkflowStatusResponse:
    """Retrieve audit trail and status for an executed workflow."""
    srv = service if isinstance(service, WorkflowService) else get_workflow_service()
    return srv.get_workflow_status(workflow_id)


@workflow_router.get(
    "/report/{workflow_id}",
    response_model=ExecutiveReportResponse,
    status_code=status.HTTP_200_OK,
    summary="Get executive decision report",
    description="Retrieve final consolidated decision report and CEO recommendations.",
)
async def get_executive_report(
    workflow_id: str,
    service: WorkflowService | None = Depends(get_workflow_service),
) -> ExecutiveReportResponse:
    """Retrieve final decision intelligence report for a completed workflow."""
    srv = service if isinstance(service, WorkflowService) else get_workflow_service()
    return srv.get_executive_report(workflow_id)
