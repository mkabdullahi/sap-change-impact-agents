"""Deterministic blast-radius calculator for SAP/ERP change payloads."""

from __future__ import annotations

import json
from typing import Any

TIER_WEIGHTS = {"critical": 4, "high": 3, "medium": 2, "low": 1}


def calculate_blast_radius(change_payload_json: str) -> dict[str, Any]:
    """Score operational blast radius and governance gaps for an ERP change."""
    try:
        payload = json.loads(change_payload_json)
    except json.JSONDecodeError as exc:
        return {"success": False, "message": f"Invalid JSON payload: {exc}"}

    consumers = payload.get("downstream_consumers", [])
    score = sum(TIER_WEIGHTS.get(c.get("tier", "low").lower(), 1) for c in consumers)
    if payload.get("change_type") == "breaking_schema_update":
        score += 4
    compliance_flags = payload.get("compliance_flags", [])
    if compliance_flags:
        score += len(compliance_flags) * 2
    rollback_provided = bool(payload.get("rollback_provided", False))
    if not rollback_provided:
        score += 3

    if score >= 15:
        risk_tier = "critical"
    elif score >= 10:
        risk_tier = "high"
    elif score >= 5:
        risk_tier = "medium"
    else:
        risk_tier = "low"

    critical_consumers = [c["system"] for c in consumers if c.get("tier", "").lower() == "critical"]
    gaps = []
    if not rollback_provided:
        gaps.append("Missing rollback procedure for transport request.")
    if payload.get("change_type") == "breaking_schema_update" and critical_consumers:
        gaps.append(
            f"Breaking schema change impacts critical consumers: {', '.join(critical_consumers)}."
        )
    if "SOX_FIN_REPORTING" in compliance_flags:
        gaps.append("SOX sign-off and dual-control approval required prior to production import.")

    return {
        "success": True,
        "transport_id": payload.get("transport_id", "UNKNOWN"),
        "blast_radius_score": score,
        "risk_tier": risk_tier,
        "critical_consumers": critical_consumers,
        "compliance_flags": compliance_flags,
        "gaps": gaps,
    }
