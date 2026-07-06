# HistOracle — Character Selection Methodology

Three layers of research. Each layer answers a different question. A figure
must pass all three to make the launch lineup.

## Layer 1 — Sentiment Analysis

**Tools:** DistilBERT (fast surface-level model) + Gemini LLM (deep contextual
model) run over Reddit posts and comments scraped for each figure.

**Output per figure:**
- `avg_llm_score` — average sentiment, range roughly -1 to +1
- `positive_pct` / `negative_pct` / `neutral_pct`
- `total_texts` — number of posts and comments analyzed
- DistilBERT positive % for comparison

**Bias note:** LLM sentiment models carry an inherent negative bias. All
figures score lower in absolute terms than the public actually feels. The
ranking and ratios matter, not the raw scores. We compare figures against
each other, not against an absolute scale.

**Total dataset:** 38 figures scraped, ~25,000 posts and comments analyzed.

## Layer 2 — Qualitative Review (NVIDIA Nemotron)

After sentiment narrowed the list, NVIDIA Nemotron-253B reviewed the actual
conversation content for each surviving figure. Sentiment tells you *how*
people feel; Nemotron tells you *what they are talking about*.

**Output per figure:**
- Top discussion themes and frequencies
- Sentiment drivers (what makes people positive vs negative)
- Engagement drivers (what sparks discussion)
- Controversy flags (recurring debates, sensitivity areas, risk level)
- Audience segments
- Chat-app suitability score (1–10) with strengths, weaknesses, and
  recommended persona traits

This layer is what cut Cleopatra. Her sentiment scores were fine. Her
*conversations* were dominated by the post-2023 Netflix racial-identity
debate — appropriate for academic discussion, wrong for a chat app's
opening week.

## Layer 3 — Predictive Engagement Model

A logistic regression model trained on **8,726 Reddit posts across 53
historical figures** predicts whether a post will perform above average in
upvotes. This is the third and final filter.

**Model details:**
- 225 features: 18 structured (post length, community size, figure-level
  data) + 200 text-based (TF-IDF on titles and body text)
- 85.8% accuracy at identifying high-engagement posts
- 87.4% ROC AUC
- Logistic regression chosen over Random Forest and Gradient Boosting (which
  were slightly more accurate) because of interpretability — coefficients
  let us see *why* a post is predicted to perform

**What drives engagement (top features):**
1. Comment activity — posts that already attract comments predict more
2. Figure-level historical engagement on Reddit
3. Subreddit (r/AskHistorians vs r/todayilearned matter)
4. Question-style titles outperform declarative
5. Longer body text outperforms short

**Key finding:** the figures who generate the most engagement are not the
most globally famous. They are the ones who make people *curious enough to
talk*. Recognition without unresolved questions produces dull content.

**Per-figure engagement probabilities** (from this model, on the launch
lineup and excluded figures):

| Figure              | Predicted Engagement | Median Score | Notes |
|---------------------|---------------------|--------------|-------|
| Alexander the Great | 0.705               | high         | Excluded — military debate |
| George Washington   | 0.697               | high         | Excluded — political polarization |
| Marilyn Monroe      | 0.662               | high         | Future expansion |
| Stephen Hawking     | 0.635               | high         | Future expansion |
| Cleopatra           | 0.549               | 39           | Excluded — Netflix controversy |
| **Marie Curie**     | **0.539**           | **31**       | **In lineup** |
| **Einstein**        | **0.515**           | **34**       | **In lineup** |
| Sun Tzu             | 0.494               | —            | Excluded — Art of War quotes, not biographical |
| **Da Vinci**        | **0.440**           | —            | **In lineup** |
| **Shakespeare**     | **0.433**           | —            | **In lineup** |
| **Armstrong**       | **0.430**           | —            | **In lineup** |
| **Tesla**           | **0.426**           | —            | **In lineup** |
| **Michelangelo**    | **0.411**           | —            | **In lineup** |

Marie Curie averages 32.6 comments per post — the highest comment rate in
the entire lineup.

## Why three layers and not one

No single metric tells the whole story. Sentiment alone misses controversy.
Engagement alone misses appropriateness. Qualitative review alone misses
volume. Using three models that each ask a different question produces
better decisions than any single model could.
