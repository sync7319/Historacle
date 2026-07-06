"""
nemotron_analysis.py — Deep audience analysis using NVIDIA Nemotron Ultra 253B

Reads from existing raw_reddit_data.json and sentiment_checkpoint.json.
No new scraping. Samples top 25 texts per figure (by Reddit score),
sends them to Nemotron for thematic + audience intelligence analysis,
then runs a cross-figure synthesis for operational recommendations.

Usage:
    python3 nemotron_analysis.py
    python3 nemotron_analysis.py --api-key YOUR_KEY
    python3 nemotron_analysis.py --figures "Cleopatra,Einstein"  # test subset
"""

import json
import time
import os
import re
import logging
import argparse
import requests
from datetime import datetime
from typing import Optional, List
from tqdm import tqdm
from config import (
    NVIDIA_API_KEY, NEMOTRON_RPM, OUTPUT_DIR,
    RAW_DATA_FILE, HISTORICAL_FIGURES
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────────────────

NEMOTRON_ENDPOINT  = "https://integrate.api.nvidia.com/v1/chat/completions"
NEMOTRON_MODEL     = "nvidia/llama-3.1-nemotron-ultra-253b-v1"
UTILIZATION        = 0.80
TEXTS_PER_FIGURE   = 25   # top 15 posts + top 10 comments by score
MAX_TEXT_LEN       = 300  # chars per text in prompt
MAX_RETRIES        = 3

CHECKPOINT_FILE    = os.path.join(OUTPUT_DIR, "nemotron_checkpoint.json")
OUTPUT_FILE        = os.path.join(OUTPUT_DIR, "nemotron_analysis.json")
REPORT_FILE        = os.path.join(OUTPUT_DIR, "nemotron_summary_report.txt")

SENTIMENT_CHECKPOINT = os.path.join(OUTPUT_DIR, "sentiment_checkpoint.json")


# ─────────────────────────────────────────────────────────────────────────────
# Nemotron API client
# ─────────────────────────────────────────────────────────────────────────────

class NemotronClient:
    """Rate-limited wrapper for the NVIDIA Nemotron API (OpenAI-compatible)."""

    def __init__(self, api_key: str, rpm: int = NEMOTRON_RPM):
        self.api_key      = api_key
        self.min_interval = 60.0 / (rpm * UTILIZATION)  # ~1.875s at 80%
        self.next_at      = 0.0
        self.call_count   = 0

    def complete(self, system_prompt: str, user_prompt: str,
                 max_tokens: int = 4000, temperature: float = 0.2) -> str:
        wait = self.next_at - time.monotonic()
        if wait > 0:
            time.sleep(wait)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type":  "application/json",
        }
        payload = {
            "model":       NEMOTRON_MODEL,
            "messages":    [
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens":  max_tokens,
            "chat_template_kwargs": {"thinking": False},
        }

        backoff = 15
        for attempt in range(MAX_RETRIES):
            try:
                resp = requests.post(NEMOTRON_ENDPOINT, headers=headers,
                                     json=payload, timeout=120)
                if resp.status_code == 200:
                    self.next_at = time.monotonic() + self.min_interval
                    self.call_count += 1
                    msg     = resp.json()["choices"][0]["message"]
                    content = msg.get("content") or ""
                    # Nemotron Ultra routes response through reasoning_content when a
                    # system prompt is present — fall back to it if content is empty/null
                    if not content or content.strip() in ("", "None"):
                        content = msg.get("reasoning_content") or ""
                    return content.strip()
                elif resp.status_code == 429:
                    logger.warning(f"429 rate limit — waiting {backoff}s")
                    time.sleep(backoff)
                    backoff *= 2
                else:
                    resp.raise_for_status()
            except requests.exceptions.Timeout:
                logger.warning(f"Timeout on attempt {attempt+1}, retrying…")
                time.sleep(5)
            except Exception as e:
                logger.warning(f"API error attempt {attempt+1}: {e}")
                time.sleep(5)

        raise RuntimeError("NemotronClient: max retries exceeded")


# ─────────────────────────────────────────────────────────────────────────────
# Data helpers
# ─────────────────────────────────────────────────────────────────────────────

def load_raw_data() -> list:
    path = os.path.join(OUTPUT_DIR, RAW_DATA_FILE)
    with open(path) as f:
        raw = json.load(f)
    return raw.get("dataset", raw) if isinstance(raw, dict) else raw


def load_sentiment_index() -> dict:
    """Returns {figure_name: aggregate_dict} for figures already scored."""
    if not os.path.exists(SENTIMENT_CHECKPOINT):
        return {}
    with open(SENTIMENT_CHECKPOINT) as f:
        data = json.load(f)
    return {entry["figure"]: entry["aggregate"] for entry in data}


def sample_texts(figure_data: dict, n_posts: int = 15, n_comments: int = 10) -> list:
    """Return top texts by Reddit score — list of (text, score, type) tuples."""
    posts    = sorted(figure_data.get("posts",    []), key=lambda x: x.get("score", 0), reverse=True)
    comments = sorted(figure_data.get("comments", []), key=lambda x: x.get("score", 0), reverse=True)

    results = []
    for p in posts[:n_posts]:
        text = (p.get("title", "") + " " + p.get("body", "")).strip()
        if len(text) > 10:
            results.append({"text": text[:MAX_TEXT_LEN], "score": p.get("score", 0), "type": "post"})

    for c in comments[:n_comments]:
        text = c.get("text", "").strip()
        if len(text) > 10:
            results.append({"text": text[:MAX_TEXT_LEN], "score": c.get("score", 0), "type": "comment"})

    return results


def extract_json_object(content: str) -> Optional[dict]:
    """Parse JSON object from LLM response, stripping <think> tags."""
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL).strip()
    if "{" not in content:
        return None
    start = content.index("{")
    # Walk forward counting braces to find matching close
    depth = 0
    end   = -1
    for i, ch in enumerate(content[start:], start):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i
                break
    if end == -1:
        return None
    try:
        return json.loads(content[start:end + 1])
    except json.JSONDecodeError:
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Prompts
# ─────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = (
    "You are a senior audience research analyst for HistOracle, an AI app where users "
    "have live conversations with historical figures. You analyze Reddit discourse to produce "
    "actionable audience intelligence. Always respond with valid JSON only — no markdown, "
    "no explanation outside the JSON structure."
)

FIGURE_PROMPT_TEMPLATE = """\
Analyze these {n} top-engagement Reddit texts about {figure}. These are the highest-upvoted \
posts and comments from subreddits including r/history, r/AskHistorians, r/todayilearned, \
and r/AskReddit.

TEXTS:
{texts}

{sentiment_block}

Return a JSON object with EXACTLY this structure (no extra keys):
{{
  "figure": "{figure}",
  "themes": [
    {{"theme": "string", "frequency": "high|medium|low", "example_topics": ["string", "string"]}}
  ],
  "sentiment_drivers": {{
    "positive_drivers": ["specific reason people feel positively"],
    "negative_drivers": ["specific reason people feel negatively"],
    "emotional_triggers": ["what sparks strong reactions"]
  }},
  "engagement_drivers": {{
    "discussion_sparks": ["topics that generate long comment threads"],
    "viral_potential": ["content types that get high upvotes"],
    "question_magnets": ["questions people keep asking"]
  }},
  "controversy_flags": {{
    "recurring_debates": ["string"],
    "sensitivity_areas": ["string"],
    "risk_level": "low|medium|high",
    "mitigation_notes": "string"
  }},
  "audience_segments": [
    {{
      "segment": "string",
      "interest_type": "educational|entertainment|philosophical|practical",
      "estimated_share": "~X%",
      "engagement_style": "string"
    }}
  ],
  "chat_app_suitability": {{
    "score": 7,
    "strengths": ["string"],
    "weaknesses": ["string"],
    "recommended_persona_traits": ["string"],
    "conversation_hooks": ["specific opening line a user would try"],
    "launch_tier": "day1|month2|later",
    "launch_rationale": "string"
  }}
}}"""

SYNTHESIS_PROMPT_TEMPLATE = """\
You are synthesizing audience research across {n} historical figures for HistOracle's \
launch strategy. Below are compressed per-figure analysis summaries.

FIGURE SUMMARIES:
{summaries}

Return a JSON object with EXACTLY this structure:
{{
  "launch_strategy": {{
    "day1_lineup": [
      {{"figure": "string", "suitability_score": 9, "rationale": "string", "target_audience": "string"}}
    ],
    "month2_additions": [
      {{"figure": "string", "rationale": "string"}}
    ],
    "hold_for_later": [
      {{"figure": "string", "reason": "string"}}
    ]
  }},
  "audience_insights": {{
    "primary_segments": [
      {{
        "segment": "string",
        "size_estimate": "string",
        "top_figures": ["string"],
        "content_strategy": "string"
      }}
    ],
    "cross_segment_opportunities": ["string"]
  }},
  "content_strategy": {{
    "thematic_clusters": [
      {{
        "cluster_name": "string",
        "figures": ["string"],
        "shared_themes": ["string"],
        "marketing_angle": "string"
      }}
    ],
    "controversy_management": {{
      "high_risk_figures": ["string"],
      "mitigation_framework": "string"
    }}
  }},
  "operational_recommendations": {{
    "efficiency_improvements": ["specific data-driven recommendation"],
    "resource_allocation": "string describing where to invest dev/content effort",
    "kpi_suggestions": ["measurable KPI with target"],
    "phased_rollout_rationale": "string"
  }},
  "descriptive_analytics_summary": {{
    "sentiment_distribution": "string describing the overall pattern across figures",
    "engagement_patterns": "string",
    "theme_frequency_analysis": "string",
    "audience_composition": "string"
  }}
}}"""


# ─────────────────────────────────────────────────────────────────────────────
# Per-figure analysis
# ─────────────────────────────────────────────────────────────────────────────

def build_figure_prompt(figure_name: str, texts: list, sentiment: Optional[dict]) -> str:
    numbered = "\n".join(
        f"{i+1}. [{t['type'].upper()} score:{t['score']}] {t['text']}"
        for i, t in enumerate(texts)
    )

    if sentiment:
        sentiment_block = (
            f"EXISTING SENTIMENT DATA (from prior analysis of {sentiment.get('total_texts', 0)} texts):\n"
            f"  Avg score: {sentiment.get('avg_llm_score', 'N/A')} (scale -1.0 to +1.0)\n"
            f"  Positive: {sentiment.get('positive_pct', 'N/A')}% | "
            f"Negative: {sentiment.get('negative_pct', 'N/A')}% | "
            f"Neutral: {sentiment.get('neutral_pct', 'N/A')}%\n"
        )
    else:
        sentiment_block = ""

    return FIGURE_PROMPT_TEMPLATE.format(
        figure=figure_name,
        n=len(texts),
        texts=numbered,
        sentiment_block=sentiment_block,
    )


def analyze_figure(figure_name: str, texts: list, sentiment: Optional[dict],
                   client: NemotronClient) -> dict:
    prompt = build_figure_prompt(figure_name, texts, sentiment)

    for attempt in range(MAX_RETRIES):
        try:
            content = client.complete(SYSTEM_PROMPT, prompt, max_tokens=3000)
            parsed  = extract_json_object(content)
            if parsed is not None:
                return parsed
            logger.warning(f"[{figure_name}] JSON parse failed attempt {attempt+1}. "
                           f"Preview: {content[:150]}")
        except RuntimeError as e:
            logger.error(f"[{figure_name}] API exhausted: {e}")
            break
        except Exception as e:
            logger.warning(f"[{figure_name}] Error attempt {attempt+1}: {e}")
            time.sleep(3)

    logger.error(f"[{figure_name}] All retries failed, storing error placeholder")
    return {"figure": figure_name, "error": "analysis_failed"}


# ─────────────────────────────────────────────────────────────────────────────
# Cross-figure synthesis
# ─────────────────────────────────────────────────────────────────────────────

def compress_summary(analysis: dict) -> str:
    """Reduce a figure analysis to ~150 tokens for the synthesis prompt."""
    if "error" in analysis:
        return f"{analysis['figure']}: analysis unavailable"

    fig    = analysis.get("figure", "Unknown")
    suit   = analysis.get("chat_app_suitability", {})
    flags  = analysis.get("controversy_flags", {})
    themes = analysis.get("themes", [])

    score  = suit.get("score", "N/A")
    tier   = suit.get("launch_tier", "N/A")
    risk   = flags.get("risk_level", "N/A")
    rationale = suit.get("launch_rationale", "")[:120]
    top_themes = ", ".join(t["theme"] for t in themes[:3])

    return (
        f"{fig}: score={score}/10, tier={tier}, risk={risk}, "
        f"themes=[{top_themes}], rationale={rationale}"
    )


def run_synthesis(figure_analyses: list, client: NemotronClient) -> dict:
    summaries = "\n".join(
        f"{i+1}. {compress_summary(a)}"
        for i, a in enumerate(figure_analyses)
    )
    prompt = SYNTHESIS_PROMPT_TEMPLATE.format(
        n=len(figure_analyses),
        summaries=summaries,
    )

    for attempt in range(MAX_RETRIES):
        try:
            content = client.complete(SYSTEM_PROMPT, prompt, max_tokens=5000)
            parsed  = extract_json_object(content)
            if parsed is not None:
                return parsed
            logger.warning(f"Synthesis JSON parse failed attempt {attempt+1}. "
                           f"Preview: {content[:150]}")
        except Exception as e:
            logger.warning(f"Synthesis error attempt {attempt+1}: {e}")
            time.sleep(3)

    return {"error": "synthesis_failed"}


# ─────────────────────────────────────────────────────────────────────────────
# Text report generator
# ─────────────────────────────────────────────────────────────────────────────

def build_text_report(figure_analyses: list, synthesis: dict) -> str:
    lines = []
    lines.append("=" * 72)
    lines.append("HISTORACLE — OPERATIONAL IMPROVEMENTS ANALYSIS")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Model: {NEMOTRON_MODEL}")
    lines.append(f"Figures analyzed: {len(figure_analyses)}")
    lines.append("=" * 72)

    # ── Figure suitability ranking ──
    lines.append("\n── FIGURE SUITABILITY RANKING (by chat app score) ──\n")
    ranked = sorted(
        [a for a in figure_analyses if "error" not in a],
        key=lambda x: x.get("chat_app_suitability", {}).get("score", 0),
        reverse=True,
    )
    lines.append(f"{'Rank':<5} {'Figure':<25} {'Score':>6} {'Tier':<10} {'Risk':<8}")
    lines.append("-" * 60)
    for i, a in enumerate(ranked, 1):
        suit  = a.get("chat_app_suitability", {})
        flags = a.get("controversy_flags", {})
        lines.append(
            f"{i:<5} {a['figure']:<25} {suit.get('score', 'N/A'):>6} "
            f"{suit.get('launch_tier', 'N/A'):<10} {flags.get('risk_level', 'N/A'):<8}"
        )

    # ── Launch strategy ──
    ls = synthesis.get("launch_strategy", {})
    if ls:
        lines.append("\n\n── DAY 1 LAUNCH LINEUP ──\n")
        for entry in ls.get("day1_lineup", []):
            lines.append(f"  {entry.get('figure')}")
            lines.append(f"    Rationale: {entry.get('rationale', '')}")
            lines.append(f"    Target: {entry.get('target_audience', '')}\n")

        lines.append("\n── MONTH 2 ADDITIONS ──\n")
        for entry in ls.get("month2_additions", []):
            lines.append(f"  {entry.get('figure')}: {entry.get('rationale', '')}")

        lines.append("\n\n── HOLD FOR LATER ──\n")
        for entry in ls.get("hold_for_later", []):
            lines.append(f"  {entry.get('figure')}: {entry.get('reason', '')}")

    # ── Audience insights ──
    ai = synthesis.get("audience_insights", {})
    if ai:
        lines.append("\n\n── PRIMARY AUDIENCE SEGMENTS ──\n")
        for seg in ai.get("primary_segments", []):
            lines.append(f"  Segment: {seg.get('segment')} ({seg.get('size_estimate', '')})")
            lines.append(f"  Top figures: {', '.join(seg.get('top_figures', []))}")
            lines.append(f"  Content strategy: {seg.get('content_strategy', '')}\n")

    # ── Operational recommendations ──
    ops = synthesis.get("operational_recommendations", {})
    if ops:
        lines.append("\n── OPERATIONAL RECOMMENDATIONS ──\n")
        for rec in ops.get("efficiency_improvements", []):
            lines.append(f"  • {rec}")
        lines.append(f"\n  Resource allocation: {ops.get('resource_allocation', '')}")
        lines.append("\n  KPIs:")
        for kpi in ops.get("kpi_suggestions", []):
            lines.append(f"    - {kpi}")

    # ── Content strategy ──
    cs = synthesis.get("content_strategy", {})
    if cs:
        lines.append("\n\n── THEMATIC CONTENT CLUSTERS ──\n")
        for cluster in cs.get("thematic_clusters", []):
            lines.append(f"  Cluster: {cluster.get('cluster_name')}")
            lines.append(f"  Figures: {', '.join(cluster.get('figures', []))}")
            lines.append(f"  Marketing angle: {cluster.get('marketing_angle', '')}\n")

        cm = cs.get("controversy_management", {})
        if cm:
            lines.append(f"\n  High-risk figures: {', '.join(cm.get('high_risk_figures', []))}")
            lines.append(f"  Mitigation: {cm.get('mitigation_framework', '')}")

    # ── Descriptive analytics summary ──
    das = synthesis.get("descriptive_analytics_summary", {})
    if das:
        lines.append("\n\n── DESCRIPTIVE ANALYTICS SUMMARY ──\n")
        lines.append(f"  Sentiment distribution: {das.get('sentiment_distribution', '')}")
        lines.append(f"  Engagement patterns: {das.get('engagement_patterns', '')}")
        lines.append(f"  Theme frequency: {das.get('theme_frequency_analysis', '')}")
        lines.append(f"  Audience composition: {das.get('audience_composition', '')}")

    # ── Per-figure deep insights ──
    lines.append("\n\n" + "=" * 72)
    lines.append("PER-FIGURE DEEP INSIGHTS")
    lines.append("=" * 72)
    for a in ranked:
        lines.append(f"\n▶ {a['figure']}")
        themes = a.get("themes", [])
        if themes:
            lines.append(f"  Themes: {', '.join(t['theme'] + '(' + t['frequency'] + ')' for t in themes)}")
        sd = a.get("sentiment_drivers", {})
        if sd.get("positive_drivers"):
            lines.append(f"  Positive drivers: {'; '.join(sd['positive_drivers'][:2])}")
        if sd.get("negative_drivers"):
            lines.append(f"  Negative drivers: {'; '.join(sd['negative_drivers'][:2])}")
        suit = a.get("chat_app_suitability", {})
        hooks = suit.get("conversation_hooks", [])
        if hooks:
            lines.append(f"  Opening hooks: {hooks[0]}")

    lines.append("\n" + "=" * 72)
    return "\n".join(lines)


# ─────────────────────────────────────────────────────────────────────────────
# Main orchestrator
# ─────────────────────────────────────────────────────────────────────────────

def run_nemotron_analysis(api_key: str, filter_figures: Optional[List[str]] = None):
    logger.info("Loading raw Reddit data…")
    dataset = load_raw_data()

    logger.info("Loading existing sentiment scores…")
    sentiment_index = load_sentiment_index()
    logger.info(f"  Sentiment data available for {len(sentiment_index)} figures")

    # Filter to requested figures if provided
    if filter_figures:
        dataset = [d for d in dataset if d["figure"] in filter_figures]
        logger.info(f"  Filtered to {len(dataset)} figures: {filter_figures}")

    client = NemotronClient(api_key)

    # Load checkpoint
    figure_analyses = []
    done_figures    = set()
    if os.path.exists(CHECKPOINT_FILE):
        with open(CHECKPOINT_FILE) as f:
            figure_analyses = json.load(f)
        done_figures = {a["figure"] for a in figure_analyses}
        logger.info(f"Resuming from checkpoint — {len(done_figures)} already done: "
                    f"{sorted(done_figures)}")

    # Phase 1: per-figure analysis
    remaining = [d for d in dataset if d["figure"] not in done_figures]
    logger.info(f"Phase 1: analyzing {len(remaining)} figures…")

    for figure_data in tqdm(remaining, desc="Nemotron analysis"):
        figure_name = figure_data["figure"]
        texts       = sample_texts(figure_data)

        if not texts:
            logger.warning(f"No texts for {figure_name}, skipping")
            figure_analyses.append({"figure": figure_name, "error": "no_texts"})
        else:
            logger.info(f"  [{figure_name}] {len(texts)} texts sampled "
                        f"(sentiment={'yes' if figure_name in sentiment_index else 'no'})")
            sentiment = sentiment_index.get(figure_name)
            result    = analyze_figure(figure_name, texts, sentiment, client)
            figure_analyses.append(result)

        # Checkpoint after each figure
        with open(CHECKPOINT_FILE, "w") as f:
            json.dump(figure_analyses, f, indent=2)

    logger.info(f"Phase 1 complete. Total API calls so far: {client.call_count}")

    # Phase 2: cross-figure synthesis
    logger.info("Phase 2: running cross-figure synthesis…")
    synthesis = run_synthesis(figure_analyses, client)
    logger.info(f"Synthesis complete. Total API calls: {client.call_count}")

    # Save full output
    output = {
        "generated_at":        datetime.now().isoformat(),
        "model":               NEMOTRON_MODEL,
        "total_figures":       len(figure_analyses),
        "api_calls_used":      client.call_count,
        "figure_analyses":     figure_analyses,
        "cross_figure_synthesis": synthesis,
    }
    with open(OUTPUT_FILE, "w") as f:
        json.dump(output, f, indent=2)
    logger.info(f"Saved → {OUTPUT_FILE}")

    # Build and save text report
    report = build_text_report(figure_analyses, synthesis)
    with open(REPORT_FILE, "w") as f:
        f.write(report)
    logger.info(f"Saved → {REPORT_FILE}")

    return output


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Nemotron deep analysis for HistOracle")
    parser.add_argument("--api-key",  default=NVIDIA_API_KEY,
                        help="NVIDIA API key (overrides config)")
    parser.add_argument("--figures",  default=None,
                        help="Comma-separated subset of figures to analyze (for testing)")
    args = parser.parse_args()

    filter_figures = [f.strip() for f in args.figures.split(",")] if args.figures else None
    run_nemotron_analysis(args.api_key, filter_figures)
