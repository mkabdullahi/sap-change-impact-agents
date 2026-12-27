import json
import os
from collections.abc import AsyncGenerator

from google.adk.agents import BaseAgent, LoopAgent, SequentialAgent
from google.adk.agents.callback_context import CallbackContext
from google.adk.agents.invocation_context import InvocationContext
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.events import Event, EventActions

from shared.authenticated_httpx import create_authenticated_client


def create_save_output_callback(key: str):
    """Save the agent's latest text response into ADK session state."""

    def callback(callback_context: CallbackContext, **kwargs) -> None:
        ctx = callback_context
        for event in reversed(ctx.session.events):
            if event.author == ctx.agent_name and event.content and event.content.parts:
                text = event.content.parts[0].text
                if text:
                    if key == "judge_feedback" and text.strip().startswith("{"):
                        try:
                            ctx.state[key] = json.loads(text)
                        except json.JSONDecodeError:
                            ctx.state[key] = text
                    else:
                        ctx.state[key] = text
                    return

    return callback


RESEARCHER_URL = os.environ.get(
    "RESEARCHER_AGENT_CARD_URL", "http://localhost:8001/a2a/agent/.well-known/agent-card.json"
)
JUDGE_URL = os.environ.get(
    "JUDGE_AGENT_CARD_URL", "http://localhost:8002/a2a/agent/.well-known/agent-card.json"
)
BUILDER_URL = os.environ.get(
    "BUILDER_AGENT_CARD_URL", "http://localhost:8003/a2a/agent/.well-known/agent-card.json"
)

researcher = RemoteA2aAgent(
    "researcher",
    agent_card=RESEARCHER_URL,
    httpx_client=create_authenticated_client(RESEARCHER_URL),
    after_agent_callback=create_save_output_callback("research_findings"),
)

judge = RemoteA2aAgent(
    "judge",
    agent_card=JUDGE_URL,
    httpx_client=create_authenticated_client(JUDGE_URL),
    after_agent_callback=create_save_output_callback("judge_feedback"),
)

builder = RemoteA2aAgent(
    "builder",
    agent_card=BUILDER_URL,
    httpx_client=create_authenticated_client(BUILDER_URL),
)


class EscalationChecker(BaseAgent):
    name: str = "escalation_checker"
    description: str = "Escalates out of the quality loop when the judge returns status='pass'."

    async def _run_async_impl(self, ctx: InvocationContext) -> AsyncGenerator[Event, None]:
        feedback = ctx.session.state.get("judge_feedback")
        is_pass = (
            (isinstance(feedback, dict) and feedback.get("status") == "pass")
            or (isinstance(feedback, str) and '"status": "pass"' in feedback)
        )
        if is_pass:
            yield Event(author=self.name, actions=EventActions(escalate=True))
        else:
            yield Event(author=self.name)


review_loop = LoopAgent(
    name="change_impact_review_loop",
    sub_agents=[researcher, judge, EscalationChecker()],
    max_iterations=3,
)

root_agent = SequentialAgent(
    name="sap_change_impact_pipeline",
    sub_agents=[review_loop, builder],
)
