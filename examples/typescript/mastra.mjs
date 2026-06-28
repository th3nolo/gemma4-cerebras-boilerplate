// Mastra agent on Cerebras via its model-router string.  npm i @mastra/core
import { Agent } from '@mastra/core/agent';

const MODEL = process.env.CEREBRAS_MODEL ?? 'gemma-4-31b';

const agent = new Agent({
  name: 'cerebras-agent',
  instructions: 'You are a helpful assistant.',
  model: `cerebras/${MODEL}`, // model-router string; auto-reads CEREBRAS_API_KEY from env
});

const res = await agent.generate('Hello from Cerebras');
console.log(res.text);
