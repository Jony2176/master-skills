# Model Providers for Stagehand

## Supported Providers

| Provider | Model Format | Direct API | Via OpenRouter |
|----------|--------------|------------|----------------|
| OpenAI | `openai/gpt-4o` | Yes | Yes |
| Anthropic | `anthropic/claude-sonnet-4-20250514` | Yes | Yes |
| Google | `google/gemini-2.0-flash` | Yes | Yes |
| Microsoft | `microsoft/...` | Yes | No |

## OpenRouter (Recommended)

OpenRouter provides access to all major models with a single API key.

### Setup

1. Get API key at https://openrouter.ai/keys
2. Set environment variable: `OPENROUTER_API_KEY=sk-or-v1-...`

### Configuration

```typescript
model: {
  modelName: "openai/gpt-4o",  // or any supported model
  apiKey: process.env.OPENROUTER_API_KEY,
  baseURL: "https://openrouter.ai/api/v1"
}
```

### Available Models

#### Fast & Cheap
- `google/gemini-2.0-flash` - Best value, fast, good vision
- `openai/gpt-4o-mini` - Fast, good for simple tasks
- `anthropic/claude-3-5-haiku` - Fast Anthropic option

#### Balanced
- `openai/gpt-4o` - Best overall for browser automation
- `google/gemini-2.5-pro-preview-06-05` - Good reasoning

#### Premium
- `anthropic/claude-sonnet-4-20250514` - Best for complex instructions
- `openai/o1-preview` - Best reasoning (slower)

## Direct Provider Configuration

### OpenAI Direct

```typescript
model: {
  provider: "openai",
  modelName: "openai/gpt-4o",
  apiKey: process.env.OPENAI_API_KEY
}
```

### Google Gemini Direct

```typescript
model: {
  provider: "google", 
  modelName: "google/gemini-2.0-flash",
  apiKey: process.env.GEMINI_API_KEY
}
```

### Anthropic Direct

```typescript
model: {
  provider: "anthropic",
  modelName: "anthropic/claude-sonnet-4-20250514",
  apiKey: process.env.ANTHROPIC_API_KEY
}
```

## Cost Comparison (per 1M tokens)

| Model | Input | Output |
|-------|-------|--------|
| gemini-2.0-flash | $0.075 | $0.30 |
| gpt-4o-mini | $0.15 | $0.60 |
| gpt-4o | $2.50 | $10.00 |
| claude-sonnet-4 | $3.00 | $15.00 |

## Recommendations by Use Case

| Use Case | Recommended Model |
|----------|-------------------|
| Development/Testing | `google/gemini-2.0-flash` |
| Production (cost-sensitive) | `openai/gpt-4o-mini` |
| Production (accuracy) | `openai/gpt-4o` |
| Complex multi-step tasks | `anthropic/claude-sonnet-4-20250514` |
| Vision-heavy tasks | `google/gemini-2.0-flash` |
