# HistOracle: Build a Predictive Model
*Om Arvadia*

In earlier stages of the HistOracle project, sentiment analysis and NVIDIA
Nemotron qualitative review narrowed the launch lineup down to Armstrong,
Tesla, da Vinci, Michelangelo, Einstein, Shakespeare, and Marie Curie.
Those passes established that people feel positively about these figures
and that conversations around them are appropriate for a chat app, but
neither answered whether their content actually captures attention.
Sentiment tells tone; engagement tells traction.

This report introduces a machine learning model built on the same Reddit
dataset to predict post engagement. Using logistic regression trained on
8,726 posts across 53 historical figures, the model predicts whether a
post will perform above average in upvotes. It does this using 225
features: 18 structured features covering things like post length,
community size, and figure-level data, plus 200 text-based features pulled
from post titles and body text. The model correctly identifies high-
engagement posts 85.8% of the time and achieves an 87.4% ROC AUC score,
meaning it is reliably good at distinguishing high-engagement content from
low-engagement content.

I also tested Random Forest and Gradient Boosting models to make sure
logistic regression was the right choice. While those models were slightly
more accurate, logistic regression was competitive across all performance
metrics and has one major advantage: interpretability. With logistic
regression, I can look directly at the model's coefficients and see
exactly which features are driving a prediction. For a decision like
character selection, where I need to explain my reasoning to stakeholders,
that transparency matters more than a small accuracy gain.

The features that mattered most were comment activity, a figure's
historical engagement on Reddit, the subreddit a post appeared in, and
whether the post title was phrased as a question. Posts with question-
style titles and longer body text consistently outperformed short,
declarative posts. For HistOracle, this finding is important: the figures
that generate the most engagement are the ones that make people curious
and want to talk, not just the ones people recognize. A figure can be
globally famous and still produce dull, low-engagement content if there is
nothing left to debate or discuss about them.

The model produces a predicted engagement probability between 0 and 1 for
each figure, based on how their posts perform across all features. Looking
at the revised lineup through this lens reveals a clear pattern: the
selected figures are not the absolute highest-engagement figures in the
dataset, but they occupy a solid middle range that balances engagement
with the safety and sentiment filters applied in earlier rounds.

Marie Curie leads the revised lineup with a predicted engagement
probability of 0.539 and a median post score of 31. This confirms that
swapping her in for Cleopatra was not just about avoiding risk, she is
genuinely a strong performer. Her posts average 32.6 comments each, the
highest comment rate in the entire lineup, and the discussion tends to
focus on her personal story and scientific contributions. Einstein
follows at 0.515 with a median score of 34. His engagement is consistent
rather than dramatic, and his posts perform well across many different
subreddits, suggesting his appeal is broad and not dependent on any one
community. Da Vinci (0.440), Shakespeare (0.433), Armstrong (0.430),
Tesla (0.426), and Michelangelo (0.411) are all clustered closely
together in the 0.41–0.44 range.

The figures that scored highest on engagement overall, Alexander the
Great at 0.705 and George Washington at 0.697, were excluded for reasons
the engagement model cannot detect on its own. Alexander's Reddit
discourse is dominated by debates about military conquest that could push
users away, and Washington's reputation varies widely depending on
someone's political views. The model confirms they get a lot of
attention; the earlier qualitative work established that not all
attention is the right kind for a chat app.

Cleopatra is the clearest example of why engagement scores alone cannot
drive character selection. She has the highest predicted engagement of
any figure at 0.549, with 297 posts and a median score of 39. On paper,
cutting her looks like a bad call. But the model measures how much
attention a figure gets, not whether that attention is positive or
healthy for a product. The Nemotron analysis showed that a large portion
of her Reddit engagement is tied to debates about her racial and ethnic
identity, a conversation that intensified after the 2023 Netflix
controversy. An app that launches with a polarizing figure risks starting
on the wrong foot. Marie Curie scores nearly as high (0.539) with none of
that baggage, the swap costs 0.01 points of predicted engagement and
removes the biggest controversy risk in the dataset. Sun Tzu tells a
similar story. His predicted engagement of 0.494 looks solid, but it is
driven by Art of War quotes and gaming references, not the kind of
personal, biographical conversation that makes a one-on-one chat
experience interesting. He performs well on a metric but would
underdeliver in actual use.

The model also points to strong candidates for future expansion. Marilyn
Monroe has a predicted engagement of 0.662 and a 74.1% actual high-
engagement rate, which is exceptional, and she could attract an
entertainment-focused audience that the current lineup does not serve
well. Stephen Hawking (0.635) combines high engagement with a story
about science and accessibility that fits naturally with HistOracle's
educational focus. Both would need to go through the same sentiment and
qualitative review as the current lineup before being added.

The engagement model adds a third layer to a character selection process
that started with sentiment analysis and was sharpened through
qualitative review. Each layer answers a different question: sentiment
measures how people feel, Nemotron identifies what they are actually
talking about and whether it is appropriate, and the engagement model
measures whether a figure draws enough attention to support a product.
The final lineup of Armstrong, Tesla, da Vinci, Michelangelo, Einstein,
Shakespeare, and Marie Curie holds up across all three. No figure falls
below the dataset median on engagement, and the two figures that were
cut Sun Tzu and Cleopatra turn out to be the right calls even though
both score well on raw engagement numbers. The broader lesson is that no
single metric tells the whole story. Using multiple models that each ask
a different question leads to better decisions than any one model could
produce alone.
