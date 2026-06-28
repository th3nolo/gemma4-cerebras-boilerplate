"""LlamaIndex Cerebras LLM.  pip install llama-index-llms-cerebras"""
import os
from llama_index.llms.cerebras import Cerebras

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

llm = Cerebras(
    model=MODEL,
    api_key=os.environ["CEREBRAS_API_KEY"],
)
print(llm.complete("Say hi in 3 words."))
