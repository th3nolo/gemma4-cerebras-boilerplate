// Official Cerebras Cloud SDK.  npm i @cerebras/cerebras_cloud_sdk
import Cerebras from '@cerebras/cerebras_cloud_sdk';

const MODEL = process.env.CEREBRAS_MODEL ?? 'gemma-4-31b'; // 404 until live; try gpt-oss-120b

const client = new Cerebras({ apiKey: process.env.CEREBRAS_API_KEY }); // auto-reads env if omitted

const res = await client.chat.completions.create({
  model: MODEL,
  messages: [{ role: 'user', content: 'Hello from Cerebras' }],
});
console.log(res.choices[0].message.content);
