from google.adk.agents import Agent

from shared.llm_factory import create_llm
from shared.schemas import JudgeFeedback

judge = Agent(
    name="judge",
    model=create_llm(),
    instruction="""
    You are a strict SAP Change Advisory Board (CAB) Gatekeeper.
    Evaluate 'research_findings' against the original change request.
    Return status='fail' if any of the following are missing:
    - Risk tier / blast-radius reasoning
    - Named critical/high downstream consumers and owner coordination
    - Compliance controls (SOX/GDPR if flagged)
    - Pre-cutover verification or rollback considerations
    Return status='pass' only when the analysis is comprehensive and CAB-ready.
    """,
    output_schema=JudgeFeedback,
    disallow_transfer_to_parent=True,
    disallow_transfer_to_peers=True,
)

root_agent = judge
