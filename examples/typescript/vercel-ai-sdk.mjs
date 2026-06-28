// Vercel AI SDK + Cerebras provider.  npm i ai @ai-sdk/cerebras
import { createCerebras } from '@ai-sdk/cerebras';
import { generateText } from 'ai';

const MODEL = process.env.CEREBRAS_MODEL ?? 'gemma-4-31b';

const cerebras = createCerebras({ apiKey: process.env.CEREBRAS_API_KEY ?? '' });

const { text } = await generateText({
  model: cerebras(MODEL),
  prompt: 'Hello from Cerebras',
});
console.log(text);
