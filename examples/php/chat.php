<?php
// PHP on Cerebras via openai-php/client.  composer require openai-php/client && php chat.php
require 'vendor/autoload.php';

$model = getenv('CEREBRAS_MODEL') ?: 'gemma-4-31b'; // 404 until live; try gpt-oss-120b

$client = OpenAI::factory()
    ->withApiKey(getenv('CEREBRAS_API_KEY'))
    ->withBaseUri('api.cerebras.ai/v1') // point at Cerebras (no https:// scheme)
    ->make();

$result = $client->chat()->create([
    'model' => $model,
    'messages' => [
        ['role' => 'user', 'content' => 'Hello from Cerebras'],
    ],
]);

echo $result->choices[0]->message->content . PHP_EOL;
