// Go on Cerebras via sashabaranov/go-openai.
//   go mod init probe && go get github.com/sashabaranov/go-openai && go run main.go
package main

import (
	"context"
	"fmt"
	"os"

	openai "github.com/sashabaranov/go-openai"
)

func main() {
	model := os.Getenv("CEREBRAS_MODEL")
	if model == "" {
		model = "gemma-4-31b" // 404 until Gemma 4 is live; try gpt-oss-120b
	}

	config := openai.DefaultConfig(os.Getenv("CEREBRAS_API_KEY"))
	config.BaseURL = "https://api.cerebras.ai/v1" // point at Cerebras (no /chat/completions suffix)
	client := openai.NewClientWithConfig(config)

	resp, err := client.CreateChatCompletion(context.Background(), openai.ChatCompletionRequest{
		Model: model,
		Messages: []openai.ChatCompletionMessage{
			{Role: openai.ChatMessageRoleUser, Content: "Hello from Cerebras"},
		},
	})
	if err != nil {
		panic(err)
	}
	fmt.Println(resp.Choices[0].Message.Content)
}
