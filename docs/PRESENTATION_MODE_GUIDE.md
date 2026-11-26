# Presentation Mode & Demo Execution Manual

This guide describes how to run **Presentation Mode** during live demonstrations, academic reviews, or commercial presentations.

---

## 1. Triggering Presentation Mode

1. Open the Streamlit frontend (`http://localhost:8501`).
2. Navigate to **🤖 AI Mission Control & Live Experience Studio**.
3. Click the **"▶ Run Live Demo Mode"** button.

---

## 2. Automated Demonstration Sequence

When Presentation Mode is activated:

1. **Dataset Auto-Load**: The framework automatically selects the target retail benchmark dataset (`sample_retail_test.csv`).
2. **12-Stage Pipeline Execution**: The 12-stage visual pipeline updates stage-by-stage from `Upload` to `Executive Report`.
3. **Live Agent Collaboration**: The Multi-Agent Dialogue thread updates with agent findings from Data Analyst, Business Analyst, Risk Assessment, and Marketing Intelligence agents.
4. **Local LLM Inference**: The Local Ollama telemetry panel displays real token usage (`294` prompt tokens, `186` completion tokens) and execution latency ($35.3\text{s}$).
5. **Report Synthesis & Balloons**: Streamlit balloons trigger automatically upon successful completion, redirecting to the Executive Decision Center report.
