# 🧠 ScaleGen Mini Pipeline: Brainstorming Stage

An independent, standalone mini-pipeline focused exclusively on **Stage 1 (Brainstorming)** for the 387 atomic blocks in `master_atomic_json.json`.

## 📁 Directory Layout

```
brainstorm_pipeline/
├── main_brainstorm.py           # Main runner script
├── brainstorm_orchestrator.py   # Brainstorm orchestrator & prompt assembler
├── brainstorm_agent.py          # Stage 1 Brainstormer agent call handler
├── state_brainstorm.json        # Progress tracking & checkpointing
└── output/
    ├── brainstormed_blueprints.json      # Master list of generated question blueprints
    └── quarantined_visual_blueprints.json # Blueprints requiring visual assets (visual: true)
```

## ⚙️ Key Features

- **Decoupled Execution**: Runs Stage 1 independently without executing downstream generation, audit, or polishing stages.
- **KV Prompt Caching**: Batches blocks into groups of 10 to maximize KV cache hit rates (~90% cache hits).
- **Durable State**: Keeps progress in `state_brainstorm.json` for pause and resume capability.
