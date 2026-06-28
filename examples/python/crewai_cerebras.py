"""CrewAI routes to Cerebras through its built-in LiteLLM layer.  pip install crewai
The model id MUST be prefixed with `cerebras/`. The key is read from CEREBRAS_API_KEY."""
import os
from crewai import LLM

assert os.environ.get("CEREBRAS_API_KEY"), "set CEREBRAS_API_KEY"
MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

llm = LLM(model=f"cerebras/{MODEL}")
print(llm.call("Say hi in 3 words."))  # normally you'd attach this LLM to an Agent
