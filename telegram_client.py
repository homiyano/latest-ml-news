"""Minimal Telegram Bot API client — just enough to push text messages."""
import time
import requests

TELEGRAM_MSG_LIMIT = 4096


def send_message(bot_token, chat_id, text):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text[:TELEGRAM_MSG_LIMIT],
        "parse_mode": "HTML",
        "disable_web_page_preview": False,
    }
    resp = requests.post(url, json=payload, timeout=15)
    if not resp.ok:
        print(f"[telegram] send failed ({resp.status_code}): {resp.text}")
    return resp.ok


def send_items(bot_token, chat_id, messages, delay_seconds=1.0):
    sent = 0
    for msg in messages:
        if send_message(bot_token, chat_id, msg):
            sent += 1
        time.sleep(delay_seconds)
    return sent
