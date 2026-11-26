"""
UI formatting and utility helper functions for the Streamlit frontend.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def format_bytes(size_bytes: int | float | None) -> str:
    """Format size in bytes into human-readable string (KB, MB, GB)."""
    if size_bytes is None:
        return "0 B"
    size = float(size_bytes)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if abs(size) < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"


def format_percentage(value: float | None, precision: int = 1) -> str:
    """Format float value (0.0 to 1.0 or 0 to 100) into a clean percentage string."""
    if value is None:
        return "N/A"
    val = float(value)
    if val <= 1.0 and val > 0.0:
        val *= 100.0
    return f"{val:.{precision}f}%"


def format_timestamp(iso_str: str | None = None) -> str:
    """Format ISO 8601 timestamp string into readable date/time format."""
    if not iso_str:
        return datetime.now(timezone.utc).strftime("%b %d, %Y - %H:%M:%S UTC")
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        return dt.strftime("%b %d, %Y - %H:%M:%S UTC")
    except Exception:
        return str(iso_str)


def truncate_text(text: str, max_chars: int = 100) -> str:
    """Truncate text string with ellipsis if it exceeds max_chars."""
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3] + "..."


def get_confidence_badge_color(confidence: float | int | None) -> str:
    """Return badge color token based on confidence percentage threshold."""
    if confidence is None:
        return "#9CA3AF"
    conf = float(confidence)
    if conf <= 1.0:
        conf *= 100.0
    if conf >= 85.0:
        return "#10B981"  # Emerald
    if conf >= 65.0:
        return "#F59E0B"  # Amber
    return "#EF4444"      # Rose
