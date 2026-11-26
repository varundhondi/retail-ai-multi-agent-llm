# Developer & API Reference Guide

This document provides technical reference for developers maintaining or extending the Retail AI Framework.

---

## 1. REST API Endpoints Reference

### `POST /api/v1/workflow/upload-dataset`
Uploads a retail dataset CSV/Excel file to server storage.
- **Request**: `multipart/form-data` with `file`
- **Response**: `DatasetUploadResponse` (`dataset_id`, `original_filename`, `stored_path`, `size_bytes`)

### `POST /api/v1/workflow/analyze-dataset`
Runs deterministic profiling, data quality checks, and correlation mining.
- **Request**: `AnalyzeRequest` (`dataset_id`, `dataset_name`)
- **Response**: `AnalyzeResponse` (`dimensions`, `domain`, `data_quality_score`, `analyzer_summaries`)

### `POST /api/v1/workflow/execute-workflow`
Executes the full 12-stage multi-agent decision intelligence pipeline.
- **Request**: `WorkflowExecuteRequest` (`dataset_id`, `dataset_name`, `description`)
- **Response**: `WorkflowStatusResponse` (`workflow_id`, `status`, `active_agents`, `execution_history`)

### `GET /api/v1/workflow/report/{workflow_id}`
Retrieves synthesized Executive Decision Intelligence Report.
- **Response**: `ExecutiveReportResponse` (`fusion_summary`, `ceo_recommendations`, `overall_confidence`, `why_explainability`, `llm_transparency`)

---

## 2. LLM Provider Architecture & Extension

To add a custom provider (e.g. Claude or vLLM), implement `ILLMProvider` in `app/llm/providers/`:

```python
from app.llm.interfaces.base_provider import ILLMProvider
from app.llm.models import LLMRequest, LLMResponse

class CustomProvider(ILLMProvider):
    @property
    def provider_name(self) -> str:
        return "custom"

    def generate(self, request: LLMRequest) -> LLMResponse:
        # Custom API request implementation
        ...
```

Register your provider in `app/llm/manager.py`:
```python
manager.register_provider(CustomProvider(config))
```
