"""Summarize article text using a free Hugging Face Inference model.

Falls back to a plain truncation of the source text (or just the title)
if the API call fails, so the bot still works even when the model is
rate-limited or briefly unavailable.
"""
from huggingface_hub import InferenceClient

MAX_INPUT_CHARS = 3000  # keep requests small/fast on the free tier


def _truncate(text, length=280):
    text = " ".join(text.split())
    if len(text) <= length:
        return text
    return text[:length].rsplit(" ", 1)[0] + "..."


def build_summarizer(hf_token, model):
    client = InferenceClient(model=model, token=hf_token)

    def summarize(title, text):
        text = (text or "").strip()
        if not text:
            return None  # nothing to summarize, caller will just show the title
        try:
            result = client.summarization(text[:MAX_INPUT_CHARS])
            summary = getattr(result, "summary_text", None) or str(result)
            return _truncate(summary, 400)
        except Exception as e:
            print(f"[summarize] falling back for '{title[:60]}': {e}")
            return _truncate(text, 280)

    return summarize
