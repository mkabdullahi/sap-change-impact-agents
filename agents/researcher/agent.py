import pathlib

from google.adk.agents import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.skill_toolset import SkillToolset

from shared.llm_factory import create_llm

skill_dir = pathlib.Path(__file__).parent / "skills"
researcher_skill = load_skill_from_dir(skill_dir)
researcher_toolset = SkillToolset(skills=[researcher_skill])

researcher = Agent(
    name="researcher",
    model=create_llm(),
    instruction="""
    You are a senior SAP/ERP Change-Impact Architect.
    Analyze the requested ERP transport/API change thoroughly, using your skill tools when JSON payloads are provided.
    Cover: blast radius, downstream consumers by tier, compliance flags (SOX/GDPR), breaking change risks, and rollback readiness.
    If prior judge feedback exists in the conversation, fix every single gap mentioned.
    """,
    tools=[researcher_toolset],
)

root_agent = researcher
