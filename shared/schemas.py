"""Shared Pydantic contracts for SAP change-impact evaluation and CAB runbooks."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class JudgeFeedback(BaseModel):
    status: Literal["pass", "fail"] = Field(
        description="Whether the change-impact analysis is CAB-ready ('pass') or incomplete ('fail')."
    )
    risk_tier: Literal["low", "medium", "high", "critical"] = Field(
        default="medium",
        description="Assessed operational risk tier of the ERP change.",
    )
    feedback: str = Field(
        description="Specific missing dependency, compliance, or rollback details if 'fail'; brief confirmation if 'pass'."
    )


class RunbookSectionCheck(BaseModel):
    success: bool
    missing_sections: list[str] = Field(default_factory=list)
    message: str
