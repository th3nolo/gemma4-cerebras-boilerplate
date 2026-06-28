"""Pydantic AI with the Cerebras provider.  pip install "pydantic-ai-slim[cerebras]" """
import os
from pydantic_ai import Agent
from pydantic_ai.models.cerebras import CerebrasModel
from pydantic_ai.providers.cerebras import CerebrasProvider

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

model = CerebrasModel(
    MODEL,
    provider=CerebrasProvider(api_key=os.environ["CEREBRAS_API_KEY"]),
)
agent = Agent(model)
# With the full `pip install pydantic-ai` you can shortcut to Agent(f"cerebras:{MODEL}").
print(agent.run_sync("Say hi in 3 words.").output)
