# HistOracle: Marketing Channel Strategy
*Om Arvadia*

The character selection work answered who HistOracle should launch with.
It did not answer how to bring those characters to people. This report
adds a fourth layer to the project's research stack: sentiment,
qualitative review, and engagement modeling told us which figures belong
in the lineup; this report tells us which channels each figure should be
marketed through, and what each channel's job is.

The model treats marketing as a two-funnel problem. Every channel earns
its budget in one of two ways. **Awareness channels** sit at the top of
the funnel and are scored by reach per dollar weighted by audience fit —
how many of the right eyeballs a channel puts in front of a character per
dollar spent. **Acquisition channels** sit at the bottom of the funnel
and are scored by LTV ÷ CAC — how efficiently a channel converts
attention into a paying subscriber. The same channel can play different
roles for different characters. Reddit drives strong awareness for
Tesla because his audience already lives there, while it doesn't carry
the conversion rate to be the primary acquisition mechanic for anyone.
Pinterest is a strong awareness surface for Michelangelo and da Vinci
because its visual format suits art, while Search is the universal
acquisition workhorse because it captures intent regardless of figure.
Treating channels as binary "use" or "don't use" misses how a portfolio
actually works.

Twelve channels were profiled with public 2025 benchmarks for CPM, CTR,
trial conversion, and trial-to-paid: TikTok, Instagram Reels, YouTube
pre-roll, YouTube creator sponsorships, Reddit promoted, Pinterest,
Twitter/X, Meta feed, podcast host-reads, Google Search, SEO content,
and the education trade press. Each channel carries a minimum budget,
content production cost, audience age skew, tone (playful, reverent,
edgy, neutral), and an interest-tag set. The seven launch figures were
profiled on the same axes — Curie skews 16-44 with a female-leaning,
STEM-oriented audience and a reverent tone; Tesla skews 18-44 male with
an edgier, meme-fluent following; Shakespeare's strongest pull is the
classroom; and so on.

For each (character, channel) pair the model computes a fit score
combining interest-tag overlap, age overlap, and tone match, then uses
that fit to adjust both the awareness reach calculation and the CAC
calculation. With LTV at $61.15 (consumer subscription at $11.99/month,
6 months retention, 85% gross margin), the LTV/3 rule sets the target
CAC at $20.38 and the breakeven CAC at $61.15. Nineteen out of
eighty-four character-channel pairs come in below LTV; the rest belong
in the awareness portfolio rather than the acquisition portfolio.

**The acquisition layer** is led by Google Search across every
character at a $30-$32 CAC and a 3-month payback. Search captures users
at the moment of intent — someone Googling "chat with Einstein AI" or
"Shakespeare conversation app" is pre-qualified in a way no display
channel can match, and the cost barely shifts between figures. Sitting
just behind it: **YouTube creator sponsorships** for the science and
history figures (Einstein, da Vinci, Armstrong, Tesla, Shakespeare,
Curie) at $42-$54 CAC, where long-form explanation suits the format and
host trust amplifies a reverent tone. **Podcast host-reads** are
particularly strong for Armstrong ($49 CAC) and round out the top three
for Einstein and Curie — the older, podcast-heavy demographic that
listens to space and science content is unusually well-targeted. **SEO
content** earns its place for Michelangelo, da Vinci, Tesla, and
Shakespeare, where evergreen written content compounds over time and
hobbyists tend to research before they subscribe. **Education trade
press** unlocks at the $100k tier for Shakespeare and Curie, where the
schools and universities pipeline becomes the largest LTV multiplier in
the business.

**The awareness layer** is where the more visual and conversational
channels do their best work. **TikTok** is the strongest awareness
channel for Curie, Einstein, and Tesla — the algorithm puts science and
"things you didn't know" content in front of audiences that no paid
search query would ever reach, and at a CPM of $7.50 the reach per
dollar is the highest of any paid channel. **Instagram Reels** plays
the same role for Curie, da Vinci, and Michelangelo, where the visual
format suits the artistic and aesthetic angle. **Reddit promoted posts**
deliver outsized awareness fit for Tesla — his fan communities already
exist there with a fit score of 1.48, the highest single character-
channel fit in the entire matrix — and meaningful awareness for
Einstein and Curie. **Pinterest** is a top-three awareness channel for
Michelangelo and da Vinci specifically, where Renaissance art content
naturally indexes. **Twitter/X** carries the debate-and-quote audience
that suits Tesla and Shakespeare for awareness, even though its
conversion rates make it a poor acquisition channel. **Meta feed**
provides broad reach for the older-skewing characters where audiences
still live in Facebook. **YouTube pre-roll** seeds awareness across the
science and history figures at a higher CPM than TikTok but with
better brand safety.

The portfolio recommendation that falls out of this is straightforward.
At a **$25,000/month per character** budget, allocate roughly $11-16k
to Google Search as the universal acquisition baseline, $6-9k to one
targeted creator channel (YouTube sponsorship or podcast host-read,
chosen by character), and the remainder to a long-tail acquisition
channel (SEO content for the visual-led figures, education trade press
once the classroom narrative is ready). Run the awareness layer in
parallel at a separate budget — TikTok and Reels for Curie, Einstein,
and Tesla; Pinterest and Reels for Michelangelo and da Vinci; Reddit
for Tesla and the science figures; podcast host-reads for Armstrong.
The awareness budget is sized to feed the acquisition funnel, not to
be measured on the same CAC math; its job is to seed branded search
demand and make the Search and YouTube buys cheaper over time.

A sensitivity check confirms the lineup is robust to retention
assumptions. If retention drops from 6 months to 3 months — halving
LTV to $30.58 — only Google Search remains profitable as a direct
acquisition channel for any character, and the awareness layer becomes
the only path to growth. If retention stretches to 9 months, almost
every channel turns acquisition-positive and the bottleneck becomes
content production capacity, not channel economics. The most leveraged
thing the product team can do is push retention from 3 to 6 months;
that single change unlocks the entire creator and podcast layer of the
acquisition strategy and turns the awareness layer's spillover into
direct ROI.

The dashboard at `HistOracle_Marketing_Dashboard.html` makes all of
this navigable per character. Click any figure to see the awareness
ranking and acquisition ranking side by side. The CAC heatmap shows
where to spend bottom-of-funnel money; the awareness heatmap shows
where to spend top-of-funnel money; the channel role table summarises
which channels carry their budget on awareness, on acquisition, or on
both across the full lineup. As with character selection, no single
metric makes the call: channel economics, audience fit, brand safety,
and time-to-signal each filter the recommendation independently, and
the role a channel plays for a given figure depends on how those
filters stack up.
