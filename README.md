# 🧠 ScaleGen: Stage 1 Brainstorming Pipeline

A dedicated, standalone mini-pipeline for **Stage 1 (Brainstorming)** of the ScaleGen educational content system.

This repository is specialized exclusively for generating **educational question blueprints** and **gamified interactive learning cards** from 387 atomic curriculum content blocks.

---

## 🎯 Purpose & Scope

This pipeline operates independently from downstream drafting, auditing, or polishing stages. Its sole objective is to process atomic textbook blocks and output:

1. **Question Blueprints:** Structured question concepts specifying target competencies, distractor strategies, difficulty levels (1–10), and visual requirements.
2. **Gamified Learning Cards:** Micro-learning units (theory text, multiple-choice exercises, flashcards, matching cards).

---

## 📁 Repository Structure

```
.
├── brainstorm_pipeline/
│   ├── main_brainstorm.py           # Main runner script & KV batch grouper
│   ├── brainstorm_orchestrator.py   # Brainstorm orchestrator & output writer
│   ├── brainstorm_agent.py          # LLM prompt builder & agent handler
│   ├── prompt.json                  # System prompt & output schemas
│   ├── state_brainstorm.json        # State tracking & checkpointing
│   ├── telegram_notifier.py        # Real-time Telegram notifications
│   └── output/
│       ├── brainstormed_blueprints.json      # Master standard blueprints
│       ├── brainstormed_blueprints_grade_*.json # Grade-classified blueprints (Grade 9-12)
│       ├── quarantined_visual_blueprints.json # Blueprints requiring visual diagrams
│       └── learning_cards.json               # Interactive learning card decks
├── data/
│   └── input/
│       └── master_atomic_json.json  # 387 atomic curriculum content blocks
├── llm_client.py                    # DeepSeek V3 API client & KV prefix caching
└── README.md
```

---

## ⚡ Key Technical Features

- **Decoupled Execution:** Focuses solely on Stage 1 (Brainstorming) without executing downstream stages.
- **DeepSeek KV Prefix Caching:** Groups blocks into 50,000-token batches and formats prompts to achieve **~90%–98% prompt cache hits** on DeepSeek V3.
- **Durable Checkpointing:** Tracks progress in `state_brainstorm.json` for pause/resume capability.
- **Atomic Operations:** Uses temporary file replacing to protect outputs against corruption.
- **Real-Time Monitoring:** Telegram bot alerts for milestones, completion summaries, and cache hit warnings.

---

## 🚀 How to Run

1. **Install Dependencies:**
   ```bash
   pip install openai python-dotenv requests
   ```

2. **Configure API Key:**
   Create a `.env` file in the root directory:
   ```env
   DEEPSEEK_API_KEY=your_deepseek_api_key_here
   ```

3. **Run Pipeline:**
   ```bash
   python3 brainstorm_pipeline/main_brainstorm.py
   ```
