# Retail AI Multi-Agent Decision Intelligence Framework

[![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32.0-FF4B4B.svg)](https://streamlit.io/)
[![Ollama](https://img.shields.io/badge/Ollama-Local_Llama_3.2_3B-black.svg)](https://ollama.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An enterprise-grade, deterministic, multi-agent AI platform for commercial retail decision intelligence. The framework integrates deterministic Pandas/Numpy statistical profiling, 6 specialized domain agents, Knowledge Fusion conflict mediation, evidence grounding verification, and a local **Llama 3.2 3B** LLM reasoning pipeline.

---

## 🌟 Key Features

1. **Deterministic Analytics Engine**: Statistical profiling, correlation matrices, outlier detection, and missing value checks without LLM hallucination risk.
2. **6 Specialized AI Agents**:
   - `DatasetUnderstandingAgent`: Domain & schema inference.
   - `DataAnalystAgent`: Correlation mining & descriptive statistics.
   - `BusinessAnalystAgent`: Unit economics & revenue optimization.
   - `MarketingIntelligenceAgent`: Campaign lift & customer segmentation.
   - `RiskAssessmentAgent`: Gross margin volatility & stockout risk.
   - `MLEngineerAgent`: Feature importance & demand forecasting models.
3. **Knowledge Fusion & Conflict Mediator**: Mediates competing agent proposals (e.g. Marketing vs Risk discount trade-offs) using empirical confidence weights.
4. **Local LLM Intelligence Layer**: Provider-agnostic abstraction powered locally by **Ollama (`llama3.2:3b`)**.
5. **Hallucination Guard**: Scans LLM outputs against an empirical `EvidenceRegistry` and rejects ungrounded numerical claims.
6. **Executive Decision Center**: 3-Phase Strategic Implementation Roadmap (Days 1–30, 31–90, 91–180) and multi-format exports (`.md`, `.json`, `.csv`, `.html`).
7. **Real-Time AI Mission Control**: Live 12-stage pipeline visualizer, streaming log bus, agent cards, and LLM transparency telemetry.

---

## 🚀 Quick Start with Docker

```bash
# Clone repository
git clone https://github.com/retail-ai/decision-framework.git
cd Retail-AI-Decision-Framework

# Ensure local Ollama is running with Llama 3.2 3B
ollama run llama3.2:3b

# Launch Backend & Frontend with Docker Compose
docker compose up --build
```

Access the applications at:
- **Streamlit Frontend**: `http://localhost:8501`
- **FastAPI Documentation**: `http://localhost:8000/docs`

---

## 📁 Repository Structure

```
Retail-AI-Decision-Framework/
├── agents/                     # 6 Specialized Domain Agents & CEO Agent
├── analytics/                  # Deterministic Profiling & Statistics Engine
├── app/                        # FastAPI REST API & LLM Subsystem
│   ├── api/v1/endpoints/      # API Routes (/workflow, /datasets)
│   ├── llm/                    # Provider Abstraction, Prompts, Parser, Validation, Orchestrator
│   └── services/               # WorkflowService & ExportService
├── domain/                     # Pydantic Schemas & Domain Models
├── frontend/                   # Streamlit Mission Control & Decision Center UI
├── docs/                       # Comprehensive Product & Research Documentation
├── tests/                      # Automated Unit & Integration Test Suite
├── Dockerfile                  # FastAPI Backend Image
├── Dockerfile.frontend         # Streamlit Frontend Image
└── docker-compose.yml          # Container Orchestration
```

---

## 📄 Documentation

- [**Installation Guide**](docs/INSTALLATION_GUIDE.md): Local environment and Docker setup instructions.
- [**Developer Guide**](docs/DEVELOPER_GUIDE.md): Architecture, API contracts, and custom agent development.
- [**User Guide**](docs/USER_GUIDE.md): End-user manual for dataset uploading and report interpretation.
- [**Architecture Guide**](docs/ARCHITECTURE_GUIDE.md): Technical deep dive into system design and state machine.
- [**Research Assets & Diagrams**](docs/RESEARCH_ASSETS.md): IEEE methodology diagrams, sequence diagrams, component diagrams, deployment diagrams, and experimental setup evaluation tables.

---

## 🛡️ License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
