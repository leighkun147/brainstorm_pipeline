"""
brainstorm_pipeline/main_brainstorm.py
Main entry point for running the independent Stage 1 Brainstorming Pipeline.
"""
import json
import os
import sys
import copy

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s', datefmt='%H:%M:%S')

# Add current directory and parent directory to Python path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

from brainstorm_orchestrator import process_block, load_state, load_json

DATASET_PATH = os.path.join(PARENT_DIR, 'data', 'input', 'master_atomic_json.json')
PROMPT_PATH = os.path.join(BASE_DIR, 'prompt.json')

def estimate_tokens(value):
    """
    Estimate token count for strings or nested structures.
    Uses ~3.5 characters per token as a safe upper-bound estimation.
    """
    if isinstance(value, str):
        return int(len(value) / 3.5)
    if isinstance(value, dict):
        return sum(estimate_tokens(v) for v in value.values())
    if isinstance(value, list):
        return sum(estimate_tokens(v) for v in value)
    return 0

def group_blocks_by_token_limit(blocks, max_tokens=50000):
    """
    Group N sequential blocks into a context batch such that 
    the combined total token count of all N blocks does NOT exceed max_tokens (50,000 tokens).
    """
    groups = []
    current_group = []
    current_tokens = 0

    for block in blocks:
        block_tokens = estimate_tokens(block)
        if current_group and (current_tokens + block_tokens > max_tokens):
            groups.append(current_group)
            current_group = []
            current_tokens = 0

        current_group.append(block)
        current_tokens += block_tokens

    if current_group:
        groups.append(current_group)

    return groups

def main():
    print("=" * 70)
    print("🚀 STARTING INDEPENDENT STAGE 1 BRAINSTORMING PIPELINE")
    print("=" * 70)

    # 1. Load Dataset
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(f"Dataset not found at: {DATASET_PATH}")
    
    blocks = load_json(DATASET_PATH)
    total_blocks = len(blocks)
    print(f"📦 Loaded {total_blocks} total atomic blocks from master_atomic_json.json.")

    # 2. Load Local Brainstorm Prompt
    base_prompt = load_json(PROMPT_PATH)

    # 3. Load Completed State
    state = load_state()
    completed_ids = set(state.get("completed_block_ids", []))
    print(f"🔄 Completed blocks in state: {len(completed_ids)}/{total_blocks}")

    # 4. Group N Blocks for KV Cache Optimization (Max 50,000 tokens per group)
    groups = group_blocks_by_token_limit(blocks, max_tokens=50000)
    total_groups = len(groups)
    print(f"📊 Formed {total_groups} block groups (strict 50,000 token limit per group).")
    print("-" * 70)

    # 5. Process Group by Group
    total_saved_blueprints = 0
    total_visual_blueprints = 0

    for group_idx, group in enumerate(groups, start=1):
        print(f"\n📁 Group {group_idx}/{total_groups} ({len(group)} blocks)")

        # Prepare prompt with 10-block context in Index 2
        prompt = copy.deepcopy(base_prompt)
        prompt[2]["Target_blocks"] = group

        session_id = f"brainstorm_group_{group_idx}"

        for block in group:
            block_id = block.get('block_id')

            # Skip completed blocks
            if str(block_id) in completed_ids:
                print(f"  └─ Block {block_id} already processed — skipping.")
                continue

            success, saved_cnt, visual_cnt = process_block(block, prompt, session_id=session_id)
            if success:
                completed_ids.add(str(block_id))
                total_saved_blueprints += saved_cnt
                total_visual_blueprints += visual_cnt

    print("\n" + "=" * 70)
    print("✅ STAGE 1 BRAINSTORMING COMPLETE!")
    print(f"Total Blocks Processed: {len(completed_ids)}/{total_blocks}")
    print(f"Master Blueprints Output: brainstorm_pipeline/output/brainstormed_blueprints.json")
    print(f"Visual Blueprints Output: brainstorm_pipeline/output/quarantined_visual_blueprints.json")
    print("=" * 70)

    try:
        from telegram_notifier import notify_completion
        notify_completion(total_blocks=len(completed_ids), total_blueprints=total_saved_blueprints, total_visual=total_visual_blueprints)
        print("📱 Completion notification sent to Telegram.")
    except Exception as e:
        print(f"Failed to send Telegram completion notification: {e}")

if __name__ == '__main__':
    main()
