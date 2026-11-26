# Installation & Deployment Guide

This guide details local installation, virtual environment setup, Ollama LLM setup, and Docker container deployment.

---

## 1. Prerequisites

- **OS**: Windows 10/11, macOS, or Linux
- **Python**: Version 3.11+
- **Docker**: Docker Desktop 4.20+ with Docker Compose v2
- **Ollama**: Local Ollama server installed from [ollama.com](https://ollama.com/download)

---

## 2. Local Python Environment Setup

```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment (Windows)
.venv\Scripts\Activate.ps1

# Install requirements
pip install -r requirements.txt
```

---

## 3. Ollama Local LLM Configuration

1. Start local Ollama service:
   ```powershell
   ollama serve
   ```
2. Pull the default 3B Instruct model:
   ```powershell
   ollama pull llama3.2:3b
   ```
3. Verify endpoint response at `http://localhost:11434/api/tags`.

---

## 4. Launching Applications

### Option A: Local Development Server

```powershell
# Terminal 1: FastAPI Backend
$env:PYTHONPATH="."
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2: Streamlit Frontend
$env:PYTHONPATH="."
streamlit run frontend/app.py --server.port 8501
```

### Option B: Docker Compose Containerization

```bash
docker compose up --build -d
```

- Streamlit UI: `http://localhost:8501`
- FastAPI OpenAPI Docs: `http://localhost:8000/docs`
