"""
HistOracle — Figure Marketing Report Generator
Reads whatever sentiment data is currently available (checkpoint or final),
ranks figures, and uses an LLM to write a detailed marketing brief on the top ones.

Usage:
    python3 report.py                    # uses checkpoint if final not available
    python3 report.py --top 15          # report on top N figures (default 15)
    python3 report.py --file output/sentiment_results.json
"""

import json
import os
import time
import argparse
import logging
from datetime import datetime
from groq import Groq
from config import GROQ_API_KEY, OUTPUT_DIR, SENTIMENT_FILE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

REPORT_MODEL   = "llama-3.3-70b-versatile"   # best quality for analytical writing
REPORT_DIR     = OUTPUT_DIR


# ─────────────────────────────────────────────────────────────────────────────
# Data loading & ranking
# ─────────────────────────────────────────────────────────────────────────────

def load_sentiment_data(filepath=None):
    """Load from provided path, or whichever of final/checkpoint has more figures."""
    if filepath:
        with open(filepath) as f:
            data = json.load(f)
        logger.info(f"Loaded {len(data)} figures from {filepath}")
        return data

    final_path      = os.path.join(OUTPUT_DIR, SENTIMENT_FILE)
    checkpoint_path = os.path.join(OUTPUT_DIR, "sentiment_checkpoint.json")

    def _load(path):
        if not os.path.exists(path):
            return []
        with open(path) as f:
            return json.load(f)

    final      = _load(final_path)
    checkpoint = _load(checkpoint_path)

    if not final and not checkpoint:
        raise FileNotFoundError("No sentiment data found. Run sentiment analysis first.")

    # Use whichever has more figures (checkpoint grows during a run)
    if len(checkpoint) >= len(final):
        logger.info(f"Loaded {len(checkpoint)} figures from checkpoint")
        return checkpoint
    logger.info(f"Loaded {len(final)} figures from final results")
    return final


def rank_figures(data):
    """Return figures sorted by avg LLM sentiment score descending."""
    ranked = []
    for entry in data:
        agg   = entry.get("aggregate", {})
        score = agg.get("avg_llm_score", 0.0)
        ranked.append({
            "figure":           entry["figure"],
            "avg_score":        round(score, 4),
            "positive_pct":     agg.get("positive_pct", 0),
            "negative_pct":     agg.get("negative_pct", 0),
            "neutral_pct":      agg.get("neutral_pct", 0),
            "total_texts":      agg.get("total_texts", 0),
            "distilbert_pos":   agg.get("distilbert_positive_pct", 0),
            "sentiment_results": entry.get("sentiment_results", []),
        })
    ranked.sort(key=lambda x: x["avg_score"], reverse=True)
    return ranked


def get_top_text_samples(sentiment_results, n=12, mode="positive"):
    """Pull highest-scoring positive or lowest-scoring negative text samples."""
    if mode == "positive":
        items = sorted(sentiment_results, key=lambda x: x.get("llm_score", 0), reverse=True)
    else:
        items = sorted(sentiment_results, key=lambda x: x.get("llm_score", 0))
    samples = []
    for item in items[:n * 2]:   # oversample, then deduplicate
        preview = item.get("text_preview", "").strip()
        if preview and len(preview) > 20 and preview not in samples:
            samples.append(preview)
        if len(samples) >= n:
            break
    return samples


# ─────────────────────────────────────────────────────────────────────────────
# LLM report generation
# ─────────────────────────────────────────────────────────────────────────────

BRIEF_PROMPT = """You are a product strategist for HistOracle, an immersive AI app where users have live conversations with historical figures. You're writing the internal character selection brief for the founding team.

Analyze this Reddit sentiment data for {figure} and write a punchy, specific marketing brief. Be data-driven but opinionated.

SENTIMENT STATS:
- Average sentiment score: {avg_score:+.3f} (scale: -1.0 very negative → +1.0 very positive)
- Positive mentions: {positive_pct}%  |  Negative: {negative_pct}%  |  Neutral: {neutral_pct}%
- Sample size: {total_texts} Reddit posts and comments

TOP POSITIVE REDDIT SAMPLES (what people love):
{positive_samples}

TOP NEGATIVE/CRITICAL REDDIT SAMPLES (concerns to know):
{negative_samples}

Write a brief with these exact sections:

## WHY THEY WORK FOR HISTORACLE
2-3 sentences on why this figure creates a compelling AI conversation experience. What draws people in? What questions do they desperately want answered?

## AUDIENCE & DEMAND SIGNAL
Who specifically will want to talk to this figure? Reference the Reddit data — what communities, interests, and demographics show up in the posts?

## CONVERSATION HOOKS
3 specific, concrete topics or questions users will want to explore with this figure. Make these feel like actual opening lines, not generic themes.

## RISKS & GUARDRAILS
Be honest: any controversy, sensitivity, or editorial constraint that HistOracle needs to handle carefully with this figure? How do you make the guardrails invisible?

## LAUNCH PRIORITY
One sentence verdict: should this figure be in the Day 1 launch lineup, a Month 2 addition, or hold for later? Why?

Be specific to this figure. No generic filler."""


def generate_brief(client, figure_data):
    """Call LLM to generate a marketing brief for one figure."""
    sr       = figure_data["sentiment_results"]
    pos_samples = get_top_text_samples(sr, n=6, mode="positive")
    neg_samples = get_top_text_samples(sr, n=4, mode="negative")

    prompt = BRIEF_PROMPT.format(
        figure         = figure_data["figure"],
        avg_score      = figure_data["avg_score"],
        positive_pct   = figure_data["positive_pct"],
        negative_pct   = figure_data["negative_pct"],
        neutral_pct    = figure_data["neutral_pct"],
        total_texts    = figure_data["total_texts"],
        positive_samples = "\n".join(f"- \"{s}\"" for s in pos_samples) or "- (none)",
        negative_samples = "\n".join(f"- \"{s}\"" for s in neg_samples) or "- (none)",
    )

    for attempt in range(4):
        try:
            time.sleep(2)
            resp = client.chat.completions.create(
                model       = REPORT_MODEL,
                messages    = [{"role": "user", "content": prompt}],
                temperature = 0.4,
                max_tokens  = 900,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            if "429" in str(e) or "rate" in str(e).lower():
                wait = 30 * (attempt + 1)
                logger.warning(f"Rate limited, waiting {wait}s…")
                time.sleep(wait)
            else:
                logger.warning(f"LLM error (attempt {attempt+1}): {e}")
                time.sleep(5)
    return "(Brief generation failed — check API)"


# ─────────────────────────────────────────────────────────────────────────────
# Report assembly
# ─────────────────────────────────────────────────────────────────────────────

SCORE_BAND = [
    (0.30,  "⭐⭐⭐ HIGHLY POSITIVE"),
    (0.10,  "⭐⭐  MODERATELY POSITIVE"),
    (-0.10, "〰️  MIXED / NEUTRAL"),
    (-0.30, "🔻  MODERATELY NEGATIVE"),
    (-1.10, "❌  HIGHLY NEGATIVE"),
]

def score_band(score):
    for threshold, label in SCORE_BAND:
        if score >= threshold:
            return label
    return "❌  HIGHLY NEGATIVE"


def build_report(ranked, briefs, top_n):
    ts    = datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = []

    lines.append("=" * 72)
    lines.append("HISTORACLE — CHARACTER SELECTION REPORT")
    lines.append(f"Generated: {ts}  |  Figures analyzed: {len(ranked)}")
    lines.append("=" * 72)

    # ── Full rankings table ──────────────────────────────────────────────────
    lines.append("\n## FULL SENTIMENT RANKINGS\n")
    lines.append(f"{'Rank':<5} {'Figure':<35} {'Score':>7}  {'+':<6} {'-':<6} {'~':<6} {'Texts':>6}  Band")
    lines.append("-" * 90)
    for i, fig in enumerate(ranked, 1):
        lines.append(
            f"{i:<5} {fig['figure']:<35} {fig['avg_score']:>+7.4f}  "
            f"{fig['positive_pct']:>5.1f}% {fig['negative_pct']:>5.1f}% "
            f"{fig['neutral_pct']:>5.1f}%  {fig['total_texts']:>5}  "
            f"{score_band(fig['avg_score'])}"
        )

    # ── Detailed briefs ──────────────────────────────────────────────────────
    lines.append("\n\n" + "=" * 72)
    lines.append(f"TOP {top_n} FIGURE MARKETING BRIEFS")
    lines.append("=" * 72)

    for i, (fig, brief) in enumerate(zip(ranked[:top_n], briefs), 1):
        lines.append(f"\n{'─' * 72}")
        lines.append(
            f"#{i}  {fig['figure'].upper()}   "
            f"score: {fig['avg_score']:+.4f}  |  "
            f"+{fig['positive_pct']}% / -{fig['negative_pct']}% / ~{fig['neutral_pct']}%  |  "
            f"{fig['total_texts']} texts  |  {score_band(fig['avg_score'])}"
        )
        lines.append("─" * 72)
        lines.append(brief)

    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def run_report(filepath=None, top_n=15):
    data   = load_sentiment_data(filepath)
    ranked = rank_figures(data)

    logger.info(f"Ranked {len(ranked)} figures. Generating briefs for top {top_n}…")

    client = Groq(api_key=GROQ_API_KEY)
    briefs = []
    for i, fig in enumerate(ranked[:top_n], 1):
        logger.info(f"  [{i}/{top_n}] Generating brief for {fig['figure']} (score: {fig['avg_score']:+.4f})")
        brief = generate_brief(client, fig)
        briefs.append(brief)

    report_text = build_report(ranked, briefs, top_n)

    # Save text report
    report_path = os.path.join(REPORT_DIR, "historacle_character_report.txt")
    with open(report_path, "w") as f:
        f.write(report_text)
    logger.info(f"Text report → {report_path}")

    # Save structured JSON (rankings + briefs)
    json_out = {
        "generated_at": datetime.now().isoformat(),
        "total_figures": len(ranked),
        "rankings": [
            {**{k: v for k, v in fig.items() if k != "sentiment_results"},
             "brief": briefs[i] if i < len(briefs) else None}
            for i, fig in enumerate(ranked)
        ],
    }
    json_path = os.path.join(REPORT_DIR, "historacle_character_report.json")
    with open(json_path, "w") as f:
        json.dump(json_out, f, indent=2)
    logger.info(f"JSON report  → {json_path}")

    # Print to console
    print("\n" + report_text)
    return json_out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="HistOracle Character Marketing Report")
    parser.add_argument("--file", type=str, default=None,
                        help="Path to sentiment JSON (defaults to checkpoint/results)")
    parser.add_argument("--top",  type=int, default=15,
                        help="Number of top figures to write briefs for (default 15)")
    args = parser.parse_args()

    run_report(filepath=args.file, top_n=args.top)
