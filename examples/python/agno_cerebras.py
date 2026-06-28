"""Agno agent on Cerebras.  pip install agno cerebras-cloud-sdk
Note: the model id field is `id` (not `model`)."""
import os
from agno.agent import Agent
from agno.models.cerebras import Cerebras

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

agent = Agent(
    model=Cerebras(id=MODEL, api_key=os.environ["CEREBRAS_API_KEY"]),
    markdown=True,
)
agent.print_response("Say hi in 3 words.")
