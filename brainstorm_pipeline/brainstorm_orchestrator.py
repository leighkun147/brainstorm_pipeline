"""
brainstorm_pipeline/brainstorm_orchestrator.py
Orchestration module for the independent Stage 1 Brainstorming Pipeline.
"""
import json
import os
import tempfile
import logging
from brainstorm_agent import run_brainstorm

logger = logging.getLogger("brainstorm_pipeline")

# File Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.abspath(os.path.join(BASE_DIR, '..'))

OUTPUT_DIR = os.path.join(BASE_DIR, 'output')
BLUEPRINTS_FILE = os.path.join(OUTPUT_DIR, 'brainstormed_blueprints.json')
VISUAL_QUARANTINE_FILE = os.path.join(OUTPUT_DIR, 'quarantined_visual_blueprints.json')
LEARNING_CARDS_FILE = os.path.join(OUTPUT_DIR, 'learning_cards.json')
STATE_FILE = os.path.join(BASE_DIR, 'state_brainstorm.json')
PROMPT_PATH = os.path.join(BASE_DIR, 'prompt.json')

def ensure_output_dir():
    """Ensure output directory exists."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_json(file_path):
    """Load JSON file safely."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_json(data, file_path):
    """Atomically write JSON data."""
    directory = os.path.dirname(file_path) or '.'
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix='.tmp_', suffix='.json', dir=directory)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, file_path)
    except Exception:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise

def load_output_list(file_path):
    """Load an array output file safely."""
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if not content:
                return []
            data = json.loads(content)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, IOError):
        return []

def append_records(records, file_path):
    """Append a list of records to a JSON array file."""
    existing = load_output_list(file_path)
    existing.extend(records)
    save_json(existing, file_path)

def load_state():
    """Load brainstorm pipeline state."""
    if not os.path.exists(STATE_FILE):
        return {"completed_block_ids": [], "total_blueprints": 0, "total_visual": 0, "total_learning_cards": 0}
    try:
        return load_json(STATE_FILE)
    except Exception:
        return {"completed_block_ids": [], "total_blueprints": 0, "total_visual": 0, "total_learning_cards": 0}

from telegram_notifier import notify_milestone, notify_cache_miss_warning

def mark_block_completed(block_id, blueprint_count, visual_count, cards_count=0):
    """Save block completion into state_brainstorm.json and notify Telegram every 50 questions."""
    state = load_state()
    completed = state.get("completed_block_ids", [])
    str_id = str(block_id)
    if str_id not in completed:
        completed.append(str_id)
    
    prev_total = state.get("total_blueprints", 0)
    new_total = prev_total + blueprint_count
    
    state["completed_block_ids"] = completed
    state["total_blueprints"] = new_total
    state["total_visual"] = state.get("total_visual", 0) + visual_count
    state["total_learning_cards"] = state.get("total_learning_cards", 0) + cards_count
    save_json(state, STATE_FILE)

    # Check for 50-question milestone notification
    if (new_total // 50) > (prev_total // 50) and new_total >= 50:
        try:
            notify_milestone(total_questions=new_total, new_added=blueprint_count, block_id=block_id)
            print(f"     📱 Telegram Milestone Notification Sent: {new_total} questions reached!")
        except Exception as e:
            logger.warning(f"Failed to send Telegram notification: {e}")

def process_block(block, base_prompt, session_id=None):
    """
    Brainstorm question blueprints and gamified learning cards for a single block.
    If contents is a list of strings, iterates through each content string index
    to ensure exhaustive sub-subchapter coverage.
    Saves non-visual blueprints to brainstormed_blueprints.json,
    visual blueprints to quarantined_visual_blueprints.json,
    and gamified learning cards to learning_cards.json.
    """
    ensure_output_dir()
    block_id = block.get('block_id')
    source = block.get('source', 'unknown')
    contents_list = block.get('contents', [])
    if isinstance(contents_list, str):
        contents_list = [contents_list]
    sub_subchapters = block.get('sub_subchapters', [])

    print(f"  └─ Processing Block {block_id} | Source: {source} ({len(contents_list)} content section(s))")

    total_non_visual = 0
    total_visual = 0
    total_blueprints_block = 0
    total_cards_block = 0

    for c_idx in range(max(1, len(contents_list))):
        target_sub = sub_subchapters[c_idx] if c_idx < len(sub_subchapters) else None
        
        try:
            dual_payload = run_brainstorm(
                base_prompt,
                block_id=block_id,
                content_index=c_idx,
                target_sub_subchapter=target_sub,
                session_id=session_id
            )
        except Exception as e:
            print(f"     ⚠ LLM Error on block {block_id} [content_index={c_idx}]: {e}")
            continue

        if not isinstance(dual_payload, dict):
            print(f"     ⚠ Invalid response format for block {block_id} [content_index={c_idx}].")
            continue

        blueprints = dual_payload.get("question_blueprints", [])
        raw_cards = dual_payload.get("learning_cards", [])

        if not blueprints and not raw_cards:
            print(f"     ⚠ No blueprints/cards returned for block {block_id} [content_index={c_idx}].")
            continue
        
        non_visual_records = []
        visual_records = []

        for bp in blueprints:
            if not isinstance(bp, dict):
                continue
            
            bp_record = {
                "block_id": block_id,
                "source": source,
                "question_content_and_target": bp.get("question_content_and_target", ""),
                "difficulty_level": bp.get("difficulty_level", 5),
                "visual": bool(bp.get("visual", False)),
                "visual_location": bp.get("visual_location")
            }

            if bp_record["visual"]:
                visual_records.append(bp_record)
            else:
                non_visual_records.append(bp_record)

        if non_visual_records:
            append_records(non_visual_records, BLUEPRINTS_FILE)
        if visual_records:
            append_records(visual_records, VISUAL_QUARANTINE_FILE)

        # Save Learning Cards for this content section if present
        if raw_cards and isinstance(raw_cards, list):
            card_entry = {
                "block_id": block_id,
                "source": source,
                "content_index": c_idx,
                "target_sub_subchapter": target_sub,
                "cards": raw_cards
            }
            append_records([card_entry], LEARNING_CARDS_FILE)
            total_cards_block += len(raw_cards)

        total_non_visual += len(non_visual_records)
        total_visual += len(visual_records)
        total_blueprints_block += len(blueprints)

    mark_block_completed(block_id, total_blueprints_block, total_visual, total_cards_block)
    
    print(f"     ✓ Block {block_id} complete: {total_non_visual} standard blueprint(s), {total_visual} visual, {total_cards_block} learning card(s).")
    return True, total_non_visual, total_visual
