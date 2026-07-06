# HistOracle — Final Launch Lineup (7 figures)

The launch lineup of HistOracle, ordered by predicted engagement
probability. All seven cleared three filters: sentiment (Gemini + DistilBERT),
qualitative review (Nemotron), and the engagement model (logistic regression
on 8,726 posts).

| Rank | Figure              | Engagement | Sentiment Pos% | Sentiment Neg% | Net  | Texts |
|------|--------------------|------------|---------------|---------------|------|-------|
| 1    | Marie Curie        | 0.539      | 37.6%         | 15.3%         | +22.3 | 489   |
| 2    | Albert Einstein    | 0.515      | 25.1%         | 16.9%         | +8.2  | 633   |
| 3    | Leonardo da Vinci  | 0.440      | 34.6%         | 13.4%         | +21.2 | 636   |
| 4    | William Shakespeare| 0.433      | 25.4%         | 17.0%         | +8.4  | 570   |
| 5    | Neil Armstrong     | 0.430      | 34.5%         | 14.1%         | +20.4 | 475   |
| 6    | Nikola Tesla       | 0.426      | 35.5%         | 17.1%         | +18.4 | 586   |
| 7    | Michelangelo       | 0.411      | 33.4%         | 14.0%         | +19.4 | 686   |

**Why this lineup holds up:** No figure falls below the dataset median on
engagement. All seven cleared the controversy filter. All seven have
distinctive sensory signatures that the product can lean into. The lineup
spans science (Curie, Einstein, Tesla), art (Da Vinci, Michelangelo), arts
and letters (Shakespeare), and exploration (Armstrong) — five distinct
interest niches in a seven-figure roster.

## Why the swap (Cleopatra & Sun Tzu → Marie Curie & Shakespeare)

- **Cleopatra → Marie Curie**: Cleopatra's predicted engagement (0.549) is
  marginally higher than Curie's (0.539). The 0.01-point difference is
  noise. What is not noise is that Cleopatra's Reddit conversation is
  dominated by the post-2023 Netflix racial-identity debate. Launching
  with a polarizing figure costs more in reputational risk than 0.01
  points of engagement is worth. Marie Curie has none of that baggage —
  her engagement is driven by genuine inspiration and curiosity about her
  scientific story.

- **Sun Tzu → Shakespeare**: Sun Tzu's 0.494 looks strong on paper, but
  Nemotron showed his Reddit engagement is driven by Art of War quotes
  and gaming references, not biographical conversation. He performs well
  on a metric, but he would underdeliver in actual chat use because there
  is no rich personal life to discuss. Shakespeare brings real
  biographical content (the authorship debate alone is endless), pop
  culture connection, and a Nemotron suitability score of 8/10.
