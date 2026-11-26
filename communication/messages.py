"""
Agent Communication Models.

Defines standardized messages exchanged between agents in the
multi-agent decision intelligence framework.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class MessageType(str, Enum):
    OBSERVATION = "observation"
    REQUEST = "request"
    RESPONSE = "response"
    WARNING = "warning"
    ERROR = "error"
    RECOMMENDATION = "recommendation"


class AgentMessage(BaseModel):
    """
    Standard communication object exchanged between agents.
    """

    sender: str = Field(..., description="Source agent")

    receiver: str = Field(..., description="Target agent")

    message_type: MessageType

    title: str

    content: str

    payload: dict[str, Any] = Field(default_factory=dict)

    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0
    )

    timestamp: datetime = Field(default_factory=datetime.utcnow)