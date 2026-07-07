# latest-ml-news

Pulls the latest ML/AI/deep-learning news from a curated set of blogs (via RSS),
Reddit, Hacker News, and arXiv, summarizes each new item with a free Hugging
Face model, and sends it to you as Telegram messages. Keeps track of what it
already sent so re-runs only deliver new items.

## 1. Create a Telegram bot and get your chat ID

1. In Telegram, message **@BotFather** → `/newbot` → follow the prompts.
   BotFather gives you a token like `123456789:AAExample...`. Save it.
2. Send any message to your new bot (search its username and hit Start).
3. Get your chat ID by visiting, in a browser, while logged into Telegram:
   `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates`
   After you've messaged the bot, this JSON response contains
   `"chat":{"id": <NUMBER>, ...}` — that number is your `TELEGRAM_CHAT_ID`.

## 2. Get a free Hugging Face token

1. Create an account at https://huggingface.co if you don't have one.
2. Go to https://huggingface.co/settings/tokens → **New token** → role "Read".
3. Copy the token (starts with `hf_`).

Note: the free Inference API has rate limits and can occasionally be slow to
"cold start" a model. `main.py` falls back to a plain text excerpt if a
summarization call fails, so the bot still delivers news either way.

## 3. Configure

```bash
cp .env.example .env
# edit .env and fill in TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, HF_TOKEN
```

## 4. Install and run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

The first run will likely send a burst of messages (everything currently
in each feed). After that, only new items are sent since a `seen.json`
file tracks what's already been delivered.

## 5. Run on your server on a schedule

SSH into your server, clone/copy this project, repeat steps 3–4 to set up
the venv and `.env`, then add a cron job. Edit the crontab:

```bash
crontab -e
```

Add a line to run every 3 hours (adjust the path and interval as you like):

```
0 */3 * * * cd /path/to/latest-ml-news && /path/to/latest-ml-news/.venv/bin/python main.py >> /path/to/latest-ml-news/run.log 2>&1
```

Save and exit — cron picks it up automatically, no reload needed.

## A note on Reddit

Reddit's public JSON endpoints (`reddit.com/r/<sub>/top.json`) require no
login, but Reddit aggressively blocks anonymous requests from datacenter/cloud
IPs with a 403. Whether this affects you depends on your server's IP —
worth testing after deployment. If it's blocked, the script logs a warning
and simply skips Reddit for that run (everything else still works). A more
reliable alternative if you hit this consistently: create a free Reddit
"script" app at https://www.reddit.com/prefs/apps and use `praw` with OAuth
instead of the anonymous JSON endpoint — ask me if you want this swapped in.

## Customizing sources

Edit `sources.py`:
- `RSS_FEEDS` — dict of name → RSS URL for blogs to follow.
- `REDDIT_SUBREDDITS` — list of subreddit names (read-only, no Reddit API
  credentials needed).
- `HN_QUERY` — Hacker News Algolia search query.
- `ARXIV_QUERY` — arXiv category filter.

Adjust `ITEMS_PER_SOURCE` in `.env` to control how many items are pulled per
source per run.
