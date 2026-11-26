"""
Centralized configuration constants for the Streamlit frontend.
"""

from __future__ import annotations

import os

# Application Metadata
APP_NAME: str = "Retail Multi-Agent Decision Intelligence Platform"
APP_VERSION: str = "1.0.0"
APP_TAGLINE: str = "Collaborative Multi-Agent AI Framework for Explainable Retail Analytics"

# Backend API Configuration
DEFAULT_API_BASE_URL: str = os.getenv("API_BASE_URL", "http://127.0.0.1:8000/api/v1")
API_TIMEOUT_SECONDS: int = 30

# File Upload Configuration
SUPPORTED_FILE_EXTENSIONS: list[str] = [".csv", ".xlsx", ".xls"]
MAX_FILE_SIZE_MB: int = 500

# Agent System Metadata Registry
AGENT_METADATA: dict[str, dict[str, str]] = {
    "DatasetUnderstandingAgent": {
        "name": "Dataset Understanding Agent",
        "icon": "🔍",
        "role": "Structural profiling, schema inference, business domain categorization",
        "badge_color": "#3B82F6",
    },
    "DataAnalystAgent": {
        "name": "Data Analyst Agent",
        "icon": "📊",
        "role": "Statistical analysis, correlation mining, numerical trend detection",
        "badge_color": "#00E5FF",
    },
    "BusinessAnalystAgent": {
        "name": "Business Analyst Agent",
        "icon": "💼",
        "role": "KPI formulation, unit economics, operational performance analysis",
        "badge_color": "#10B981",
    },
    "MarketingIntelligenceAgent": {
        "name": "Marketing Intelligence Agent",
        "icon": "🎯",
        "role": "Customer segment profiling, campaign performance, conversion lift",
        "badge_color": "#EC4899",
    },
    "RiskAssessmentAgent": {
        "name": "Risk Assessment Agent",
        "icon": "🛡️",
        "role": "Revenue volatility analysis, inventory stockout risk, anomaly detection",
        "badge_color": "#F59E0B",
    },
    "MLEngineerAgent": {
        "name": "ML Engineer Agent",
        "icon": "⚙️",
        "role": "Predictive modeling, anomaly scoring, feature importance ranking",
        "badge_color": "#8B5CF6",
    },
    "TaskPlanner": {
        "name": "Task Planner & Orchestrator",
        "icon": "🧩",
        "role": "Execution graph routing, task decomposition, agent synchronization",
        "badge_color": "#6366F1",
    },
    "DecisionIntelligenceAgent": {
        "name": "Decision Intelligence Agent (CEO)",
        "icon": "👑",
        "role": "Knowledge fusion, conflict resolution, executive business report synthesis",
        "badge_color": "#F59E0B",
    },
}

# Navigation Pages Map
NAVIGATION_PAGES: list[str] = [
    "Home",
    "Dataset Upload",
    "Analytics",
    "Dashboard",
    "AI Agents",
    "Executive Report",
    "Export",
    "Settings",
]
