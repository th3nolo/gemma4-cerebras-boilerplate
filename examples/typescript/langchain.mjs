// LangChain.js native Cerebras integration.  npm i @langchain/cerebras @langchain/core
import { ChatCerebras } from '@langchain/cerebras';

const MODEL = process.env.CEREBRAS_MODEL ?? 'gemma-4-31b';

const model = new ChatCerebras({
  apiKey: process.env.CEREBRAS_API_KEY, // default; can be omitted
  model: MODEL,
});

const res = await model.invoke('Hello from Cerebras');
console.log(res.content);
