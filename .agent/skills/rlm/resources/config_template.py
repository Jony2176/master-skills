"""
RLM Configuration Template

Copy this file to your project and modify as needed.
"""

import os
from typing import Any

from dotenv import load_dotenv

load_dotenv()


class RLMConfig:
    """Configuration class for RLM with OpenRouter free models."""

    # Default free model (best overall)
    DEFAULT_MODEL = "google/gemma-2-9b-it:free"

    # Free models catalog
    FREE_MODELS = {
        "gemma": "google/gemma-2-9b-it:free",
        "mistral": "mistralai/mistral-7b-instruct:free",
        "llama": "meta-llama/llama-3.2-3b-instruct:free",
        "qwen": "qwen/qwen-2-7b-instruct:free",
        "phi": "microsoft/phi-3-mini-128k-instruct:free",
        "zephyr": "huggingfaceh4/zephyr-7b-beta:free",
    }

    # Model recommendations by use case
    MODEL_RECOMMENDATIONS = {
        "general": "gemma",
        "code": "mistral",
        "fast": "llama",
        "multilingual": "qwen",
        "long_context": "phi",
        "chat": "zephyr",
    }

    @classmethod
    def get_backend_kwargs(
        cls, model_key: str = "gemma", api_key: str | None = None
    ) -> dict[str, Any]:
        """Get backend kwargs for a specific model."""
        return {
            "api_key": api_key or os.getenv("OPENROUTER_API_KEY"),
            "model_name": cls.FREE_MODELS.get(model_key, cls.DEFAULT_MODEL),
        }

    @classmethod
    def get_rlm_config(
        cls,
        use_case: str = "general",
        verbose: bool = True,
        max_iterations: int = 30,
    ) -> dict[str, Any]:
        """Get complete RLM configuration for a use case."""
        model_key = cls.MODEL_RECOMMENDATIONS.get(use_case, "gemma")

        return {
            "backend": "openrouter",
            "backend_kwargs": cls.get_backend_kwargs(model_key),
            "verbose": verbose,
            "max_iterations": max_iterations,
            "environment": "local",
        }


# Quick access functions
def get_default_rlm():
    """Get a ready-to-use RLM instance with default settings."""
    from rlm import RLM

    config = RLMConfig.get_rlm_config()
    return RLM(**config)


def get_rlm_for_code():
    """Get RLM optimized for code analysis."""
    from rlm import RLM

    config = RLMConfig.get_rlm_config(use_case="code")
    return RLM(**config)


def get_rlm_for_long_context():
    """Get RLM optimized for long context (128k tokens)."""
    from rlm import RLM

    config = RLMConfig.get_rlm_config(use_case="long_context")
    return RLM(**config)


# Example usage
if __name__ == "__main__":
    print("Available free models:")
    for key, model in RLMConfig.FREE_MODELS.items():
        print(f"  {key}: {model}")

    print("\nModel recommendations by use case:")
    for use_case, model_key in RLMConfig.MODEL_RECOMMENDATIONS.items():
        print(f"  {use_case}: {RLMConfig.FREE_MODELS[model_key]}")
