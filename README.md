# HistOracle — Character Selection Research

A direct engagement with **HistOracle**, a startup building an immersive chat app where users
hold one-on-one conversations with historical figures. HistOracle's defining bet is sensory:
it's not another text-only "talk to a famous person" novelty — every conversation is grounded in
the **taste, touch, smell, sound, and sight** of a figure's life and era. Ask Michelangelo about
the Sistine Chapel and you get marble dust, lamp oil, and four years of looking up; ask Marie
Curie about radium and you get the faint blue glow, cold Paris winters, and the smell of
pitchblende boiling.

I spoke with the HistOracle team and dug into the pain points from their initial release. The
one that mattered most: **character selection was being made on intuition**, and a chat app lives
or dies on its opening lineup — if the first characters are boring, divisive, or a poor fit for
casual use, the product fails before it gets a fair test. This project was built to fix that,
replacing gut calls with grounded evidence for **which figures to launch, which to hold back, and
what to focus on for each**. Every candidate is run through a three-layer pipeline built on
**Reddit data** — sentiment, qualitative LLM review, and a predictive engagement model — before
earning a place on the launch list.

> **Scope note:** This analysis is built entirely on public Reddit discussion (~25,000 posts and
> comments across 53 figures). It does not include competitor-app data.

---

## What the research found

**The launch lineup — 7 figures** that cleared all three filters, ordered by predicted
engagement:

| Rank | Figure              | Predicted Engagement | Net Sentiment | Why it holds up |
|------|---------------------|:--------------------:|:-------------:|-----------------|
| 1    | Marie Curie         | 0.539 | +22.3 | Highest engagement; STEM role-model angle; 32.6 comments/post (top in lineup) |
| 2    | Albert Einstein     | 0.515 | +8.2  | Broadest appeal, consistent across communities |
| 3    | Leonardo da Vinci   | 0.440 | +21.2 | Strong sensory signature (workshops, pigments, invention) |
| 4    | William Shakespeare | 0.433 | +8.4  | Endless biographical depth (authorship debate), Nemotron suitability 8/10 |
| 5    | Neil Armstrong      | 0.430 | +20.4 | Exploration niche; lunar-module soundscape |
| 6    | Nikola Tesla        | 0.426 | +18.4 | Cult following, distinctive lab/electricity texture |
| 7    | Michelangelo        | 0.411 | +19.4 | Art niche; visceral physical-craft story |

The seven span five distinct interest niches — science (Curie, Einstein, Tesla), art (Da Vinci,
Michelangelo), arts & letters (Shakespeare), and exploration (Armstrong).

**Notable exclusions** — figures the engagement model rated highly but that failed a filter the
model alone can't see:

- **Alexander the Great** (0.705, highest predicted engagement) — discourse dominated by
  military-conquest debate; draws arguers, not casual learners.
- **George Washington** (0.697) — high engagement, but driven by partisan reaction.
- **Cleopatra** (0.549) — swapped for Marie Curie. Her Reddit conversation is dominated by the
  post-2023 Netflix racial-identity debate; the swap costs ~0.01 points of engagement and
  removes the single biggest controversy risk in the dataset.
- **Sun Tzu** (0.494) — swapped for Shakespeare. Engagement is driven by *Art of War* quotes and
  gaming references, not biographical conversation — little personal life to sustain a chat.

**Post-launch expansion candidates:** Marilyn Monroe (0.662 — unlocks an entertainment/pop-culture
audience the launch seven don't serve) and Stephen Hawking (0.635 — strengthens the science niche
with a contemporary anchor). Both still need to clear sentiment and Nemotron review before being
added.

The full write-up, per-figure sensory briefs, and methodology live in `reports/` and
`site/knowledge/`.

---

## The three-layer methodology

Each layer answers a different question; a figure must pass all three.

1. **Sentiment analysis** — DistilBERT (fast surface model) + Gemini (deep contextual model) over
   Reddit posts and comments per figure. Tells you *how* people feel. Rankings and ratios matter,
   not absolute scores (LLM sentiment carries a known negative bias).
2. **Qualitative review (NVIDIA Nemotron-253B)** — reviews the actual conversation content: top
   themes, sentiment/engagement drivers, controversy flags, audience segments, and a 1–10
   chat-app suitability score. Tells you *what* people are talking about. This is the layer that
   cut Cleopatra.
3. **Predictive engagement model** — logistic regression on **8,726 Reddit posts across 53
   figures**, 225 features (18 structured + 200 TF-IDF text). **85.8% accuracy, 87.4% ROC AUC.**
   Logistic regression was chosen over slightly-more-accurate tree models for interpretability —
   the coefficients show *why* a post is predicted to perform. Tells you *how much* attention a
   figure draws.

**Why three and not one:** sentiment alone misses controversy; engagement alone misses
appropriateness and biographical depth; qualitative review alone misses volume.

---

## Repository layout

```
Historacle/
├── run-this-to-open-dashboard.py   # one-click launcher (start here)
├── reddit-scraper/                 # data pipeline: scrape → sentiment → rank → predictive model
├── dashboard/                      # marketing/channel analysis + interactive HTML dashboard
├── site/                           # demo site with the 7 launch chatbots + knowledge bases
└── reports/                        # written deliverables + presentation script
```

---

## Quick start (one command)

```bash
python3 run-this-to-open-dashboard.py
```

Creates a virtual environment, installs everything, starts the demo site, and opens
http://127.0.0.1:8000. The landing page links to all seven character chatbots and the embedded
marketing dashboard. Requirements: Python 3.9+ (macOS, Linux, Windows).

> Chatbot replies need an NVIDIA API key. After the first run, edit `site/.env` and add
> `NVIDIA_API_KEY=nvapi-...` (free from https://build.nvidia.com). The rest of the site works
> without it.

---

## 1. Reddit pipeline + predictive model (`reddit-scraper/`)

Scrapes Reddit for discussion of each candidate figure, runs sentiment analysis, ranks figures by
engagement, and trains the predictive model. Also includes the deeper NVIDIA Nemotron audience
analysis and the generators that produce the deliverables in `reports/`.

### Setup

```bash
cd reddit-scraper
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then edit `.env` and add:
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`, `REDDIT_USER_AGENT` — from https://www.reddit.com/prefs/apps
- `GROQ_API_KEY` — from https://console.groq.com
- `NVIDIA_API_KEY` — from https://build.nvidia.com

### Run

```bash
python main.py                # full pipeline: scrape → sentiment → rankings
```

Or run stages individually:

```bash
python scraper.py             # scrape Reddit
python sentiment.py           # sentiment analysis
python rankings.py            # rank figures by engagement
python nemotron_analysis.py   # deep qualitative audience analysis (Nemotron-253B)
python generate_report.py     # build the predictive-model Word report
python report.py              # build the character marketing brief
```

The predictive model itself is in `predictive_model.ipynb`:

```bash
jupyter notebook predictive_model.ipynb
```

Pre-computed outputs are in `output/`: `raw_reddit_data.json`, `sentiment_results.json`,
`figure_rankings.json`, `historacle_report.csv`, `nemotron_analysis.json`,
`nemotron_summary_report.txt`. (The resumable scrape cache and checkpoint files are gitignored —
re-running the scraper regenerates them.)

---

## 2. Marketing dashboard (`dashboard/`)

Turns the research into a go-to-market view: a two-funnel B2C acquisition model with per-character
channel strategy (awareness × acquisition split), a CAC heatmap, and budget allocations for
reaching each figure's audience.

![HistOracle Marketing Dashboard](dashboard/dashboard_view.png)

> Static preview of `dashboard/output/HistOracle_Marketing_Dashboard.html` (GitHub renders HTML as
> raw source, so this PNG stands in for it). Open the HTML locally for the interactive version —
> click any character to see their top channels by funnel role.

**View the pre-built dashboard:** open `dashboard/output/HistOracle_Marketing_Dashboard.html` in
any browser. No setup needed.

**Re-run the analysis:**

```bash
cd dashboard
pip install pandas numpy matplotlib seaborn jupyter
jupyter notebook marketing_analysis.ipynb     # exploratory analysis
python build_dashboard.py                     # regenerate the HTML dashboard
```

Inputs: `channels.csv`, `characters.csv`. Outputs (in `output/`): the HTML dashboard, CAC heatmap,
per-character channel charts, `users_by_tier.png`, and the supporting CSVs / recommendations.

---

## 3. Demo site (`site/`)

A working demo of the product concept: a FastAPI homepage and seven historical-figure chatbots
(da Vinci, Einstein, Tesla, Curie, Shakespeare, Michelangelo, Armstrong) powered by NVIDIA
Nemotron, each grounded in a sensory knowledge base.

### Setup + run

```bash
cd site
cp .env.example .env          # then add: NVIDIA_API_KEY=nvapi-...
./run.sh
```

Manual alternative:

```bash
cd site
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

**Structure:** `index.html` (landing page + embedded dashboard), `characters/*.html` (per-figure
pages), `knowledge/*.md` (sensory knowledge bases loaded into chatbot context — includes the
methodology, final lineup, exclusion reasoning, and expansion notes), `static/` (CSS + chatbot
JS), `server.py` (FastAPI backend streaming from the NVIDIA API).

---

## 4. Reports (`reports/`)

Pre-built deliverables — just open them.

- `HistOracle_Predictive_Model_Writeup.pdf` — main predictive-model write-up
- `HistOracle_Predictive_Model_Report.docx` — predictive-model report
- `HistOracle_Character_Marketing_Report.docx` — character marketing report
- `Operational_Improvements_Report.md` — operational improvements
- `PRESENTATION_SCRIPT.md` — speaking notes for a live walkthrough of the dashboard and site

---

## API keys summary

| Component      | Key needed                 | Where to get it |
|----------------|----------------------------|-----------------|
| reddit-scraper | Reddit API + Groq + NVIDIA | reddit.com/prefs/apps, console.groq.com, build.nvidia.com |
| site           | NVIDIA API                 | build.nvidia.com |
| dashboard      | none                       | — |
| reports        | none                       | — |

All `.env.example` files are included — copy each to `.env` and fill in your keys before running.
Keys are read from the environment only; none are committed.

## License

MIT — see [LICENSE](LICENSE).
