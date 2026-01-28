# RLM Skill for Claude Code

This skill enables Claude Code to leverage **RLM (Recursive Language Models)** for handling near-infinite length contexts through recursive decomposition.

## Quick Start

### 1. Install the Skill

Copy the `SKILL.md` file to your Claude Code skills directory:

```bash
# User-level installation
mkdir -p ~/.claude/skills/rlm
cp SKILL.md ~/.claude/skills/rlm/

# Or project-level installation
mkdir -p .claude/skills/rlm
cp SKILL.md .claude/skills/rlm/
```

### 2. Set Up OpenRouter (Free!)

1. Go to [OpenRouter](https://openrouter.ai/keys) and create a free account
2. Generate an API key
3. Set the environment variable:

```bash
export OPENROUTER_API_KEY="your-api-key-here"
```

Or create a `.env` file:
```
OPENROUTER_API_KEY=your-api-key-here
```

### 3. Install RLM

```bash
pip install rlm
# or
uv pip install rlm
```

### 4. Use the Skill

In Claude Code, you can now use RLM for tasks like:

- Analyzing large documents
- Processing extensive codebases
- Handling long log files
- Any task where context length is a limitation

## Examples

See the `examples/` directory for complete examples:

| File | Description |
|------|-------------|
| `01_basic_usage.py` | Simple RLM setup and usage |
| `02_document_analysis.py` | Analyze large documents |
| `03_code_analysis.py` | Security and quality code review |
| `04_log_analysis.py` | Process and analyze log files |
| `05_multi_model.py` | Use multiple free models together |

## Free Models Available

These models are completely free on OpenRouter:

| Model | Best For |
|-------|----------|
| `google/gemma-2-9b-it:free` | General tasks (recommended) |
| `mistralai/mistral-7b-instruct:free` | Code analysis |
| `meta-llama/llama-3.2-3b-instruct:free` | Fast queries |
| `microsoft/phi-3-mini-128k-instruct:free` | Very long contexts |

## Resources

- `resources/.env.example` - Environment variable template
- `resources/free_models.json` - Complete list of free models
- `resources/config_template.py` - Reusable configuration class

## Support

- RLM Documentation: https://github.com/your-org/rlm
- OpenRouter: https://openrouter.ai
- Claude Code Skills: https://code.claude.com/docs/en/skills
