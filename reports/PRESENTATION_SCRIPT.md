# HistOracle — Presentation Script

**Total runtime:** ~10 minutes (range 9–11)
**Split:** ~5 minutes on the Dashboard, ~5 minutes on the seven character pages.
**Format:** Speaking notes. Stage directions in *italics*; spoken lines in quotes.
**Setup:**
1. Run `python3 run-this-to-open-dashboard.py`.
2. Open **8 tabs** in this order: Dashboard, then Einstein → Shakespeare → Da Vinci → Armstrong → Michelangelo → Curie → Tesla.
3. On the Dashboard tab, scroll to the top before you start.

---

## Opening *(0:00 – 0:20)*

*Dashboard tab. Top of page.*

> "I created a data-driven framework for picking which historical figures should launch as conversational AI products. The project runs every candidate through four research layers before making the lineup. I'll spend the first half of this on the dashboard and the methodology behind it, and the second half walking through each of the seven figures I ended up with and what role they play."

---

# PART 1 — DASHBOARD *(0:20 – 5:30)*

## 1a. Headline & the five top stats *(0:20 – 1:00)*

*Point at the headline and the row of five stat tiles.*

> "The header lays out the methodology in two sentences. Four research layers feed every selection decision: sentiment analysis on twenty-five thousand Reddit posts, a qualitative review using NVIDIA Nemotron, a predictive engagement model trained on eighty-seven hundred posts across fifty-three figures with eighty-seven percent accuracy, and a marketing-channel model. Every figure has to clear all four to make the lineup."
>
> "The five tiles up top show the size of the launch lineup, the model's accuracy, and three reference points pulled from the seven figures — strongest audience pull, most positive reception, and the friendliest balance of positive to negative posts. Those are reference points, not a ranking. Each figure in the lineup plays a distinct strategic role, and the rest of the dashboard explains why."

## 1b. The "how to read these numbers" disclaimer *(1:00 – 1:25)*

*Hover the gold-bordered note under the stats.*

> "Before any of the numbers, one caveat I want to put on the table early. Sentiment scores from large language models have a documented negative bias — every figure scores lower in absolute terms than the public actually feels. So the way to read this dashboard is figures relative to one another, not against an absolute scale. The rankings and the gaps between figures hold up; the raw percentages don't."

## 1c. The launch lineup grid *(1:25 – 2:25)*

*Scroll down. Hover each card briefly — keep it brisk.*

> "The lineup is presented as eight cards: seven selected figures and one future-expansion slot. Each card translates the underlying numbers into a plain-language summary of what role that figure plays."
>
> "Einstein anchors the lineup with the broadest cross-audience reach. Shakespeare carries the strongest qualitative-fit score and the most direct edtech case. Leonardo da Vinci produces the friendliest conversation in the dataset and serves four professional audiences in parallel. Neil Armstrong is the only living-memory figure in the lineup. Michelangelo has the largest analyzed sample, which makes him the highest-confidence selection. Marie Curie produces the highest predicted engagement and the most positive reception, with the highest comment rate in the dataset. Nikola Tesla generates the most passionate audience response of anyone in the lineup. The future-expansion slot — Marilyn Monroe and Stephen Hawking — passed the engagement filter and is awaiting the qualitative review."

## 1d. The "Read this first" context panel — limitations *(2:25 – 3:25)*

*Stop on the bordered context panel under the lineup. This is the most important moment in the dashboard portion. Slow down.*

> "I want to spend a minute on the limitations of the analysis here, because they affect how anyone should read the rest of the dashboard."
>
> "Marie Curie produces the highest engagement score in the model. She is also not the most universally famous figure on this page — Einstein, Hawking, and Monroe all enjoy broader name recognition globally. Three things are worth saying out loud about why her ranking lands where it does."
>
> "First, the engagement score is per post, and the training data is around twenty-five to thirty thousand Reddit posts. That's a meaningful sample, but it's a small fraction of all online discussion about historical figures. I didn't, and couldn't, scrape Reddit infinitely. So the score reflects how a typical post about her performs, not her overall cultural footprint."
>
> "Second, Reddit skews heavily toward science and STEM enthusiasts, and that's exactly Curie's natural audience. The same model trained on TikTok or LinkedIn data would probably produce a different ranking at the top. The platform I trained on is a structural input to the result I got."
>
> "Third, she isn't as universally famous as Einstein or Hawking, but that's not actually a weakness for this use case — she fits really well with where science education and women-in-STEM programming are growing right now. So the model score and the strategic value happen to line up here, but for related but distinct reasons."
>
> "These caveats apply to every figure in the lineup, not just Curie. Treat the rankings as directional, not absolute."

## 1e. Predicted audience pull — full ranking *(3:25 – 4:00)*

*Scroll to the audience-pull bar chart.*

> "The bar chart shows the predictive model's output for every figure I modeled. Gold is in the lineup, red is excluded, dim grey is pending review."
>
> "Three figures actually scored higher than anyone in the lineup, and I cut all three. Alexander the Great's discussion is dominated by military-conquest debates. George Washington carries political polarization risk in a 2026 launch climate. Cleopatra got caught in the post-2023 Netflix racial-identity discussion. Sun Tzu's engagement is mostly Art-of-War quotes and gaming references — a pattern that wouldn't sustain biographical conversation. Those exclusions are exactly why I run the qualitative-review filter alongside the engagement model."

## 1f. Public reception — sentiment charts *(4:00 – 4:35)*

*Scroll to the four sentiment charts.*

> "Public reception breaks into four charts. The first shows the share of posts classified positive, neutral, and negative — all seven figures lean net positive. The second shows net reception, which is positive minus negative. The third shows the positive-to-negative ratio with a reference line at break-even."
>
> "The fourth chart is the one I'd actually pay attention to. I ran every post through two sentiment models — a fast word-tone classifier and a slower context-aware classifier — and the gap between them tells us something the percentages alone don't. Armstrong has the largest gap in the dataset because moon-landing posts use heroic vocabulary to document events factually, not to express enthusiasm. The context-aware model picks that up; the word-tone model doesn't. That gap is informative on its own."

## 1g. Full audience-pull ranking table *(4:35 – 4:50)*

*Scroll to the table.*

> "The table consolidates the full ranking with a one-line rationale for every inclusion or exclusion."

## 1h. Marketing strategy — two averaged charts *(4:50 – 5:15)*

*Scroll to the two spend-curve charts.*

> "Marketing strategy is presented as two averaged charts. I computed per-figure curves for all seven figures, and the differences between figures turned out to be small enough that the lineup-average view is the cleaner presentation."
>
> "The top chart is awareness — relevant impressions per dollar of awareness spend. Pinterest delivers the highest reach per dollar across the lineup, and every channel saturates near twenty thousand a month, where extra spend just starts repeating audience. The bottom chart is acquisition — paying users per dollar. The healthy zone is below twenty dollars per acquired user, which is one-third of lifetime value. Google Search is the only channel that reliably clears that target across all seven figures, at around thirty-one dollars. YouTube creator sponsorships and podcast host-reads sit in the viable-but-tighter forty-to-sixty band."

## 1i. Methodology *(5:15 – 5:30)*

*Scroll to the three-column methodology block.*

> "The methodology block at the bottom summarizes how each set of numbers gets calculated — the predictive model, the marketing curves, and the consumer-subscription economics that produce the twenty-dollar acquisition target. The full formulas are loaded into the chat assistant's knowledge base, so anyone wanting the math can ask it directly."

---

# PART 2 — THE SEVEN FIGURES *(5:30 – 9:50)*

*Click into each character tab in nav order. One paragraph per figure, around thirty to thirty-five seconds. Each figure plays a distinct role in the lineup; I'm not ranking them against each other.*

## 2a. Albert Einstein *(5:30 – 6:05)*

*Click the Einstein tab.*

> "What I found with Einstein is that he plays the role of broad accessibility in the lineup. He has cross-audience reach, second-strongest predicted engagement, and a net-positive reception. The interesting part is that the cultural recognition everyone already has — the wild hair, the tongue-out photograph, the universal shorthand for genius — is what brings people in, but the substance is what keeps them. The data shows the depth lives in the details that aren't in the meme: he played violin daily, refused to wear socks his whole life, turned down the Israeli presidency in 1952. So his role here is the entry point — the figure most people already feel they know, who actually has more to offer once the conversation starts."

## 2b. William Shakespeare *(6:05 – 6:40)*

*Click Shakespeare.*

> "The analysis shows Shakespeare as a strong fit for educational purposes. He has the highest qualitative-fit score in the lineup at eight out of ten, and he carries the strongest classroom case of any figure I evaluated. What stood out in the data was that the authorship debate around him is actually productive for the product — it's a rare case where ongoing controversy works in my favor, because the chatbot can take a clear position and convert skeptics into engaged users. There's also a short-form content angle: a meaningful amount of his work contains double-meanings most people don't catch in standard education, and surfacing those appropriately gives both an entertainment and a learning hook."

## 2c. Leonardo da Vinci *(6:40 – 7:15)*

*Click Da Vinci.*

> "What I found with da Vinci is that he serves four professional audiences in parallel — art, engineering, science, and design — which no other figure in the lineup does. The data also shows him producing the friendliest conversation in the dataset, with two-point-six positive posts for every negative one, and the lowest negative share of any figure at thirteen percent. He also has the deepest source archive on file at around seven thousand two hundred surviving notebook pages, written in mirror script. He was a documented vegetarian, and he used to buy caged birds at market just to release them. So his role here is reach — a polymath whose interests cross whatever discipline a user happens to bring to the conversation."

## 2d. Neil Armstrong *(7:15 – 7:50)*

*Click Armstrong.*

> "Armstrong is the only living-memory figure in the lineup. He died in 2012, which means most users have a parent or grandparent who watched the moon landing live, and that generational closeness changes the conversation in a way the other figures can't replicate. The data surfaced one detail that really stood out — moon dust smelled like spent gunpowder, tracked into the lunar module on their boots. That single line was the strongest conversational entry point I found in the entire dataset. What I also found about him is that he refused to monetize his fame, went home to Ohio after NASA, and taught engineering for the rest of his career. The persona is quiet competence, and that lands differently in 2026 than it would have a decade ago."

## 2e. Michelangelo *(7:50 – 8:25)*

*Click Michelangelo.*

> "What Michelangelo gives me is the highest-confidence figure in the lineup. He has the largest analyzed sample at six hundred eighty-six posts, which means every conclusion I draw about him sits on more data than any other figure. The launch hook came out of the data itself: Michelangelo never tasted a tomato, because tomatoes weren't in Italy until after his death. That's a one-line conversational opening that pulls naturally into a longer discussion. What I also found is that the figure himself was complicated — he was confrontational, occasionally violent, in regular public conflict with Pope Julius II — which gives a more interesting persona to work with than the noble-artist version most people expect."

## 2f. Marie Curie *(8:25 – 9:00)*

*Click Curie.*

> "Curie's role in the lineup is to anchor the science and women-in-STEM programming direction. The model gives her the highest predicted audience pull and the most positive reception in the dataset, with thirty-two-point-six comments per post, which is the highest comment rate I recorded. As I mentioned in the limitations section earlier, that ranking reflects Reddit-trained data and a science-leaning audience composition, so it's directional more than absolute. What I found that matters strategically is that her placement opens the strongest institutional partnership pipeline of any figure in the lineup — Society of Women Engineers, Girls Who Code, university physics and chemistry departments. She replaced Cleopatra in the lineup at a 0.01-point cost in audience pull, which removed the largest controversy risk in the dataset."

## 2g. Nikola Tesla *(9:00 – 9:35)*

*Click Tesla.*

> "Tesla's role is depth of audience engagement. He produces the highest absolute share of positive posts in the lineup at thirty-six percent, and what I found is that his audience is unusually passionate compared to the others — closer to a cult following than a casual interest. The cultural narrative driving that is worth knowing: Tesla lost his cultural battle to Edison in his lifetime, and the internet has built a posthumous redemption arc around him. Specific details — Wardenclyffe Tower, the white pigeon he kept at the New Yorker hotel, the ozone in Colorado Springs — carry real emotional weight with his audience. So the chatbot's role here is to embody that redemption arc directly, in his own voice."

---

## Close *(9:35 – 9:55)*

*Return to the Dashboard tab.*

> "That's HistOracle. Four research layers, seven figures each playing a distinct role, a full marketing model on top, and a working chatbot for every figure. The dashboard is the research artifact; the chat assistant is the working proof of concept that integrates all of it. Happy to take questions."

---

## Pacing notes

- Don't read every number aloud. The dashboard already shows them — your job is to translate, contextualize, and synthesize.
- The limitations panel (1d) is the most important moment of the dashboard portion. It's where the analytical maturity shows. Slow down.
- Frame each figure as filling a distinct role, not as competing on the same axis. The lineup is a portfolio.
- Avoid superlatives like "the best of the seven." Every figure is essential to the lineup composition.
- Time check at 5:30: if you're behind, shorten Michelangelo and Tesla to ~25 seconds. Do not cut Curie or Armstrong.

## Five-minute version

If you only have five minutes total, keep Part 1 in full and present only Curie and Armstrong from Part 2 — Curie because she ties back to the limitations discussion, Armstrong because his sensory detail is the strongest single demonstration of why the dataset matters.
