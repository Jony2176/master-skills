# Titans & MIRAS Concepts

Overview of the theoretical foundations behind Titans Neural Memory.

## What is Titans?

Titans is a neural architecture from Google Research that introduces **test-time learning** - the ability for a model to learn and update its memory while processing data during inference.

### Core Innovation

Unlike traditional models that are static after training, Titans can:
1. Store new information in neural memory during inference
2. Selectively remember "surprising" information
3. Adaptively forget less relevant data

### Memory Types

```
┌─────────────────────────────────────────────────────┐
│                    TITANS                            │
├─────────────────┬─────────────┬─────────────────────┤
│ Persistent      │ Short-Term  │ Long-Term           │
│ Memory          │ Memory      │ Memory (LMM)        │
├─────────────────┼─────────────┼─────────────────────┤
│ Fixed weights   │ Attention   │ Deep MLP that       │
│ (task knowledge)│ (immediate) │ learns at runtime   │
└─────────────────┴─────────────┴─────────────────────┘
```

## What is MIRAS?

MIRAS is a **theoretical framework** that unifies all sequence models (Transformers, RNNs, Mamba, Titans) as variations of associative memory.

### The 4 Design Choices

1. **Memory Architecture**: Vector, matrix, or deep MLP
2. **Attentional Bias**: The objective function (dot-product, L2, Huber)
3. **Retention Gate**: How to balance learning vs forgetting
4. **Memory Algorithm**: SGD, momentum, mirror descent

### MIRAS Variants

| Model | Attentional Bias | Best For |
|-------|------------------|----------|
| **MONETA** | Lp norms | Long sequences |
| **YAAD** | Huber loss | Noisy data |
| **MEMORA** | KL divergence | Structured data |

## Surprise Metric

Titans uses "surprise" to decide what to store:

```python
surprise = gradient(loss, memory_params)

if surprise > threshold:
    memory.store(input)  # Important - remember it
else:
    memory.skip(input)   # Expected - skip it
```

This mimics human memory: we remember unexpected events more vividly.

## Comparison with Alternatives

| Approach | Memory Type | Test-Time Learning | Context Window |
|----------|-------------|-------------------|----------------|
| Transformers | KV Cache | No | Fixed (limited) |
| RAG | External DB | No | Unlimited |
| Mamba | State Vector | No | Compressed |
| **Titans** | Neural MLP | **Yes** | **2M+ tokens** |

## Practical Implications

### For Agent Development

1. **Titans as Memory Backend**: Store conversation history in neural memory
2. **Selective Storage**: Only important information gets stored
3. **No Explicit Forgetting**: Memory becomes "inaccessible" rather than erased

### Current Limitations

- No pre-trained models available (must train from scratch)
- CPU-only is slow (~2-5s per operation)
- Research-stage implementation
- Simple text encoding (not true semantic embeddings)

### Our Implementation

The Titans API in this skill provides a **simplified wrapper** that:
- Uses titans-pytorch for the neural memory module
- Stores raw text (not semantic embeddings)
- Exposes REST API for easy integration
- Works without GPU (CPU mode)

For production use with real semantic search, integrate `sentence-transformers` for text encoding.

## Papers

1. **Titans Paper**: "Learning to Memorize at Test Time" (Dec 2024)
   - arXiv: 2501.00663
   
2. **MIRAS Paper**: "It's All Connected: A Journey Through Test-Time Memorization..." (Apr 2025)
   - arXiv: 2504.13173

## Key Takeaways

1. Titans separates short-term (attention) and long-term (neural) memory
2. Memory learns during inference, not just during training
3. MIRAS provides a unified framework for designing new architectures
4. Current implementation is proof-of-concept; production needs more work
