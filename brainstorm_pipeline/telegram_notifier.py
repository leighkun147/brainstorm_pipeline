"""
brainstorm_pipeline/telegram_notifier.py
Telegram Notification Module for Brainstorm Pipeline
"""
import os
import urllib.request
import urllib.parse
import logging

logger = logging.getLogger("brainstorm_pipeline")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, '.env')

def get_telegram_credentials():
    """Extract telegram_bot_token and telegram_chat_id from local .env."""
    env_vars = {}
    if os.path.exists(ENV_PATH):
        with open(ENV_PATH, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    env_vars[k.strip().lower()] = v.strip().strip('\"\'')
    token = env_vars.get('telegram_bot_token')
    chat_id = env_vars.get('telegram_chat_id')
    return token, chat_id

def send_telegram_notification(message):
    """Send a formatted Markdown notification via Telegram Bot."""
    token, chat_id = get_telegram_credentials()
    if not token or not chat_id:
        logger.warning("[Telegram] Credentials missing in .env")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    params = urllib.parse.urlencode({
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown"
    }).encode("utf-8")

    req = urllib.request.Request(url, data=params)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status == 200
    except Exception as e:
        logger.error(f"[Telegram] Failed to send notification: {e}")
        return False

def notify_milestone(total_questions, new_added, block_id):
    """Notify Telegram when reaching every 50 brainstormed questions milestone."""
    msg = (
        f"🎯 *BRAINSTORM MILESTONE REACHED!*\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• *Total Questions*: `{total_questions}`\n"
        f"• *Latest Batch Added*: `+{new_added}`\n"
        f"• *Current Block ID*: `{block_id}`\n"
        f"• *Status*: 🟢 Active & Processing"
    )
    send_telegram_notification(msg)

def notify_cache_miss_warning(group_idx, cache_hit_pct, cache_miss_pct):
    """Notify Telegram if cache miss rate exceeds 2% within a group."""
    msg = (
        f"⚠️ *KV CACHE MISS WARNING!*\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• *Group Index*: `{group_idx}`\n"
        f"• *Cache Hit Rate*: `{cache_hit_pct:.2f}%`\n"
        f"• *Cache Miss Rate*: `{cache_miss_pct:.2f}%` (> 2.0% Threshold)\n"
        f"• *Action*: Please verify prompt prefix lock!"
    )
    send_telegram_notification(msg)

def notify_completion(total_blocks, total_blueprints, total_visual):
    """Notify Telegram when all blocks are processed and the pipeline shuts down."""
    msg = (
        f"🎉 *STAGE 1 BRAINSTORMING COMPLETE!*\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• *Blocks Processed*: `{total_blocks}/{total_blocks}`\n"
        f"• *Blueprints Generated*: `{total_blueprints}`\n"
        f"• *Visual Blueprints*: `{total_visual}`\n"
        f"• *Status*: 💤 Pipeline finished & process stopped. 0 API calls remaining."
    )
    send_telegram_notification(msg)

