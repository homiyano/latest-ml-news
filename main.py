"""Fetch latest ML/AI news (RSS blogs, Reddit, Hacker News, arXiv), summarize
each new item with a free Hugging Face model, and push it to Telegram.

Run manually:
    python main.py

Run on a schedule (e.g. via cron) — see README.md for a crontab example.
"""
import html
import os

from dotenv import load_dotenv

import sources
import state
from summarize import build_summarizer
from telegram_client import send_items

load_dotenv()


def get_env(name, default=None, required=False):
    value = os.getenv(name, default)
    if required and not value:
        raise SystemExit(f"Missing required env var: {name} (see .env.example)")
    return value


def format_message(item, summary):
    title = html.escape(item["title"])
    source = html.escape(item["source"])
    link = item["link"]
    body = f"<b>{title}</b>\n<i>{source}</i>\n"
    if summary:
        body += f"{html.escape(summary)}\n"
    body += link
    return body


def main():
    bot_token = get_env("TELEGRAM_BOT_TOKEN", required=True)
    chat_id = get_env("TELEGRAM_CHAT_ID", required=True)
    hf_token = get_env("HF_TOKEN", required=True)
    model = get_env("HF_SUMMARY_MODEL", "facebook/bart-large-cnn")
    items_per_source = int(get_env("ITEMS_PER_SOURCE", "5"))

    seen = state.load_seen()
    summarize = build_summarizer(hf_token, model)

    print("Fetching latest items...")
    all_items = sources.fetch_all(items_per_source)
    new_items = [it for it in all_items if it["id"] and it["id"] not in seen]
    print(f"Found {len(all_items)} total, {len(new_items)} new.")

    if not new_items:
        print("Nothing new to send.")
        return

    messages = []
    for item in new_items:
        summary = summarize(item["title"], item["text"])
        messages.append(format_message(item, summary))

    sent = send_items(bot_token, chat_id, messages)
    print(f"Sent {sent}/{len(messages)} messages to Telegram.")

    seen.update(it["id"] for it in new_items)
    state.save_seen(seen)


if __name__ == "__main__":
    main()
