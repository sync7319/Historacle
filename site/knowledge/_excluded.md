# HistOracle — Excluded Figures and Why

The engagement model identified several figures with strong predicted
performance. They were excluded for reasons the engagement model alone
cannot detect. This file documents the reasoning so the chatbot can answer
"why isn't X in the lineup?" questions accurately.

## Alexander the Great — 0.705 (highest predicted engagement)

Excluded. Alexander's Reddit discourse is dominated by debates about military
conquest, killing, and empire. The conversation is intense and the audience
skews toward people who want to argue, not people who want to learn through
chat. Risk of pushing casual users away in their first session.

## George Washington — 0.697

Excluded. Washington's reputation varies widely depending on someone's
political views. Engagement is high but driven by partisan reaction. Wrong
opening for a chat app that needs to feel safe and broadly appealing.

## Cleopatra — 0.549

Excluded despite being one of the highest-engagement figures in the dataset
(297 posts, median score 39). The Nemotron analysis showed a large portion
of her Reddit engagement is tied to debates about her racial and ethnic
identity, intensified by the 2023 Netflix series. An app that launches with
a polarizing figure risks starting on the wrong foot. Marie Curie scores
nearly as high (0.539) with none of that baggage; the swap costs 0.01
points of predicted engagement and removes the biggest controversy risk in
the dataset.

## Sun Tzu — 0.494

Excluded. His engagement is driven by Art of War quote-sharing and gaming
references, not biographical conversation. A chat app needs a figure with
a rich personal story people want to dig into. Sun Tzu performs on a
metric but would underdeliver in actual product use — there is little
personal biography to discuss, and the audience that engages with him
already knows his quotes.

## The broader lesson

These exclusions illustrate why the engagement model is one filter and not
the whole pipeline. The model measures *attention*. It cannot measure
whether the attention is the right kind, whether the audience is the right
audience, or whether the figure has enough biographical depth to support
sustained chat. That is what the qualitative Nemotron review provides.
