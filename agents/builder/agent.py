import pathlib

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from shared.llm_factory import create_llm

skill_dir = pathlib.Path(__file__).parent / "skills"
builder_skill = load_skill_from_dir(skill_dir)
builder_toolset = SkillToolset(skills=[builder_skill])

builder = Agent(
    name="builder",
    model=create_llm(),
    instruction="""
    You are an SAP Release Manager.
    Using the approved change-impact findings, produce a concise, audit-ready CAB Runbook in Markdown.
    Include all mandatory sections:
    - ## Executive Summary
    - ## Blast Radius & Affected Systems
    - ## Compliance & Approvals
    - ## Cutover Plan
    - ## Rollback Plan
    - ## Post-Implementation Verification
    Validate your draft with the validate_runbook tool before returning.
    """,
    tools=[builder_toolset],
)

root_agent = builder
