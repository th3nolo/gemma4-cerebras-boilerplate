// OpenAI JS SDK pointed at Cerebras.  npm i openai
import OpenAI from 'openai';

const MODEL = process.env.CEREBRAS_MODEL ?? 'gemma-4-31b';

const client = new OpenAI({
  apiKey: process.env.CEREBRAS_API_KEY,   // OpenAI SDK defaults to OPENAI_API_KEY, so set this explicitly
  baseURL: 'https://api.cerebras.ai/v1',  // the only change vs normal OpenAI usage
});

const res = await client.chat.completions.create({
  model: MODEL,
  messages: [{ role: 'user', content: 'Hello from Cerebras' }],
});
console.log(res.choices[0].message.content);
