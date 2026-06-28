"""OpenAI SDK against the Cerebras OpenAI-compatible endpoint.  pip install openai"""
import os
from openai import OpenAI

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")

client = OpenAI(
    api_key=os.environ["CEREBRAS_API_KEY"],
    base_url="https://api.cerebras.ai/v1",  # the only change vs normal OpenAI usage
)

resp = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Say hi in 3 words."}],
)
print(resp.choices[0].message.content)
