"""
brainstorm_pipeline/brainstorm_agent.py
Stage 1: BRAINSTORM Agent Call Handler
"""
import copy
import logging
import sys
import os

# Add parent directory to path so we can import llm_client
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from llm_client import call_llm

logger = logging.getLogger("brainstorm_pipeline")

def run_brainstorm(base_prompt, block_id, content_index=0, target_sub_subchapter=None, session_id=None):
    """
    Stage 1 — BRAINSTORM
    
    Sends the prompt + BRAINSTORM command to the LLM.
    Target block and target content index instructions are placed at the end for KV cache optimization.
    """
    prompt = copy.deepcopy(base_prompt)
    brainstorm_cmd = {
        "target_block_id": block_id,
        "target_content_index": content_index
    }
    if target_sub_subchapter:
        brainstorm_cmd["target_sub_subchapter"] = target_sub_subchapter

    prompt.append({
        "BRAINSTORM": brainstorm_cmd
    })

    log_msg = f"[BRAINSTORM] Calling LLM for block_id={block_id}, content_index={content_index}"
    if target_sub_subchapter:
        log_msg += f" ({target_sub_subchapter})"
    logger.info(log_msg)

    result = call_llm(prompt, agent_name="BRAINSTORM", session_id=session_id)

    q_blueprints = []
    l_cards = []

    if isinstance(result, dict):
        q_blueprints = result.get("question_blueprints", [])
        l_cards = result.get("learning_cards", [])

        # Fallback if key names vary
        if not q_blueprints and isinstance(result.get("blueprints"), list):
            q_blueprints = result.get("blueprints")
        if not l_cards and isinstance(result.get("cards"), list):
            l_cards = result.get("cards")

        if not isinstance(q_blueprints, list):
            q_blueprints = []
        if not isinstance(l_cards, list):
            l_cards = []

        logger.info(f"[BRAINSTORM] Received {len(q_blueprints)} blueprint(s) & {len(l_cards)} learning card(s).")
        return {
            "question_blueprints": q_blueprints,
            "learning_cards": l_cards
        }
    elif isinstance(result, list):
        logger.info(f"[BRAINSTORM] Received legacy list with {len(result)} blueprint(s).")
        return {
            "question_blueprints": result,
            "learning_cards": []
        }

    logger.warning(f"[BRAINSTORM] Unexpected response type: {type(result).__name__}. Returning empty dual payload.")
    return {"question_blueprints": [], "learning_cards": []}
