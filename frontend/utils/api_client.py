"""
Production-grade HTTP client for interfacing with the FastAPI backend endpoints.
"""

from __future__ import annotations

import json
import logging
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from frontend.utils.constants import API_TIMEOUT_SECONDS, DEFAULT_API_BASE_URL

logger = logging.getLogger(__name__)


class APIClient:
    """HTTP Client wrapper for all Retail Multi-Agent Framework backend endpoints."""

    def __init__(self, base_url: str | None = None) -> None:
        self.base_url = (base_url or DEFAULT_API_BASE_URL).rstrip("/")

    def check_health(self) -> tuple[bool, dict[str, Any]]:
        """Check backend API availability via GET /health/."""
        url = f"{self.base_url}/health/"
        return self._request_json("GET", url)

    def upload_dataset(self, file_bytes: bytes, filename: str, content_type: str = "text/csv") -> tuple[bool, dict[str, Any]]:
        """Upload dataset file via POST /upload/."""
        url = f"{self.base_url}/upload/"
        boundary = "----WebKitFormBoundary7MA4YWxkTrZu0gW"

        body = []
        body.append(f"--{boundary}".encode("utf-8"))
        body.append(f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode("utf-8"))
        body.append(f"Content-Type: {content_type}".encode("utf-8"))
        body.append(b"")
        body.append(file_bytes)
        body.append(f"--{boundary}--".encode("utf-8"))
        body.append(b"")
        payload = b"\r\n".join(body)

        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
        return self._request_json("POST", url, data=payload, headers=headers)

    def validate_dataset(self, dataset_id: str | None = None, file_path: str | None = None) -> tuple[bool, dict[str, Any]]:
        """Validate dataset structure & schema via POST /validate/."""
        url = f"{self.base_url}/validate/"
        params = {}
        if dataset_id:
            params["dataset_id"] = dataset_id
        if file_path:
            params["file_path"] = file_path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        return self._request_json("POST", url)

    def understand_dataset(self, dataset_id: str | None = None, file_path: str | None = None) -> tuple[bool, dict[str, Any]]:
        """Fetch dataset profile & business domain via POST /understand/."""
        url = f"{self.base_url}/understand/"
        params = {}
        if dataset_id:
            params["dataset_id"] = dataset_id
        if file_path:
            params["file_path"] = file_path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        return self._request_json("POST", url)

    def run_eda(self, dataset_id: str | None = None, file_path: str | None = None) -> tuple[bool, dict[str, Any]]:
        """Fetch exploratory data analysis via POST /eda/."""
        url = f"{self.base_url}/eda/"
        params = {}
        if dataset_id:
            params["dataset_id"] = dataset_id
        if file_path:
            params["file_path"] = file_path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        return self._request_json("POST", url)

    def generate_chart(
        self,
        chart_type: str,
        dataset_id: str | None = None,
        file_path: str | None = None,
        column: str | None = None,
        x_column: str | None = None,
        y_column: str | None = None,
        group_by: str | None = None,
        columns: list[str] | None = None,
        values_column: str | None = None,
        names_column: str | None = None,
    ) -> tuple[bool, dict[str, Any]]:
        """Generate Plotly figure dictionary via POST /visualization/chart."""
        url = f"{self.base_url}/visualization/chart"
        payload = {
            "chart_type": chart_type,
            "dataset_id": dataset_id,
            "file_path": file_path,
            "column": column,
            "x_column": x_column,
            "y_column": y_column,
            "group_by": group_by,
            "columns": columns,
            "values_column": values_column,
            "names_column": names_column,
        }
        return self._request_json("POST", url, json_data=payload)

    def analyze_workflow(self, dataset_id: str | None = None, file_path: str | None = None, dataset_name: str = "retail_dataset") -> tuple[bool, dict[str, Any]]:
        """Run deterministic profiling via POST /workflow/analyze."""
        url = f"{self.base_url}/workflow/analyze"
        payload = {
            "dataset_id": dataset_id,
            "file_path": file_path,
            "dataset_name": dataset_name,
        }
        return self._request_json("POST", url, json_data=payload)

    def execute_workflow(
        self,
        dataset_id: str | None = None,
        file_path: str | None = None,
        dataset_name: str = "retail_dataset",
        description: str = "Multi-agent retail analytics workflow",
    ) -> tuple[bool, dict[str, Any]]:
        """Trigger multi-agent workflow execution via POST /workflow/execute-workflow."""
        url = f"{self.base_url}/workflow/execute-workflow"
        payload = {
            "dataset_id": dataset_id,
            "file_path": file_path,
            "dataset_name": dataset_name,
            "description": description,
        }
        return self._request_json("POST", url, json_data=payload)

    def get_workflow_status(self, workflow_id: str) -> tuple[bool, dict[str, Any]]:
        """Fetch audit trail and active status via GET /workflow/workflow/{workflow_id}."""
        url = f"{self.base_url}/workflow/workflow/{workflow_id}"
        return self._request_json("GET", url)

    def get_executive_report(self, workflow_id: str) -> tuple[bool, dict[str, Any]]:
        """Fetch final decision intelligence report via GET /workflow/report/{workflow_id}."""
        url = f"{self.base_url}/workflow/report/{workflow_id}"
        return self._request_json("GET", url)

    def _request_json(
        self,
        method: str,
        url: str,
        data: bytes | None = None,
        json_data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[bool, dict[str, Any]]:
        """Execute HTTP request and return (success, payload_or_error_dict)."""
        req_headers = headers.copy() if headers else {}

        if json_data is not None:
            data = json.dumps(json_data).encode("utf-8")
            req_headers["Content-Type"] = "application/json"

        request = urllib.request.Request(url=url, data=data, headers=req_headers, method=method)

        try:
            with urllib.request.urlopen(request, timeout=API_TIMEOUT_SECONDS) as response:
                resp_bytes = response.read()
                resp_json = json.loads(resp_bytes.decode("utf-8")) if resp_bytes else {}
                return True, resp_json
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8") if hasattr(exc, "read") else ""
            try:
                err_json = json.loads(err_body)
            except Exception:
                err_json = {"error": f"HTTP {exc.code}: {exc.reason}", "details": err_body}
            return False, err_json
        except urllib.error.URLError as exc:
            return False, {"error": f"Connection refused to backend API: {exc.reason}"}
        except Exception as exc:
            return False, {"error": f"Request failed: {exc}"}
