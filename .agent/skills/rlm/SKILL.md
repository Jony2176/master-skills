---
name: rlm
description: "Recursive Language Model - Handle infinite context through recursive LLM decomposition with OpenRouter free models. Use when analyzing very large documents, codebases, logs, or any content that exceeds normal context limits."
---

# RLM (Recursive Language Models) Skill

This skill enables Claude Code to leverage RLM for handling near-infinite length contexts through a task-agnostic recursion paradigm. RLM allows language models to programmatically examine and decompose large inputs, execute Python code, and make recursive sub-LM calls.

## When to Use This Skill

Use this skill when you need to:
- Analyze very large documents or codebases that exceed normal context limits
- Process massive text files, logs, or data dumps
- Perform complex multi-step analysis that benefits from recursive decomposition
- Query multiple parts of a document and synthesize answers
- Handle any task where context length is a limiting factor

## Prerequisites

1. **Install RLM** (if not already installed):
```bash
pip install rlm
# or using uv
uv pip install rlm
```

2. **Set up OpenRouter API Key** (for free models):
```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

Get your free API key at: https://openrouter.ai/keys

## Free OpenRouter Models (Recommended)

These models are FREE to use with OpenRouter:

| Model ID | Description | Best For |
|----------|-------------|----------|
| `google/gemma-2-9b-it:free` | Google Gemma 2 9B | General tasks, good balance |
| `meta-llama/llama-3.2-3b-instruct:free` | Meta Llama 3.2 3B | Fast responses |
| `qwen/qwen-2-7b-instruct:free` | Qwen 2 7B | Multilingual support |
| `mistralai/mistral-7b-instruct:free` | Mistral 7B | Code & reasoning |
| `microsoft/phi-3-mini-128k-instruct:free` | Phi-3 Mini | Long context (128k) |
| `huggingfaceh4/zephyr-7b-beta:free` | Zephyr 7B | Chat & instruction following |

## Basic Usage

### Simple Example with Free Model

```python
import os
from rlm import RLM

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",
    },
    verbose=True,
)

# Process a large document
with open("large_document.txt", "r") as f:
    content = f.read()

result = rlm.completion(
    prompt=content,
    root_prompt="Summarize the key points of this document"
)

print(result.response)
```

### Analyzing Code Files

```python
import os
from rlm import RLM

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "mistralai/mistral-7b-instruct:free",
    },
    verbose=True,
)

# Read multiple code files
code_content = ""
for file in ["main.py", "utils.py", "models.py"]:
    with open(file, "r") as f:
        code_content += f"\n\n# === {file} ===\n{f.read()}"

result = rlm.completion(
    prompt=code_content,
    root_prompt="Identify all security vulnerabilities in this code"
)

print(result.response)
```

### Multi-Model Setup (Free + Paid)

```python
import os
from rlm import RLM

# Use a free model as primary, with option for sub-calls
rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",
    },
    other_backends=["openrouter"],
    other_backend_kwargs=[{
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "meta-llama/llama-3.2-3b-instruct:free",
    }],
    verbose=True,
)
```

### With Logging

```python
import os
from rlm import RLM
from rlm.logger import RLMLogger

logger = RLMLogger(log_dir="./rlm_logs")

rlm = RLM(
    backend="openrouter",
    backend_kwargs={
        "api_key": os.getenv("OPENROUTER_API_KEY"),
        "model_name": "google/gemma-2-9b-it:free",
    },
    logger=logger,
    verbose=True,
)

result = rlm.completion("Your large context here...")
print(f"Tokens used: {result.usage_summary.to_dict()}")
```

## Configuration Options

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `backend` | str | "openai" | LM provider ("openrouter" for free models) |
| `backend_kwargs` | dict | None | Provider config (api_key, model_name) |
| `environment` | str | "local" | Execution environment (local, docker, modal) |
| `max_iterations` | int | 30 | Max REPL iterations before forced answer |
| `max_depth` | int | 1 | Maximum recursion depth |
| `verbose` | bool | False | Enable rich console output |
| `persistent` | bool | False | Reuse environment across calls |

## REPL Functions Available Inside RLM

When RLM executes code, these functions are available:

```python
# Query the LLM
response = llm_query("Your question here")

# Query with specific model
response = llm_query("Question", model="meta-llama/llama-3.2-3b-instruct:free")

# Batch queries (concurrent, faster)
responses = llm_query_batched([
    "Question 1",
    "Question 2",
    "Question 3"
])

# Signal completion
FINAL("Your final answer")
FINAL_VAR(my_variable)  # Return a variable's value
```

## Example Use Cases

### 1. Summarize a Large PDF (text extracted)
```python
result = rlm.completion(
    prompt=pdf_text_content,
    root_prompt="Create a structured summary with main themes, key findings, and conclusions"
)
```

### 2. Analyze Git History
```python
import subprocess
git_log = subprocess.check_output(["git", "log", "--oneline", "-1000"]).decode()
result = rlm.completion(
    prompt=git_log,
    root_prompt="Identify the major development phases and key contributors"
)
```

### 3. Process Log Files
```python
with open("server.log", "r") as f:
    logs = f.read()
result = rlm.completion(
    prompt=logs,
    root_prompt="Find all errors and categorize them by type and frequency"
)
```

### 4. Code Review
```python
result = rlm.completion(
    prompt=all_changed_files_content,
    root_prompt="Review this code for: bugs, security issues, performance problems, and style violations"
)
```

## Guardrails

- Always ensure you have a valid OPENROUTER_API_KEY set
- Free models have rate limits - use `verbose=True` to monitor usage
- For very large contexts (>500k tokens), consider using models with longer context windows like `microsoft/phi-3-mini-128k-instruct:free`
- The `local` environment executes Python code - ensure you trust the LLM output
- For sensitive workloads, use `environment="docker"` for isolation

## Troubleshooting

**"Unknown backend" error:**
- Ensure you're using `backend="openrouter"` (not "openai")

**Rate limit errors:**
- Wait a few seconds and retry
- Consider using `llm_query_batched()` for multiple queries

**Empty responses:**
- Check that `OPENROUTER_API_KEY` is set correctly
- Verify the model name is correct (including `:free` suffix)

**Context too long:**
- RLM will automatically chunk and process - this is expected behavior
- Use `verbose=True` to see the decomposition process
