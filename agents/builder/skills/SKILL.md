---
name: cab_runbook_builder
description: Format and validate an audit-ready SAP Change Advisory Board (CAB) runbook in Markdown.
---

# CAB Runbook Builder Skill

Transform approved `research_findings` into an executive, audit-ready Markdown CAB runbook containing these exact required headings:
- `## Executive Summary`
- `## Blast Radius & Affected Systems`
- `## Compliance & Approvals`
- `## Cutover Plan`
- `## Rollback Plan`
- `## Post-Implementation Verification`

Run `validate_runbook` on your draft before returning the final response.
