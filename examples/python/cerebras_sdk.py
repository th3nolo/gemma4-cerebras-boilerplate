"""Official Cerebras Cloud SDK.  pip install cerebras-cloud-sdk"""
import os
from cerebras.cloud.sdk import Cerebras

MODEL = os.getenv("CEREBRAS_MODEL", "gemma-4-31b")  # 404 until Gemma 4 is live; try gpt-oss-120b

client = Cerebras(api_key=os.environ["CEREBRAS_API_KEY"])  # auto-reads the env var if omitted

resp = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Say hi in 3 words."}],
)
print(resp.choices[0].message.content)
