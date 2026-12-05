# Autonomous Research Lab MVP

This is an initial **offline prototype**, not an autonomous discovery system yet. It adds a persistent SQLite job queue, deterministic evaluator interface, and time/token/dollar/experiment budget bookkeeping. No external network, model downloads, GPU execution, agent spawning, or unattended schedules are enabled.

## Try it
```bash
python -m research_lab.demo --db research-lab.sqlite --seconds 60 --tokens 10000 --dollars 1 --experiments 3
python -m pytest tests/test_research_lab.py
```

The demo runs a finite arithmetic check and clearly labels it as non-proof.

## Next steps
1. Add model adapter for an explicitly configured local Ollama endpoint, with measured token usage.
2. Define typed Scout, Hypothesis, Designer, Critic agent contracts and an allowlisted capability registry.
3. Add experiment manifests and a separate container runner with network disabled, read-only inputs and CPU/GPU/memory limits.
4. Persist budget counters and deadline across process restarts; add reservations for in-flight work and cancel/timeout handling.
5. Build exploratory topic selection, paper provenance, morning reports and approval gates for expensive full-model tests.

**Important:** Current dollar estimates only reflect configured token rates and optional extra costs. Local GPU energy, hardware amortization and cloud charges require explicit metering. The prototype is not safe to execute arbitrary model-generated Python.
