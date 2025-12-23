# Abstraction Stages

**Computational demonstration of the Abstraction Primitive Hypothesis (APH).**

This repo contains runnable Python code that demonstrates the four developmental stages of abstraction and the critical difference between embedded and disembodied agents.

## Part of the Abstraction-Intelligence Framework

👉 **[Main Repository: Abstraction-Intelligence](https://github.com/HillaryDanan/abstraction-intelligence)**

This is a companion demo to the theoretical framework. For the full papers, empirical findings, and research program, see the main repo.

## What This Demonstrates

| Stage | File | What It Shows |
|-------|------|---------------|
| 1. Pattern Extraction | `stage1_pattern.py` | Statistical regularity detection |
| 2. Symbol Formation | `stage2_symbol.py` | Discrete, recombinable representations |
| 3. Recursive Composition | `stage3_recursive.py` | Abstractions as inputs to abstraction |
| 4. Self-Referential | `stage4_self_ref.py` | **Hold-and-check capacity (LLM limit)** |

The key demonstration: **embedded agents** (with self-state) can verify their computations; **disembodied agents** (without self-state) show systematic verification deficits.

## Run

```bash
python main.py              # Full walkthrough
python main.py --stage 4    # The critical Stage 4 demo
python main.py --compare    # Embedded vs. disembodied comparison
```

## Related

- [geometry-self-reference](https://github.com/HillaryDanan/geometry-self-reference) — Information-geometric foundations for self-state

---

*Based on the Abstraction-Intelligence framework by Hillary Danan, PhD*