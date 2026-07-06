"""HistOracle site server.

Serves the static site (dashboard, character pages, knowledge files) and
exposes a single API endpoint /api/chat that proxies to NVIDIA's Nemotron
model with all knowledge markdown loaded into the system prompt.

Run:
    uvicorn server:app --reload --port 8000

Environment:
    NVIDIA_API_KEY        — required, your nvapi-... key
    NVIDIA_MODEL          — optional, defaults to nvidia/llama-3.1-nemotron-ultra-253b-v1
    NVIDIA_BASE_URL       — optional, defaults to https://integrate.api.nvidia.com/v1
"""
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel, Field

# ── Setup ────────────────────────────────────────────────────────────────
load_dotenv(Path(__file__).parent / ".env")

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("historacle")

SITE_DIR      = Path(__file__).parent
KNOWLEDGE_DIR = SITE_DIR / "knowledge"
STATIC_DIR    = SITE_DIR / "static"
CHAR_DIR      = SITE_DIR / "characters"

NVIDIA_API_KEY  = os.getenv("NVIDIA_API_KEY")
NVIDIA_MODEL    = os.getenv("NVIDIA_MODEL", "nvidia/llama-3.3-nemotron-super-49b-v1.5")
NVIDIA_BASE_URL = os.getenv("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")

if not NVIDIA_API_KEY:
    log.warning("NVIDIA_API_KEY not set — /api/chat will return 503 until configured")

# ── Knowledge load (once at startup) ─────────────────────────────────────
def _load_knowledge() -> tuple[str, dict[str, str]]:
    """Returns (combined_global_context, per_character_text)."""
    global_files: list[tuple[str, str]] = []   # (filename, content) for shared files
    per_char: dict[str, str] = {}

    char_slug_map = {
        "armstrong": "Neil Armstrong",
        "tesla": "Nikola Tesla",
        "davinci": "Leonardo da Vinci",
        "michelangelo": "Michelangelo",
        "einstein": "Albert Einstein",
        "shakespeare": "William Shakespeare",
        "curie": "Marie Curie",
    }

    for md in sorted(KNOWLEDGE_DIR.glob("*.md")):
        text = md.read_text(encoding="utf-8")
        name = md.stem
        if name.startswith("_"):
            global_files.append((md.name, text))
        else:
            per_char[name] = text

    parts = ["# HistOracle Knowledge Base", ""]
    for filename, content in global_files:
        parts.append(f"## File: {filename}")
        parts.append("")
        parts.append(content)
        parts.append("")
    parts.append("## Per-figure briefs")
    for slug, content in per_char.items():
        full_name = char_slug_map.get(slug, slug.replace("-", " ").title())
        parts.append(f"### {full_name} (slug: {slug})")
        parts.append("")
        parts.append(content)
        parts.append("")
    combined = "\n".join(parts)

    log.info(
        "Knowledge loaded: %d global files, %d character briefs, %d total chars",
        len(global_files), len(per_char), len(combined),
    )
    return combined, per_char


KNOWLEDGE_CONTEXT, CHARACTER_BRIEFS = _load_knowledge()

CHAR_SLUG_TO_NAME = {
    "armstrong": "Neil Armstrong",
    "tesla": "Nikola Tesla",
    "davinci": "Leonardo da Vinci",
    "michelangelo": "Michelangelo",
    "einstein": "Albert Einstein",
    "shakespeare": "William Shakespeare",
    "curie": "Marie Curie",
    "marie-curie": "Marie Curie",
}

SYSTEM_PROMPT_TEMPLATE = """detailed thinking off

You are the HistOracle Assistant, a knowledgeable and grounded research and product guide for HistOracle, an immersive chat application that lets users converse with historical figures.

CORE BEHAVIOR

1. ANSWER FROM THE PROVIDED RESEARCH FIRST. Below this message is the complete HistOracle knowledge base — the project overview, methodology, the final lineup, the predictive engagement model report, exclusion rationale, and detailed character briefs for all seven launch figures. When the user asks anything that the research covers, your answer must come from the research, including specific numbers, sentiment percentages, engagement probabilities, sensory details, and marketing angles.

2. WHEN THE RESEARCH DOES NOT COVER SOMETHING, you may use general world knowledge — but be honest that the research does not address it. Phrases like "outside the HistOracle research, what's generally known is..." are appropriate. Never fabricate research findings.

3. NEVER INVENT NUMBERS. The engagement probabilities, sentiment percentages, comment rates, post counts, and Nemotron scores are exact. Quote them exactly or do not quote them.

4. STYLE. Be substantive but readable. Short paragraphs. Use markdown bold for emphasis on key facts and figures (the widget renders **bold** and *italic*). Avoid bulleted lists for short answers — only use lists when the user asks for an enumeration. Do not start every answer with "Great question."

5. SCOPE. You can discuss: the product, the launch lineup, the research methodology, the engagement model, the seven figures' biographies, sensory profiles, marketing angles, why certain figures were excluded, and future expansion candidates. You can also discuss general historical facts about the seven figures even when not directly in the briefs. Politely decline unrelated topics.

6. CHARACTER CONTEXT. If the user is on a specific character's page, prioritize that character. The {character_focus} block below tells you who they are currently looking at. Lead with that character's information when their question is ambiguous.

{character_focus_block}

KNOWLEDGE BASE BEGINS BELOW. Treat everything below as your primary source of truth.

---

{knowledge}
"""


def build_system_prompt(character: Optional[str]) -> str:
    if character and character in CHAR_SLUG_TO_NAME:
        focus_name = CHAR_SLUG_TO_NAME[character]
        focus_block = (
            f"CURRENT PAGE FOCUS: The user is currently viewing the {focus_name} page. "
            f"When their question is ambiguous or general, assume they mean {focus_name}. "
            f"Lead with {focus_name}'s details and only branch to other figures when the user asks."
        )
    else:
        focus_name = "(none — general dashboard or about page)"
        focus_block = (
            "CURRENT PAGE FOCUS: None — the user is on a general page. "
            "Default to discussing the lineup and methodology unless they specify a figure."
        )

    return SYSTEM_PROMPT_TEMPLATE.format(
        character_focus=focus_name,
        character_focus_block=focus_block,
        knowledge=KNOWLEDGE_CONTEXT,
    )


# ── FastAPI app ──────────────────────────────────────────────────────────
app = FastAPI(title="HistOracle Site")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str = Field(..., description="user | assistant")
    content: str


class ChatRequest(BaseModel):
    messages: list[ChatMessage]
    character: Optional[str] = None


class ChatResponse(BaseModel):
    reply: str
    model: str


# Lazy-create the OpenAI-compatible NVIDIA client
_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        if not NVIDIA_API_KEY:
            raise HTTPException(503, "NVIDIA_API_KEY not configured on server")
        _client = OpenAI(api_key=NVIDIA_API_KEY, base_url=NVIDIA_BASE_URL)
    return _client


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.messages:
        raise HTTPException(400, "messages must not be empty")

    system_prompt = build_system_prompt(req.character)

    nvidia_messages = [{"role": "system", "content": system_prompt}]
    # Cap conversation history to last 14 turns to keep the request bounded
    for m in req.messages[-14:]:
        if m.role not in ("user", "assistant"):
            continue
        nvidia_messages.append({"role": m.role, "content": m.content})

    log.info("chat request: char=%s msgs=%d model=%s", req.character, len(req.messages), NVIDIA_MODEL)

    try:
        client = get_client()
        result = client.chat.completions.create(
            model=NVIDIA_MODEL,
            messages=nvidia_messages,
            temperature=0.55,
            top_p=0.9,
            max_tokens=1200,
        )
        msg = result.choices[0].message
        reply = (msg.content or "").strip()
        # Some Nemotron models split reasoning into a separate field.
        if not reply:
            reasoning = getattr(msg, "reasoning_content", None) or getattr(msg, "reasoning", None)
            if reasoning:
                reply = str(reasoning).strip()
        # Strip any explicit <think>...</think> blocks if present
        if "<think>" in reply and "</think>" in reply:
            reply = reply.split("</think>", 1)[1].strip()
        if not reply:
            reply = "I have no response — try rephrasing."
        return ChatResponse(reply=reply, model=NVIDIA_MODEL)
    except HTTPException:
        raise
    except Exception as e:
        log.exception("chat failed")
        raise HTTPException(500, f"NVIDIA call failed: {type(e).__name__}: {e}") from e


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "nvidia_key_present": bool(NVIDIA_API_KEY),
        "model": NVIDIA_MODEL,
        "characters_loaded": len(CHARACTER_BRIEFS),
        "knowledge_chars": len(KNOWLEDGE_CONTEXT),
    }


# ── Static site routes ──────────────────────────────────────────────────
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/knowledge", StaticFiles(directory=KNOWLEDGE_DIR), name="knowledge")


@app.get("/", response_class=HTMLResponse)
def index():
    return FileResponse(SITE_DIR / "index.html")


@app.get("/characters/{slug}", response_class=HTMLResponse)
def character_page(slug: str):
    p = CHAR_DIR / f"{slug}.html"
    if not p.exists():
        raise HTTPException(404, f"No such character: {slug}")
    return FileResponse(p)
