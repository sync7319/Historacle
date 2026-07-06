# How every chart on the HistOracle dashboard is calculated

This file documents the exact math, inputs, and data sources behind each
chart and every number on the dashboard. Use this to answer technical
"how was X computed?" questions.

---

## 1. Audience-pull bar chart (homepage, "Predicted audience pull")

**What it shows:** for each of 13 historical figures, a probability between
0 and 1 that a Reddit post about that figure will perform better than the
median post in our 8,726-post training set.

**Model:** logistic regression. We chose it over Random Forest and Gradient
Boosting (which were ~1% more accurate) because logistic regression is
**interpretable** — every prediction can be traced to which features pushed
it up or down. That mattered because the output drives a launch decision.

**Training set:** 8,726 Reddit posts spanning 53 historical figures.

**Performance:**
- 87.4% ROC AUC
- 85.8% classification accuracy at the 0.5 threshold
- Cross-validated 5-fold

**Features (225 total):**
- 18 structured numeric/categorical features:
  - Post length (title + body, word count)
  - Subreddit (one-hot encoded — r/AskHistorians, r/todayilearned, r/history, etc.)
  - Title-is-question (boolean)
  - Comment activity in the post's first hour
  - Figure-level historical engagement on Reddit (a per-figure prior)
  - Post age, day-of-week, hour-of-day
- 200 text features: TF-IDF on title + body text (top 200 unigrams + bigrams
  by document frequency, filtered to stopword-stripped tokens)

**Top features by absolute coefficient (what drives engagement):**
1. Comment activity in the first hour (positive — momentum begets momentum)
2. Figure-level historical mean engagement (positive — track record matters)
3. Subreddit (r/AskHistorians and r/todayilearned skew positive)
4. Title-is-question (positive — questions outperform declaratives)
5. Body length (mildly positive — longer posts outperform short)

**Per-figure score = the model's predicted probability** that a *typical*
post about that figure (mean values for post-length, subreddit mix, etc.)
performs above the dataset median. This is why the score can vary even
though the post features are held constant: the figure-level prior + the
text features about each figure differ.

---

## 2. Public-reception charts (sentiment)

Four charts on the homepage all derive from the same underlying sentiment
classification.

### Pipeline

1. Reddit posts and comments scraped per figure (PRAW, 2024 archive).
2. Each text classified twice:
   - **DistilBERT** (`distilbert-base-uncased-finetuned-sst-2-english`) —
     fast surface model, returns positive/negative.
   - **Gemini 2.0 Flash LLM** — slow context-aware model, returns
     positive / neutral / negative + an avg_llm_score in [-1, +1].
3. Per-figure aggregates computed: `positive_pct`, `negative_pct`,
   `neutral_pct`, `avg_llm_score`, `total_texts`.

### Chart 2a — Sentiment breakdown (stacked bar)

Direct percentages of `positive_pct` / `neutral_pct` / `negative_pct` from
the LLM classification, sorted by positive share descending.

### Chart 2b — Net public reception

`net_pp = positive_pct − negative_pct`

Reported in "points" (percentage-point delta). Curie leads at +22 points
(37.6 pos − 15.3 neg).

### Chart 2c — Positive-to-negative balance

`ratio = positive_pct / negative_pct`

Da Vinci tops the lineup at 2.6× (34.6 / 13.4). The dashed reference line
at 1.0× marks break-even.

### Chart 2d — Word-tone vs context-aware (DistilBERT vs LLM)

Side-by-side bars of `distilbert_positive_pct` and `llm_positive_pct`.
Documents the measurement gap between the two models.

Armstrong has the largest gap (~16 points) because moon-landing posts use
heroic vocabulary ("historic", "legendary", "incredible") that DistilBERT
reads as enthusiasm but Gemini reads in context as factual documentation.

### Important bias note

LLM sentiment classifiers carry a known **negative bias** — they over-flag
factual descriptions as negative. Every figure's absolute positive % is
suppressed relative to the public's actual feeling. Compare figures
**relative to each other**, not against an absolute scale. Net deltas and
ratios are robust; raw percentages are not.

---

## 3. Marketing — Awareness spend curve (homepage, blue card)

**What it shows:** for each awareness channel, the lineup-average
*relevant impressions per month* you can buy at each spend level from
$0 to $25,000/month.

### Step 1 — fit score per (figure, channel)

For each of the 7 figures × 6 awareness channels = 42 pairs, compute:

```
fit = 0.5·tag_overlap + 0.3·age_overlap + 0.2·tone_match
```

Where:
- **tag_overlap** = Jaccard similarity between the figure's interest-tag
  set (from the character brief — e.g. Curie has `[science, education,
  women_in_stem, history]`) and the channel's typical-audience-interest
  set (from the channel benchmark — e.g. TikTok 2025: `[entertainment,
  trends, education, music]`).
- **age_overlap** = overlap fraction between the figure's target age
  range and the channel's median audience age range.
- **tone_match** = 1.0 if the figure's tone tag (reverent / playful /
  edgy / neutral) matches the channel's content tone, else 0.5.

Fit lands between roughly 0.4 and 1.5 in practice. Fit > 1.0 means the
channel's audience over-indexes on this figure's natural fan base.

### Step 2 — fit-weighted impressions per dollar

```
imp_per_dollar = (1000 / CPM) · fit
```

Where **CPM** is the channel's industry-median 2025 cost-per-thousand
impressions. Sources:
- TikTok $7.50, Instagram Reels $9.00, Pinterest $5.00, Twitter/X $6.50,
  Meta feed $9.00 — Hootsuite Social Benchmarks 2025
- YouTube pre-roll $15.00 — eMarketer 2025

### Step 3 — diminishing-returns saturation

```
output(spend) = K · (1 − exp(−spend / half))
```

Where:
- **half** = $8,000 (paid channels) — the spend at which the channel
  delivers half its asymptotic reach. This is the saturation point. Past
  this, the curve flattens because the channel starts repeating audience.
- **K** = (1000 / CPM) · fit · half / 1000 — the asymptotic ceiling
  in thousands of relevant impressions.

This is the standard form for ad-channel saturation curves. The shape is a
bounded exponential approaching K.

### Step 4 — average across all 7 figures

For each channel and each spend point, average the curve values across
all 7 figures' fit-weighted curves. The dashboard's blue chart shows
these lineup averages.

The user-visible value at any point on a curve is "expected relevant
impressions per month, in thousands."

---

## 4. Marketing — Acquisition spend curve (homepage, green card)

**What it shows:** for each acquisition channel, the lineup-average
*paying users per month* you can buy at each spend level from $0 to
$25,000/month.

### Step 1 — same fit score as awareness

Same formula, same inputs.

### Step 2 — CAC (customer acquisition cost) per (figure, channel)

```
CAC = (CPM / 1000) / (fit · CTR · CVR · trial_to_paid)
```

Where:
- **CPM** — same as awareness step 2
- **CTR** — click-through rate (industry median per channel)
- **CVR** — landing-page conversion rate (industry median per channel)
- **trial_to_paid** — fraction of trial users who become paying subscribers.
  HistOracle uses **0.30** (typical for B2C subscription products).

Channel-level CTR / CVR sources:
- Google Search: CTR 3.2%, CVR 6.0% — WordStream Google Ads Industry
  Benchmarks 2025
- YouTube creator sponsorships: trust-amplified CTR; CPM $25 — eMarketer 2025
- Podcast host-reads: CPM $25 — AdvertiseCast / Midroll rate cards
- SEO content / education trade press — EdSurge / EdWeek media kits

### Step 3 — same diminishing-returns saturation

```
output(spend) = K · (1 − exp(−spend / half))
```

Where K = half / CAC. Higher fit → lower CAC → larger K → steeper curve.

### Step 4 — average across all 7 figures

Same averaging step as awareness. The dashboard's green chart shows
lineup-average paying users per month.

### The economic targets on the chart

- **LTV (lifetime value) = $61.15** = $11.99/month × 6 months × 0.85
  gross margin. Uses an industry-typical 6-month average retention for
  consumer subscriptions.
- **Target CAC ≤ $20.38** = LTV / 3. Standard rule of thumb for healthy
  consumer-subscription unit economics.
- **Break-even CAC = $61.15** — the channel is unprofitable for direct
  acquisition above this number; it should be repurposed to awareness.

**Result:** Google Search is the only channel that reliably clears the $20
target across all 7 figures, at ~$31 CAC. YouTube creator sponsorships
($43–$64) and podcast host-reads ($49–$81) sit in the viable-but-tight
$40–$60 band. Everything above $61 is awareness-only economics.

---

## 5. Why we average the marketing curves across figures

The original analysis produced 7 separate curves per channel — one per
figure. After running them, the per-figure differences turned out to be
**small** for most channels: the same channel saturation curve shape,
shifted by the fit score. Pinterest was always the top awareness channel.
Google Search was always the top acquisition channel. Per-figure variation
comes from fit-score differences (Curie's TikTok fit is ~1.21 vs Tesla's
~0.99), but the *shape* of the curve is identical.

So we average across the lineup and surface one chart per funnel role
instead of 7. Per-figure detail is still available in the `marketing` and
character-brief knowledge files for any specific question.

---

## 6. Source data files (for verification)

- Sentiment results: `reddit-scraper/output/sentiment_results.json`
- Engagement model output: `reddit-scraper/output/figure_rankings.json`
- Marketing curve raw data: `dashboard/output/budget_allocations.csv`,
  `dashboard/output/channel_cac_matrix.csv`, `dashboard/output/top3_channels_per_character.csv`
- Per-character recommendations: `dashboard/output/per_character_recommendations.md`
