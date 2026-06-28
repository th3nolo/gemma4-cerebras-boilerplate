// Rust on Cerebras via async-openai.
//   cargo new probe && cd probe, copy this as src/main.rs,
//   cargo add async-openai tokio --features tokio/full && cargo run
use async_openai::{
    config::OpenAIConfig,
    types::{ChatCompletionRequestUserMessageArgs, CreateChatCompletionRequestArgs},
    Client,
};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let model = std::env::var("CEREBRAS_MODEL").unwrap_or_else(|_| "gemma-4-31b".to_string());

    let config = OpenAIConfig::new()
        .with_api_base("https://api.cerebras.ai/v1") // point at Cerebras (no /chat/completions)
        .with_api_key(std::env::var("CEREBRAS_API_KEY")?);
    let client = Client::with_config(config);

    let request = CreateChatCompletionRequestArgs::default()
        .model(model)
        .messages([ChatCompletionRequestUserMessageArgs::default()
            .content("Hello from Cerebras")
            .build()?
            .into()])
        .build()?;

    let response = client.chat().create(request).await?;
    println!("{}", response.choices[0].message.content.clone().unwrap_or_default());
    Ok(())
}
