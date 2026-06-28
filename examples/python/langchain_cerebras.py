"""LangChain native Cerebras chat model.  pip install langchain-cerebras"""
import os
from langchain_cerebras import ChatCerebras

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

llm = ChatCerebras(
    model=MODEL,
    api_key=os.environ["CEREBRAS_API_KEY"],  # alias for cerebras_api_key; auto-reads env if omitted
)
print(llm.invoke("Say hi in 3 words.").content)
