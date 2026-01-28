#!/usr/bin/env python3
"""
Basic RLM Usage with OpenRouter Free Models

This example demonstrates the simplest way to use RLM with free models from OpenRouter.
"""

import os

from dotenv import load_dotenv

from rlm import RLM

# Load environment variables from .env file (if exists)
load_dotenv()

# Initialize RLM with a free OpenRouter model
rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",  # Free model!
    },
    verbose=True,  # See the decomposition process
)

# Simple example: mathematical computation
result = rlm.completion(
    prompt="Calculate the first 50 Fibonacci numbers and find which ones are prime."
)

print("\n" + "=" * 50)
print("RESULT:")
print("=" * 50)
print(result.response)
print(f"\nExecution time: {result.execution_time:.2f}s")
print(f"Token usage: {result.usage_summary.to_dict()}")
