from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

doc = Document()

# ── Page margins ─────────────────────────────────────────────────────────────
section = doc.sections[0]
section.top_margin    = Inches(1.0)
section.bottom_margin = Inches(1.0)
section.left_margin   = Inches(1.15)
section.right_margin  = Inches(1.15)

# ── Font helper ───────────────────────────────────────────────────────────────
def set_font(run, size=11, bold=False, color=None):
    run.font.name  = "Calibri"
    run.font.size  = Pt(size)
    run.font.bold  = bold
    if color:
        run.font.color.rgb = RGBColor(*color)

def add_paragraph(text, size=11, bold=False, space_after=6, align=WD_ALIGN_PARAGRAPH.LEFT, color=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after  = Pt(space_after)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.alignment    = align
    p.paragraph_format.line_spacing = Pt(16)
    run = p.add_run(text)
    set_font(run, size=size, bold=bold, color=color)
    return p

def add_heading(text, level_size=13, space_before=14, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after  = Pt(space_after)
    run = p.add_run(text)
    set_font(run, size=level_size, bold=True, color=(30, 30, 30))
    return p

def add_subheading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after  = Pt(3)
    run = p.add_run(text)
    set_font(run, size=11, bold=True, color=(60, 60, 60))
    return p

def add_divider():
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    run = p.add_run("─" * 72)
    set_font(run, size=9, color=(180, 180, 180))
    return p

# ─────────────────────────────────────────────────────────────────────────────
# TITLE BLOCK
# ─────────────────────────────────────────────────────────────────────────────
add_paragraph("HISTORACLE", size=22, bold=True, space_after=2,
              align=WD_ALIGN_PARAGRAPH.LEFT, color=(15, 15, 15))
add_paragraph("Character Marketing Report — Launch Priority Selection",
              size=12, bold=False, space_after=2,
              align=WD_ALIGN_PARAGRAPH.LEFT, color=(100, 100, 100))
add_paragraph(f"March 2026  |  Based on Reddit sentiment analysis across 38 historical figures",
              size=10, space_after=12, color=(140, 140, 140))
add_divider()

# ─────────────────────────────────────────────────────────────────────────────
# OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
add_heading("Overview")
add_paragraph(
    "This report identifies the five historical figures most worth prioritizing in HistOracle's initial marketing push, "
    "drawn from a sentiment analysis of 38 figures across approximately 25,000 Reddit posts and comments. The methodology "
    "combined DistilBERT for binary sentiment classification with a pool of large language models running continuous scoring "
    "from -1.0 to +1.0, capturing not just whether sentiment was positive or negative but how strongly and how consistently. "
    "The figures recommended here were selected on two criteria working together: sentiment quality, meaning a high ratio of "
    "positive to negative discourse with limited controversy, and cultural footprint, meaning sufficient Reddit engagement to "
    "indicate that a mainstream audience already has active interest and emotional investment in the figure.",
    space_after=8
)
add_paragraph(
    "The underlying principle behind this selection is the same one that should guide figure choices across the product: "
    "HistOracle works best when users arrive with curiosity rather than resistance. Figures who generate premise-level "
    "rejection — whether due to political controversy, moral complexity, or cultural sensitivity — create a problem no "
    "amount of product quality can solve. The five figures below carry none of that risk. What they share is a profile "
    "that draws people in: genius applied to something universally meaningful, stories with genuine dramatic tension, and "
    "reputations that have only grown stronger over time.",
    space_after=8
)

add_divider()

# ─────────────────────────────────────────────────────────────────────────────
# FIGURES
# ─────────────────────────────────────────────────────────────────────────────

figures = [
    {
        "name": "01  —  Nikola Tesla",
        "stats": "Sentiment score: +0.153  |  Positive: 35.5%  |  Negative: 17.1%  |  Sample: 586 texts",
        "body": [
            (
                "Tesla's numbers are strong, but the more important signal is the nature of his Reddit discourse. "
                "The 17.1% negative rate is the highest in this top five, yet almost none of that negativity is "
                "directed at Tesla himself. It is directed at Edison, at JP Morgan, at the institutions that "
                "suppressed his work. That distinction matters enormously for HistOracle. Negative sentiment about "
                "figures who wronged him translates directly into dramatic tension the product can use — users "
                "arrive primed to ask \"why did they do that to you\" and \"what would you have done differently.\" "
                "That is exactly the kind of emotionally loaded opening that makes an AI conversation feel real "
                "rather than performative."
            ),
            (
                "Tesla also has something rare among historical figures: an active, self-replenishing fanbase online "
                "rather than passive historical interest. Reddit communities dedicated to science, engineering, and "
                "technology treat him as something close to a patron saint of unrecognized genius, and that community "
                "is vocal, loyal, and inclined to share content they feel represents him authentically. A well-executed "
                "Tesla conversation on HistOracle is the kind of thing that gets screenshotted and posted. That organic "
                "distribution is difficult to manufacture and worth building around."
            ),
        ],
        "marketing": (
            "The marketing angle writes itself: the inventor who changed the modern world and never got credit for it. "
            "Lead with the AC/DC current wars, the Wardenclyffe Tower, the relationship with JP Morgan. Position the "
            "conversation as the one Tesla never got to have publicly — a chance to set the record straight. One guardrail "
            "worth noting: Tesla held some eugenicist-adjacent views later in life that surface occasionally in Reddit "
            "discussion. These do not dominate the discourse and are unlikely to be a user's first question, but the "
            "character needs to be calibrated to handle them without either endorsing them or breaking immersion."
        ),
    },
    {
        "name": "02  —  Leonardo da Vinci",
        "stats": "Sentiment score: +0.146  |  Positive: 34.6%  |  Negative: 13.4%  |  Sample: 636 texts",
        "body": [
            (
                "Da Vinci has the lowest negative rate of any figure in the dataset at 13.4%, which is not a coincidence. "
                "He is one of the only historical figures who exists almost entirely outside political or moral controversy — "
                "there is no revisionist debate to get swept into, no polarizing legacy to navigate, no community of critics "
                "pushing back against his reputation. The 636-text sample size gives this score meaningful statistical weight, "
                "and what it reflects is genuine, consistent admiration across the full range of Reddit communities."
            ),
            (
                "What makes him particularly valuable for HistOracle is that the breadth of his work creates natural "
                "entry points for almost any user. The conversation does not depend on someone arriving with a specific "
                "interest. Science-oriented users come in through his anatomical drawings and engineering designs. "
                "Art-oriented users come in through the Mona Lisa and the Vitruvian Man. History-oriented users come "
                "in through Renaissance Florence and his relationship with the Medici. That versatility means da Vinci "
                "can function as an introduction to the product itself — the figure you put in the onboarding flow "
                "because almost no one will decline the conversation."
            ),
        ],
        "marketing": (
            "Position him as the original polymath — the template for what human potential looks like when curiosity "
            "is not constrained by discipline boundaries. The marketing hook is the question every user already has: "
            "how does one person do all of that? His unfinished projects, particularly the Gran Cavallo equestrian "
            "statue and his flying machine designs, give the conversation genuine dramatic texture. The line between "
            "genius and obsession is well-documented in the historical record and plays extremely well in an interactive format."
        ),
    },
    {
        "name": "03  —  Neil Armstrong",
        "stats": "Sentiment score: +0.144  |  Positive: 34.5%  |  Negative: 14.1%  |  Sample: 475 texts",
        "body": [
            (
                "Armstrong is the cleanest figure in the dataset. The 14.1% negative rate traces almost entirely to "
                "moon landing conspiracy discourse — and critically, that negativity is users arguing against the "
                "conspiracy theory, not expressing hostility toward Armstrong himself. He is one of the few figures "
                "in the analysis where essentially no one holds a negative view of him as a person. There is no "
                "controversy about his character, no revisionist reading of his legacy, and no community of critics "
                "invested in diminishing what he accomplished."
            ),
            (
                "The appeal is also unusually broad. Space exploration content performs across demographics in a way "
                "that few historical topics do — it reaches science enthusiasts, history enthusiasts, children, "
                "parents, and general audiences simultaneously. Armstrong specifically benefits from the fact that "
                "the moon landing remains the single most watched live television event in human history. That "
                "cultural footprint translates into a near-universal \"I know who that is\" recognition that "
                "reduces the barrier to starting a conversation."
            ),
        ],
        "marketing": (
            "The marketing angle is the most emotionally direct of any figure in this list: what was it actually like? "
            "The loneliness of the lunar surface, the technical near-disasters during the descent, the silence of "
            "space — these are experiences no other person alive can speak to, and that exclusivity is the product. "
            "Armstrong is also the strongest figure in this group for family and education positioning, which represents "
            "a meaningful audience segment that HistOracle should be addressing explicitly. A father-daughter pair "
            "asking Neil Armstrong about the moon is a marketing image worth building toward."
        ),
    },
    {
        "name": "04  —  Michelangelo",
        "stats": "Sentiment score: +0.139  |  Positive: 33.4%  |  Negative: 14.0%  |  Sample: 686 texts",
        "body": [
            (
                "Michelangelo has the largest Reddit sample size in the top five at 686 texts, which makes his sentiment "
                "score the most statistically reliable of the group. At 14.0% negative, he matches Armstrong for second "
                "lowest hostility in this cohort, and what little criticism exists centers on Renaissance-era historical "
                "debates rather than anything approaching a modern controversy. His reputation has not just survived "
                "500 years — it has compounded."
            ),
            (
                "The aspect of Michelangelo that Reddit engages with most is not the finished work but the person "
                "behind it. His difficult temperament, his tumultuous relationship with Pope Julius II, his deep "
                "religious conflicts, his obsession with the physical human form — these are the threads users follow. "
                "That is valuable for HistOracle because it means the conversation is not limited to art history. "
                "It becomes a conversation about what it costs to produce something that will outlast everyone who "
                "ever criticized you, and that is a question with universal resonance."
            ),
        ],
        "marketing": (
            "The Sistine Chapel is the obvious entry point but should not be the only one. The more interesting "
            "marketing angle is the friction: four years on his back painting a ceiling for a pope he despised, "
            "producing what became one of the most viewed artworks in human history. That tension between "
            "circumstance and output is something every professional can relate to. Michelangelo also pairs "
            "naturally with da Vinci in campaign framing — a Renaissance duo that ran in parallel without ever "
            "directly collaborating, and who Reddit treats as the two poles of what artistic genius looked like in that era."
        ),
    },
    {
        "name": "05  —  Sun Tzu",
        "stats": "Sentiment score: +0.139  |  Positive: 38.5%  |  Negative: 17.6%  |  Sample: 693 texts",
        "body": [
            (
                "Sun Tzu has the highest positivity rate of any figure in the full dataset at 38.5%, and his Reddit "
                "volume of 693 texts gives that number real weight. The 17.6% negative rate is notable but not "
                "disqualifying — it reflects the same pattern seen in Tesla, where the friction is generative "
                "rather than hostile. In Sun Tzu's case, the negativity comes from debates about whether The Art "
                "of War has been over-applied to modern business, which is exactly the kind of intellectual "
                "argument that makes for a good conversation rather than a bad reputation."
            ),
            (
                "He occupies a different audience segment than the other four figures on this list, and that is "
                "precisely why he belongs here. While da Vinci and Michelangelo draw art and history audiences, "
                "and Tesla and Armstrong draw science and engineering audiences, Sun Tzu pulls from strategy, "
                "philosophy, business, and military history simultaneously. His Reddit presence cuts across "
                "r/history, r/business, r/philosophy, and r/military in roughly equal measure. That cross-segment "
                "reach is unusual and extends HistOracle's addressable audience meaningfully."
            ),
        ],
        "marketing": (
            "The marketing angle should lean into the gap between how Sun Tzu is quoted and who he actually was. "
            "The Art of War is the most cited strategic text in modern business, but most people who cite it "
            "have never engaged with the full context — the era, the warfare it was designed for, the philosophy "
            "underneath the strategy. The product pitch almost writes itself: stop reading the LinkedIn quote "
            "and have the actual conversation. That framing is irreverent enough to generate attention while "
            "being substantive enough to justify the product."
        ),
    },
]

for fig in figures:
    add_heading(fig["name"], level_size=12, space_before=16, space_after=3)
    add_paragraph(fig["stats"], size=9, bold=False, space_after=8, color=(100, 100, 100))
    for para in fig["body"]:
        add_paragraph(para, space_after=7)
    add_subheading("Marketing Approach")
    add_paragraph(fig["marketing"], space_after=10)
    add_divider()

# ─────────────────────────────────────────────────────────────────────────────
# CLOSING NOTE
# ─────────────────────────────────────────────────────────────────────────────
add_heading("A Note on What Comes Next", level_size=12, space_before=14)
add_paragraph(
    "Fifteen figures from the original list — including Michael Jackson, Steve Jobs, Elvis Presley, Princess Diana, "
    "Muhammad Ali, and Bruce Lee — have not yet been analyzed. Several of these carry cultural footprints that could "
    "challenge or displace figures in the current top five, particularly in terms of mainstream name recognition. "
    "This report reflects the best available data at the time of writing and should be treated as a strong working "
    "foundation rather than a final answer. Once the remaining figures are processed, a second pass ranking all 53 "
    "together will give a more complete picture of where the launch lineup should ultimately land.",
    space_after=8
)

# ─────────────────────────────────────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────────────────────────────────────
path = "output/HistOracle_Character_Marketing_Report.docx"
doc.save(path)
print(f"Saved → {path}")
