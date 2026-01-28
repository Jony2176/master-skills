#!/usr/bin/env python3
"""
Multi-Model RLM Setup

This example demonstrates using multiple free models together,
where different models handle different parts of the analysis.
"""

import os

from dotenv import load_dotenv

from rlm import RLM
from rlm.logger import RLMLogger

load_dotenv()

# Available free models on OpenRouter
FREE_MODELS = {
    "gemma": "google/gemma-2-9b-it:free",
    "llama": "meta-llama/llama-3.2-3b-instruct:free",
    "mistral": "mistralai/mistral-7b-instruct:free",
    "qwen": "qwen/qwen-2-7b-instruct:free",
    "phi": "microsoft/phi-3-mini-128k-instruct:free",
    "zephyr": "huggingfaceh4/zephyr-7b-beta:free",
}

logger = RLMLogger(log_dir="./rlm_logs")


def create_multi_model_rlm() -> RLM:
    """
    Create an RLM instance with multiple models available.

    The primary model handles main queries, while other models
    can be used for sub-queries via llm_query(prompt, model="...")
    """
    return RLM(
        backend="openrouter",
        backend_kwargs={
            "api_key": os.getenv("OPENROUTER_API_KEY"),
            "model_name": FREE_MODELS["gemma"],  # Primary model
        },
        # Additional models for sub-queries
        other_backends=["openrouter", "openrouter"],
        other_backend_kwargs=[
            {
                "api_key": os.getenv("OPENROUTER_API_KEY"),
                "model_name": FREE_MODELS["mistral"],  # Good for code
            },
            {
                "api_key": os.getenv("OPENROUTER_API_KEY"),
                "model_name": FREE_MODELS["llama"],  # Fast for simple queries
            },
        ],
        logger=logger,
        verbose=True,
    )


def compare_model_responses(prompt: str) -> dict:
    """
    Compare responses from different free models.
    Useful for getting diverse perspectives on a problem.
    """
    results = {}

    for name, model_id in FREE_MODELS.items():
        print(f"\nQuerying {name}...")
        rlm = RLM(
            backend="openrouter",
            backend_kwargs={
                "api_key": os.getenv("OPENROUTER_API_KEY"),
                "model_name": model_id,
            },
            verbose=False,  # Quiet mode for comparison
        )

        try:
            result = rlm.completion(prompt)
            results[name] = {
                "response": result.response,
                "time": result.execution_time,
                "tokens": result.usage_summary.to_dict(),
            }
        except Exception as e:
            results[name] = {"error": str(e)}

    return results


if __name__ == "__main__":
    # Example 1: Multi-model RLM
    print("=" * 50)
    print("Example 1: Multi-Model RLM")
    print("=" * 50)

    rlm = create_multi_model_rlm()

    complex_task = """
    Given this data about software projects:

    Project A: 10,000 lines of Python, 50 contributors, 2 years old, 95% test coverage
    Project B: 50,000 lines of Java, 20 contributors, 5 years old, 60% test coverage
    Project C: 5,000 lines of Go, 5 contributors, 1 year old, 85% test coverage
    Project D: 30,000 lines of JavaScript, 100 contributors, 3 years old, 40% test coverage

    Analyze which project has the best code quality considering all factors.
    Use different analysis approaches and synthesize a final recommendation.
    """

    result = rlm.completion(complex_task)
    print("\nMulti-Model Analysis Result:")
    print(result.response)

    # Example 2: Model Comparison
    print("\n" + "=" * 50)
    print("Example 2: Model Comparison")
    print("=" * 50)

    simple_prompt = "Explain the concept of recursion in programming in 2-3 sentences."

    print(f"\nPrompt: {simple_prompt}")
    print("\nComparing responses from different free models...")

    comparisons = compare_model_responses(simple_prompt)

    for model_name, result in comparisons.items():
        print(f"\n--- {model_name.upper()} ---")
        if "error" in result:
            print(f"Error: {result['error']}")
        else:
            print(f"Response: {result['response'][:300]}...")
            print(f"Time: {result['time']:.2f}s")
