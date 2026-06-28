#!/usr/bin/env python3

import argparse
import os

from openai import OpenAI


def build_client() -> OpenAI:
    api_key = os.getenv("CEREBRAS_API_KEY")
    if not api_key:
        raise SystemExit("CEREBRAS_API_KEY is not set.")

    base_url = os.getenv("CEREBRAS_BASE_URL", "https://api.cerebras.ai/v1")
    return OpenAI(base_url=base_url, api_key=api_key)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Minimal Cerebras inference starter.")
    parser.add_argument("prompt", help="User prompt to send to the model.")
    parser.add_argument(
        "--system",
        default="You are a concise, accurate assistant.",
        help="Optional system instruction.",
    )
    parser.add_argument(
        "--model",
        default=os.getenv("CEREBRAS_MODEL", "gpt-oss-120b"),
        help="Model ID. Defaults to CEREBRAS_MODEL or gpt-oss-120b.",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.2,
        help="Sampling temperature.",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Stream the response token by token.",
    )
    return parser.parse_args()


def run() -> int:
    args = parse_args()
    client = build_client()

    messages = [
        {"role": "system", "content": args.system},
        {"role": "user", "content": args.prompt},
    ]

    if args.stream:
        stream = client.chat.completions.create(
            model=args.model,
            messages=messages,
            temperature=args.temperature,
            stream=True,
        )

        for chunk in stream:
            delta = chunk.choices[0].delta
            content = getattr(delta, "content", None)
            if content:
                print(content, end="", flush=True)

        print()
        return 0

    response = client.chat.completions.create(
        model=args.model,
        messages=messages,
        temperature=args.temperature,
    )

    print(response.choices[0].message.content or "")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
