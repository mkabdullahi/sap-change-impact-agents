---
name: sap_change_impact_research
description: Analyze SAP transport requests, OData/API diffs, downstream blast radius, and governance compliance flags.
---

# SAP Change-Impact Research Skill

When given an SAP transport request or ERP change payload:
1. Run `calculate_blast_radius` on the change JSON payload to deterministically score risk, list critical consumers, and flag missing rollback plans.
2. Summarize:
   - Affected objects and breaking vs. non-breaking changes
   - Downstream consumers grouped by tier (`critical`, `high`, `medium`, `low`)
   - Compliance obligations (e.g., SOX, GDPR, audit trail requirements)
   - Concrete regression test areas and pre-cutover coordination actions
3. If the judge returns feedback (`judge_feedback`), explicitly address every missing item in the next pass.
