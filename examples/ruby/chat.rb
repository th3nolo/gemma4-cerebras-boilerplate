# Ruby on Cerebras via ruby-openai.  gem install ruby-openai && ruby chat.rb
require "openai"

model = ENV.fetch("CEREBRAS_MODEL", "gemma-4-31b") # 404 until live; try gpt-oss-120b

client = OpenAI::Client.new(
  access_token: ENV.fetch("CEREBRAS_API_KEY"),
  uri_base: "https://api.cerebras.ai/v1" # point at Cerebras
)

response = client.chat(parameters: {
  model: model,
  messages: [{ role: "user", content: "Hello from Cerebras" }]
})

puts response.dig("choices", 0, "message", "content")
