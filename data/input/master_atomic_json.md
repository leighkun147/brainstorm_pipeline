# 📘 Master Atomic JSON (`master_atomic_json.json`) Specification & Data Architecture

## 📌 Executive Overview

The `master_atomic_json.json` file serves as the **core foundational dataset** for the **ScaleGen** autonomous multi-agent question generation pipeline. It encapsulates **387 atomic educational content blocks** extracted from Ethiopian Ministry of Education national textbooks spanning **Biology, Chemistry, and Economics** across **Grades 9 through 12**.

In the ScaleGen pipeline, an **Atomic Block** is a self-contained, machine-readable unit of curriculum content. Rather than feeding raw, unpartitioned textbook chapters into Large Language Models (LLMs), `master_atomic_json.json` decomposes whole textbooks into granular semantic units. Each block packages the core theoretical text, learning competencies, objectives, practical experiments, diagrams/tables text, activities, and review questions required to generate highly calibrated EUEE (Ethiopian University Entrance Examination) style multiple-choice questions.

---

## 🏗️ JSON Schema Definition

Each object within the `master_atomic_json.json` top-level JSON array follows a standardized schema:

```json
[
  {
    "source": "Grade_10_Biology_Unit 1 Sub-fields of Biology_1.1 Sub-fields of Biology",
    "sub_subchapters": [
      "1.1 Sub-fields of Biology"
    ],
    "contents": [
      "Unit 1: Sub-fields of Biology\nContents\n1.1. Sub-fields of biology\n..."
    ]
  }
]
```

### Field Definitions

| Field Name | Type | Description |
| :--- | :--- | :--- |
| `source` | `string` | Hierarchical locator string encoding Grade Level, Subject, Unit Number, Unit Title, and primary Subchapter section. |
| `sub_subchapters` | `array[string]` | List of specific sub-subchapter topics or granular sub-headings contained within the block boundary. |
| `contents` | `array[string]` | Raw sanitized text extracted from the textbook section, preserving natural reading order, objectives, activities, diagrams text, and self-tests. |

---

## 📊 Dataset Granularity & Hierarchy Analysis

A comprehensive structural audit of the **387 total blocks** across all subjects and grades reveals how textbook content is partitioned into single-topic vs. multi-topic blocks.

### 1. High-Level Granularity Summary

| Category | Block Count | Percentage | Description |
| :--- | :---: | :---: | :--- |
| **Blocks containing ONLY a subchapter** | **255** | **65.9%** | Standalone blocks representing a single discrete subchapter topic. |
| **Blocks containing MULTIPLE sub-subchapters** | **132** | **34.1%** | Combined blocks containing a parent subchapter plus 1 to 9 sub-subchapters. |
| **Total Atomic Blocks** | **387** | **100.0%** | Complete curriculum dataset covering Grades 9–12 Bio/Chem/Econ. |

---

### 2. Sub-subchapter Entry Count Distribution

For the **132 blocks** that encompass multiple sub-subchapters, the table below documents the exact distribution of entries per block:

| Total Entries per Block | Entry Composition | Block Count | Percentage of Multi-Blocks |
| :---: | :--- | :---: | :---: |
| **2 entries** | 1 subchapter + 1 sub-subchapter | 13 | 9.8% |
| **3 entries** | 1 subchapter + 2 sub-subchapters | 52 | 39.4% |
| **4 entries** | 1 subchapter + 3 sub-subchapters | 26 | 19.7% |
| **5 entries** | 1 subchapter + 4 sub-subchapters | 18 | 13.6% |
| **6 entries** | 1 subchapter + 5 sub-subchapters | 6 | 4.5% |
| **7 entries** | 1 subchapter + 6 sub-subchapters | 8 | 6.1% |
| **8 entries** | 1 subchapter + 7 sub-subchapters | 5 | 3.8% |
| **9 entries** | 1 subchapter + 8 sub-subchapters | 1 | 0.8% |
| **10 entries** | 1 subchapter + 9 sub-subchapters | 3 | 2.3% |
| **Total** | | **132** | **100.0%** |

> [!NOTE]
> 59.1% of multi-topic blocks contain either 2 or 3 entries, ensuring that context windows for LLM prompt injection remain focused while preserving essential inter-topic relationships.

---

### 3. Granular Breakdown by Grade & Subject

The distribution across Grade levels (9, 10, 11, 12) and Subjects (Biology, Chemistry, Economics) highlights key structural differences in how subjects are organized in secondary school curricula:

| Grade & Subject | Total Blocks | Only Subchapter | Multiple Sub-subchapters | Multi-Block Rate (%) |
| :--- | :---: | :---: | :---: | :---: |
| **Grade 9 Biology** | 42 | 34 | 8 | 19.0% |
| **Grade 9 Chemistry** | 19 | 19 | 0 | 0.0% |
| **Grade 9 Economics** | 32 | 32 | 0 | 0.0% |
| ─── **Grade 9 Total** ─── | **93** | **85** | **8** | **8.6%** |
| **Grade 10 Biology** | 28 | 18 | 10 | 35.7% |
| **Grade 10 Chemistry** | 30 | 30 | 0 | 0.0% |
| **Grade 10 Economics** | 36 | 36 | 0 | 0.0% |
| ─── **Grade 10 Total** ─── | **94** | **84** | **10** | **10.6%** |
| **Grade 11 Biology** | 49 | 23 | 26 | 53.1% |
| **Grade 11 Chemistry** | 30 | 9 | 21 | 70.0% |
| **Grade 11 Economics** | 39 | 18 | 21 | 53.8% |
| ─── **Grade 11 Total** ─── | **118** | **50** | **68** | **57.6%** |
| **Grade 12 Biology** | 27 | 13 | 14 | 51.9% |
| **Grade 12 Chemistry** | 21 | 6 | 15 | 71.4% |
| **Grade 12 Economics** | 34 | 17 | 17 | 50.0% |
| ─── **Grade 12 Total** ─── | **82** | **36** | **46** | **56.1%** |
| ─── **GRAND TOTAL** ─── | **387** | **255** | **132** | **34.1%** |

---

## 🔍 Subject-Specific Structural Patterns

### 🧬 1. Biology (146 Total Blocks)
- **Grades 9–10**: Mostly linear and modular (74.3% single subchapter). Focuses on foundational terminology, sub-fields, plant/animal characteristics, and cell organelles.
- **Grades 11–12**: Highly interconnected (52.6% multi sub-subchapters). Topics like Genetics, Molecular Biology, Photosynthesis mechanisms, Transport Systems, and Human Physiology aggregate related sub-topics (e.g. leaf anatomy, stroma function, light reactions) into unified blocks so LLMs do not lose contextual continuity.

### 🧪 2. Chemistry (100 Total Blocks)
- **Grades 9–10**: **100% Single Subchapter Blocks** (49 out of 49). Introductory chemistry units (atomic structure, periodic table trends, basic chemical reactions) are split strictly per subchapter.
- **Grades 11–12**: Shift to **70.6% Multi Sub-subchapter Blocks** (36 out of 51). Complex concepts like Chemical Equilibrium, Electrochemistry, Reaction Kinetics, and Organic Mechanisms require sub-subchapters (e.g. rate laws, reaction orders, catalysts) to remain together for accurate numerical and conceptual question generation.

### 📈 3. Economics (141 Total Blocks)
- **Grades 9–10**: **100% Single Subchapter Blocks** (68 out of 68). Basic economic concepts (scarcity, opportunity cost, supply and demand fundamentals) are isolated into individual topic blocks.
- **Grades 11–12**: **52.1% Multi Sub-subchapter Blocks** (38 out of 75). Advanced Micro/Macroeconomics (market structures, national income accounting, monetary policy, international trade) combine related analytical sub-sections into coherent blocks.

---

## ⚙️ Role of Atomic Blocks in ScaleGen Pipeline Execution

In `scale-gen-chache` (`main.py` & `orchestrator.py`), `master_atomic_json.json` provides runtime context across the 4-stage multi-agent pipeline:

```mermaid
graph TD
    A[master_atomic_json.json] -->|Iterate Block by Block| B[orchestrator.py]
    B -->|Inject Block Context| C[Stage 1: Brainstormer]
    C -->|Generate Blueprints| D[Stage 2: Question Generator]
    D -->|Draft MCQ Stem + Options| E[Stage 3: Blind Auditor]
    E -->|Consensus Validation| F[Stage 4: Polisher]
    F -->|Stitch Protected Metadata| G[output/questions.json]
```

1. **Stage 1 (Brainstormer)**: Reads the block's `contents`, `source`, and `sub_subchapters`. Identifies key competencies and generates *N* target question blueprints (flagging visual items vs. text MCQs).
2. **Stage 2 (Generator)**: Synthesizes distractor options strictly aligned with the scientific facts presented in the block.
3. **Stage 3 (Answerer / Blind Auditor)**: Solves the question relying *only* on the text inside the block to detect ambiguity or external knowledge leaks.
4. **Stage 4 (Polisher & Protected Merge)**: Re-attaches `block_id`, `source`, and subject tags before saving to `output/questions.json`.

---

## 💡 Developer Guidelines

- **File Location**: `data/input/master_atomic_json.json`
- **Block Identification**: Blocks are indexed by zero-based integer (`block_id` 0 to 386).
- **Context Injection Limit**: The pipeline bundles blocks up to ~80,000 text characters (`group_blocks_by_character_limit`) to fit within model context windows safely without splitting individual blocks across batches.
