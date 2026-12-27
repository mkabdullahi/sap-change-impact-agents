"""Deterministic validator for SAP CAB runbook Markdown output."""

from __future__ import annotations

from typing import Any

REQUIRED_SECTIONS = [
    "## Executive Summary",
    "## Blast Radius & Affected Systems",
    "## Compliance & Approvals",
    "## Cutover Plan",
    "## Rollback Plan",
    "## Post-Implementation Verification",
]


def validate_runbook(markdown_text: str) -> dict[str, Any]:
    """Verify that the generated CAB runbook includes every mandatory section."""
    missing = [section for section in REQUIRED_SECTIONS if section not in markdown_text]
    if missing:
        return {
            "success": False,
            "missing_sections": missing,
            "message": f"Runbook is missing required sections: {', '.join(missing)}",
        }
    return {
        "success": True,
        "missing_sections": [],
        "message": "Runbook contains all required CAB governance sections.",
    }
