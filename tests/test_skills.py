import pathlib

from agents.builder.skills.scripts.validate_runbook import REQUIRED_SECTIONS, validate_runbook
from agents.researcher.skills.scripts.blast_radius import calculate_blast_radius

FIXTURE = pathlib.Path(__file__).parent.parent / "fixtures" / "sample_transport_change.json"


def test_calculate_blast_radius_flags_critical_gaps():
    result = calculate_blast_radius(FIXTURE.read_text(encoding="utf-8"))
    assert result["success"] is True
    assert result["risk_tier"] == "critical"
    assert "SAP_CPI_BILLING_FLOW" in result["critical_consumers"]
    assert any("rollback" in gap.lower() for gap in result["gaps"])
    assert any("sox" in gap.lower() for gap in result["gaps"])


def test_calculate_blast_radius_invalid_json():
    result = calculate_blast_radius("{bad json")
    assert result["success"] is False


def test_validate_runbook_passes_when_complete():
    doc = "\n\n".join(f"{section}\nDetails." for section in REQUIRED_SECTIONS)
    result = validate_runbook(doc)
    assert result["success"] is True
    assert result["missing_sections"] == []


def test_validate_runbook_detects_missing_sections():
    result = validate_runbook("## Executive Summary\nOnly one section.")
    assert result["success"] is False
    assert "## Rollback Plan" in result["missing_sections"]
