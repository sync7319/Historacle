# HistOracle

HistOracle is a data-driven framework for picking which historical figures should launch as
conversational AI products. Every candidate figure runs through four research layers —
Reddit sentiment analysis, an LLM qualitative review, a predictive engagement model, and a
marketing channel model — before making the final lineup. The project combines that research
pipeline with an interactive site featuring AI-powered chatbots of the seven figures who made
the cut: Leonardo da Vinci, Einstein, Tesla, Marie Curie, Shakespeare, Michelangelo, and Neil
Armstrong.

## Quick start (one command)

```bash
python3 run-this-to-open-dashboard.py
```

That's it. The script creates a virtual environment, installs everything, starts the site, and
opens it in your browser at http://127.0.0.1:8000. The landing page is the hub — it links to all
character chatbots and the embedded marketing dashboard.

Requirements: Python 3.9+ (works on macOS, Linux, Windows).

> Chatbot replies need an NVIDIA API key. After the first run, edit `site/.env` and add
> `NVIDIA_API_KEY=nvapi-...` (free from https://build.nvidia.com). The rest of the site works
> without it.

---

## Folder layout

```
Historacle/
├── run-this-to-open-dashboard.py   # one-click launcher (start here)
├── reddit-scraper/                 # Reddit scraper, sentiment analysis, predictive model
├── dashboard/                      # Marketing analysis + interactive HTML dashboard
├── site/                           # Interactive website with character chatbots
└── reports/                        # Final written reports + presentation script
```

---

## 1. Reddit Scraper + Predictive Model (`reddit-scraper/`)

Scrapes Reddit for discussion of historical figures, runs sentiment analysis, ranks figures by
engagement, and trains a predictive model of launch-worthiness. Also includes the deeper
NVIDIA Nemotron audience analysis and the report generators used to produce the deliverables
in `reports/`.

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
- an NVIDIA API key (see `nemotron_analysis.py`) — from https://build.nvidia.com

### Run

```bash
python main.py          # full pipeline: scrape → sentiment → rankings
```

Or run stages individually:

```bash
python scraper.py             # scrape Reddit
python sentiment.py           # sentiment analysis
python rankings.py            # rank figures
python nemotron_analysis.py   # deep audience analysis (NVIDIA Nemotron Ultra 253B)
python generate_report.py     # build the predictive-model Word report
python report.py              # build the character marketing brief
```

### Predictive model

```bash
jupyter notebook predictive_model.ipynb
```

Pre-computed outputs are in `output/`: `raw_reddit_data.json`, `sentiment_results.json`,
`figure_rankings.json`, `historacle_report.csv`, `nemotron_analysis.json`,
`nemotron_summary_report.txt`.

---

## 2. Marketing Dashboard (`dashboard/`)

Interactive marketing analysis: channel CAC heatmap, per-character channel rankings, budget
allocations.

### View the pre-built dashboard

Open `dashboard/output/HistOracle_Marketing_Dashboard.html` in any browser. No setup needed.

### Re-run the analysis

```bash
cd dashboard
pip install pandas numpy matplotlib seaborn jupyter
jupyter notebook marketing_analysis.ipynb     # exploratory analysis
python build_dashboard.py                     # regenerate the HTML dashboard
```

Inputs: `channels.csv`, `characters.csv`
Outputs (in `output/`): `HistOracle_Marketing_Dashboard.html`, `cac_heatmap.png`,
`top_channels_per_character.png`, `users_by_tier.png`, `budget_allocations.csv`,
`top3_channels_per_character.csv`, `channel_cac_matrix.csv`, `per_character_recommendations.md`

---

## 3. Interactive Site (`site/`)

FastAPI site with a homepage and seven historical-figure chatbots (da Vinci, Einstein, Tesla,
Curie, Shakespeare, Michelangelo, Armstrong) powered by NVIDIA Nemotron.

### Setup + run

```bash
cd site
cp .env.example .env
# edit .env and add: NVIDIA_API_KEY=nvapi-...
./run.sh
```

The script creates a venv, installs dependencies, and starts the server at
http://127.0.0.1:8000.

Manual alternative:

```bash
cd site
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn server:app --reload --port 8000
```

### Structure

- `index.html` — landing page with embedded marketing dashboard
- `characters/*.html` — individual character pages
- `knowledge/*.md` — character knowledge bases (loaded into chatbot context)
- `static/` — CSS + chatbot JS
- `server.py` — FastAPI backend, streams chat responses from NVIDIA API

---

## 4. Reports (`reports/`)

Pre-built deliverables — no setup required, just open them.

- `HistOracle_Predictive_Model_Writeup.pdf` — main predictive model write-up
- `HistOracle_Predictive_Model_Report.docx` — predictive model report
- `HistOracle_Character_Marketing_Report.docx` — character marketing report
- `Operational_Improvements_Report.md` — operational improvements
- `PRESENTATION_SCRIPT.md` — speaking notes for a live walkthrough of the dashboard and site

---

## API Keys Summary

| Component      | Key needed          | Where to get it                                    |
|-----------------|----------------------|-----------------------------------------------------|
| reddit-scraper | Reddit API + Groq + NVIDIA | reddit.com/prefs/apps, console.groq.com, build.nvidia.com |
| site           | NVIDIA API           | build.nvidia.com                                   |
| dashboard      | none                 | —                                                   |
| reports        | none                 | —                                                   |

All `.env.example` files are included. Copy each to `.env` and fill in your keys before running.

## License

MIT — see [LICENSE](LICENSE).
