import json
import time
import os
import gc
import math
import logging
import psutil
from tqdm import tqdm
from groq import Groq
from groq import RateLimitError as GroqRateLimitError
from transformers import pipeline as hf_pipeline, AutoTokenizer, AutoModelForSequenceClassification
from config import (
    GROQ_API_KEY, GROQ_MODEL_POOL, UTILIZATION,
    SENTIMENT_BATCH_SIZE, MAX_RETRIES, OUTPUT_DIR, RAW_DATA_FILE, SENTIMENT_FILE
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

RAM_THRESHOLD_MB     = 1000
TOKENS_PER_CALL      = 1_350   # approximate tokens per batch of 10 texts


# ─────────────────────────────────────────────────────────────────────────────
# Model pool — picks the next-available model rather than naive round-robin
# ─────────────────────────────────────────────────────────────────────────────

def _min_interval(rpm: int, tpm: int, utilization: float, tokens_per_call: int) -> float:
    """Return the minimum seconds between calls to stay under 80% of both limits."""
    rpm_interval = 60.0 / (rpm * utilization)
    tpm_interval = (60.0 * tokens_per_call) / (tpm * utilization)
    return max(rpm_interval, tpm_interval)


class ModelPool:
    """
    Manages a pool of Groq models.  Each call picks the model whose next-available
    time is soonest, sleeps until that slot opens, then fires the request.
    Tracks daily call count per model and respects 80% of RPD.
    Falls back to next model on any failure.
    """

    def __init__(self, client: Groq, pool_config: list, utilization: float,
                 tokens_per_call: int = TOKENS_PER_CALL):
        self.client = client
        self.slots  = []
        for name, rpm, tpm, rpd in pool_config:
            interval    = _min_interval(rpm, tpm, utilization, tokens_per_call)
            daily_limit = int(rpd * utilization)
            self.slots.append({
                "name":        name,
                "interval":    interval,
                "daily_limit": daily_limit,
                "daily_calls": 0,
                "next_at":     0.0,        # monotonic timestamp when available
                "failures":    0,
            })
            logger.info(f"  [{name}]  interval={interval:.1f}s  daily_limit={daily_limit}")

    def _pick(self):
        """Return the available slot with the earliest next_at time."""
        now = time.monotonic()
        # Decay failure count: 1 failure forgiven per 5 minutes of cooldown
        for s in self.slots:
            if s["failures"] > 0 and now > s["next_at"]:
                s["failures"] = max(0, s["failures"] - 1)

        available = [s for s in self.slots
                     if s["daily_calls"] < s["daily_limit"] and s["failures"] < 5]
        if not available:
            # Hard reset failure counts — all models must be tried again
            for s in self.slots:
                s["failures"] = 0
            available = [s for s in self.slots if s["daily_calls"] < s["daily_limit"]]
        if not available:
            raise RuntimeError("All models have hit their daily request limit")
        return min(available, key=lambda s: s["next_at"])

    def complete(self, prompt: str, max_tokens: int = 1500) -> str:
        """Return LLM text response, trying models in order of availability."""
        last_exc = None
        for _ in range(MAX_RETRIES * len(self.slots)):
            slot = self._pick()

            # Sleep until this slot is available
            wait = slot["next_at"] - time.monotonic()
            if wait > 0:
                time.sleep(wait)

            try:
                resp = self.client.chat.completions.create(
                    model       = slot["name"],
                    messages    = [{"role": "user", "content": prompt}],
                    temperature = 0.1,
                    max_tokens  = max_tokens,
                )
                slot["next_at"]     = time.monotonic() + slot["interval"]
                slot["daily_calls"] += 1
                slot["failures"]     = 0
                return resp.choices[0].message.content.strip()

            except GroqRateLimitError as e:
                slot["failures"]  += 1
                # Push next_at far out so this model is deprioritised
                slot["next_at"]    = time.monotonic() + slot["interval"] * 4
                logger.warning(f"429 on [{slot['name']}] — backing off, trying next model")
                last_exc = e

            except Exception as e:
                slot["failures"]  += 1
                slot["next_at"]    = time.monotonic() + slot["interval"]
                logger.warning(f"Error on [{slot['name']}]: {e}")
                last_exc = e

        raise RuntimeError(f"ModelPool exhausted all retries. Last error: {last_exc}")

    def status(self) -> str:
        parts = [f"{s['name'].split('/')[-1]}:{s['daily_calls']}/{s['daily_limit']}"
                 for s in self.slots]
        return "  ".join(parts)


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────

def check_ram():
    free_mb = psutil.virtual_memory().available / 1024 / 1024
    if free_mb < RAM_THRESHOLD_MB:
        logger.warning(f"Low RAM ({free_mb:.0f}MB free). Pausing 10s…")
        gc.collect()
        time.sleep(10)


def load_distilbert():
    logger.info("Loading DistilBERT sentiment model…")
    tokenizer  = AutoTokenizer.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
    model      = AutoModelForSequenceClassification.from_pretrained(
                     "distilbert-base-uncased-finetuned-sst-2-english")
    return hf_pipeline("sentiment-analysis", model=model, tokenizer=tokenizer, device=-1)


def analyze_text_distilbert(texts, classifier):
    results = []
    for text in texts:
        try:
            out = classifier(text[:512], truncation=True)[0]
            results.append({"distilbert_label": out["label"], "distilbert_score": out["score"]})
        except Exception as e:
            logger.debug(f"DistilBERT error: {e}")
            results.append({"distilbert_label": "UNKNOWN", "distilbert_score": 0.0})
        check_ram()
    return results


def _extract_json_array(content: str):
    # Strip <think>...</think> reasoning blocks (qwen3 etc.)
    import re
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
    if "[" not in content:
        return None
    content = content[content.index("["):]
    if "]" not in content:
        return None
    content = content[:content.rindex("]") + 1]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Prompt
# ─────────────────────────────────────────────────────────────────────────────

SENTIMENT_PROMPT = """You are a sentiment analysis expert. Analyze these Reddit texts about the historical figure "{figure}".

For each text output a JSON array element with:
- "score": float -1.0 (very negative) to 1.0 (very positive)
- "label": "positive", "negative", or "neutral"

Focus on how the author feels about {figure} specifically.
Return ONLY a valid JSON array with exactly {n} elements. No explanation, no markdown.

Texts:
{texts}"""


# ─────────────────────────────────────────────────────────────────────────────
# Batch analyzer
# ─────────────────────────────────────────────────────────────────────────────

def analyze_batch(texts: list, figure_name: str, pool: ModelPool) -> list:
    numbered = "\n".join([f"{i+1}. {t[:400]}" for i, t in enumerate(texts)])
    prompt   = SENTIMENT_PROMPT.format(figure=figure_name, n=len(texts), texts=numbered)

    for attempt in range(MAX_RETRIES):
        try:
            content = pool.complete(prompt, max_tokens=1500)
            parsed  = _extract_json_array(content)
            if parsed is not None and len(parsed) == len(texts):
                return parsed
            logger.warning(
                f"Parse issue (attempt {attempt+1}): "
                f"got {len(parsed) if parsed else 'None'} items, expected {len(texts)}. "
                f"Preview: {content[:100]}"
            )
        except RuntimeError as e:
            logger.error(f"Pool error: {e}")
            break
        except Exception as e:
            logger.warning(f"Batch error (attempt {attempt+1}): {e}")
            time.sleep(2 ** attempt)

    logger.warning("Returning neutral defaults for this batch")
    return [{"score": 0.0, "label": "neutral"} for _ in texts]


# ─────────────────────────────────────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────────────────────────────────────

def get_texts_for_figure(figure_data):
    texts, sources = [], []
    for post in figure_data.get("posts", []):
        text = (post.get("title", "") + " " + post.get("body", "")).strip()
        if len(text) > 10:
            texts.append(text[:512])
            sources.append({"type": "post", "id": post.get("id"), "score": post.get("score", 0)})
    for comment in figure_data.get("comments", []):
        text = comment.get("text", "").strip()
        if len(text) > 10:
            texts.append(text[:512])
            sources.append({"type": "comment", "post_id": comment.get("post_id"), "score": comment.get("score", 0)})
    return texts, sources


def aggregate_figure_sentiment(sentiment_results):
    if not sentiment_results:
        return {"avg_llm_score": 0.0, "positive_pct": 0, "negative_pct": 0,
                "neutral_pct": 0, "total_texts": 0}
    scores = [r.get("llm_score", 0.0) for r in sentiment_results]
    labels = [r.get("llm_label", "neutral") for r in sentiment_results]
    total  = len(labels)
    return {
        "avg_llm_score":           round(sum(scores) / total, 4),
        "positive_pct":            round(labels.count("positive") / total * 100, 1),
        "negative_pct":            round(labels.count("negative") / total * 100, 1),
        "neutral_pct":             round(labels.count("neutral")  / total * 100, 1),
        "total_texts":             total,
        "distilbert_positive_pct": round(
            sum(1 for r in sentiment_results if r.get("distilbert_label") == "POSITIVE") / total * 100, 1
        ),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Main entry point
# ─────────────────────────────────────────────────────────────────────────────

def run_sentiment(dataset=None):
    if dataset is None:
        raw_path = os.path.join(OUTPUT_DIR, RAW_DATA_FILE)
        with open(raw_path) as f:
            raw = json.load(f)
        dataset = raw.get("dataset", raw) if isinstance(raw, dict) else raw

    logger.info("Initialising model pool…")
    client = Groq(api_key=GROQ_API_KEY)
    pool   = ModelPool(client, GROQ_MODEL_POOL, UTILIZATION)

    classifier = load_distilbert()

    enriched        = []
    checkpoint_path = os.path.join(OUTPUT_DIR, "sentiment_checkpoint.json")
    done_figures    = set()

    if os.path.exists(checkpoint_path):
        with open(checkpoint_path) as f:
            enriched = json.load(f)
        done_figures = {e["figure"] for e in enriched}
        logger.info(f"Resuming from checkpoint — already done: {done_figures}")

    for figure_data in tqdm(dataset, desc="Sentiment analysis"):
        figure_name = figure_data["figure"]
        if figure_name in done_figures:
            continue

        texts, sources = get_texts_for_figure(figure_data)
        if not texts:
            logger.warning(f"No texts for {figure_name}")
            enriched.append({**figure_data, "sentiment_results": [],
                             "aggregate": aggregate_figure_sentiment([])})
            continue

        n_batches = math.ceil(len(texts) / SENTIMENT_BATCH_SIZE)
        logger.info(f"'{figure_name}' — {len(texts)} texts, {n_batches} batches")

        # Pass 1: DistilBERT (local, no rate limits)
        distilbert_results = analyze_text_distilbert(texts, classifier)

        # Pass 2: LLM pool
        llm_results = []
        for i in range(0, len(texts), SENTIMENT_BATCH_SIZE):
            batch        = texts[i:i + SENTIMENT_BATCH_SIZE]
            batch_result = analyze_batch(batch, figure_name, pool)
            llm_results.extend(batch_result)
            check_ram()

        sentiment_results = []
        for idx, (source, db, lr) in enumerate(zip(sources, distilbert_results, llm_results)):
            sentiment_results.append({
                **source,
                "text_preview":     texts[idx][:100],
                "distilbert_label": db.get("distilbert_label"),
                "distilbert_score": db.get("distilbert_score"),
                "llm_score":        lr.get("score", 0.0),
                "llm_label":        lr.get("label", "neutral"),
            })

        aggregate = aggregate_figure_sentiment(sentiment_results)
        enriched.append({
            "figure":            figure_name,
            "aggregate":         aggregate,
            "sentiment_results": sentiment_results,
        })

        with open(checkpoint_path, "w") as f:
            json.dump(enriched, f, indent=2)

        logger.info(f"  Pool usage: {pool.status()}")
        gc.collect()
        time.sleep(1)

    output_path = os.path.join(OUTPUT_DIR, SENTIMENT_FILE)
    with open(output_path, "w") as f:
        json.dump(enriched, f, indent=2)
    logger.info(f"Saved → {output_path}")
    return enriched


if __name__ == "__main__":
    run_sentiment()
