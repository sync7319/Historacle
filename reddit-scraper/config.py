# HistOracle Reddit Scraper - Configuration
import os

# Historical figures to analyze
HISTORICAL_FIGURES = [
    # Ancient World
    "Cleopatra",
    "Julius Caesar",
    "Alexander the Great",
    "Ramesses II",
    "Socrates",
    "Aristotle",
    "Sun Tzu",
    "Confucius",
    "Charlemagne",
    "Saladin",

    # Renaissance & Enlightenment
    "Leonardo da Vinci",
    "Michelangelo",
    "William Shakespeare",
    "Galileo Galilei",
    "Isaac Newton",
    "Benjamin Franklin",
    "Mozart",
    "Beethoven",

    # Explorers & Conquerors
    "Marco Polo",
    "Christopher Columbus",
    "Napoleon Bonaparte",
    "Frederick the Great",
    "Catherine the Great",
    "Empress Wu Zetian",
    "Joan of Arc",
    "Queen Elizabeth I",
    "Simón Bolívar",

    # Scientists & Inventors
    "Charles Darwin",
    "Marie Curie",
    "Nikola Tesla",
    "Albert Einstein",
    "Stephen Hawking",

    # American Icons
    "George Washington",
    "Thomas Jefferson",
    "Abraham Lincoln",
    "Amelia Earhart",
    "Neil Armstrong",

    # Civil Rights & Peace
    "Mahatma Gandhi",
    "Martin Luther King Jr",
    "Nelson Mandela",
    "Rosa Parks",

    # 20th Century Icons
    "Pablo Picasso",
    "Frida Kahlo",
    "Walt Disney",
    "Charlie Chaplin",
    "Marilyn Monroe",
    "Audrey Hepburn",
    "Princess Diana",
    "Muhammad Ali",
    "Bruce Lee",
    "Elvis Presley",
    "Michael Jackson",
    "Steve Jobs",
]

# Subreddits to search (in order of relevance)
SUBREDDITS = [
    "history",
    "AskHistorians",
    "worldhistory",
    "HistoryMemes",
    "badhistory",
    "AskReddit",
    "todayilearned",
    "ChangeMyView",
    "explainlikeimfive",
    "Documentaries",
]

# Groq API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# NVIDIA Nemotron API
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NEMOTRON_RPM   = 40

# Scraping settings
MAX_POSTS_PER_FIGURE     = 100   # posts to fetch per figure per subreddit
MAX_COMMENTS_PER_POST    = 20    # top comments to collect per post
MAX_SUBREDDITS_TO_SEARCH = 5     # limit subreddits searched per figure (use top N from list)
MIN_SCORE                = 5     # minimum upvote score to include a post
MIN_COMMENT_LENGTH       = 20    # minimum chars for a comment to be analyzed
MAX_TEXT_LENGTH          = 512   # truncate texts to this length before sentiment

# Sentiment settings
SENTIMENT_BATCH_SIZE = 10          # texts per batch (~1350 tokens/call)
UTILIZATION          = 0.80        # target 80% of all rate limits
MAX_RETRIES          = 3

# Model pool — (name, rpm, tpm, rpd)
# Ordered by descending quality preference; scheduler picks fastest available slot.
# Excludes: canopylabs (<15 RPM), allam (Arabic), prompt-guard (classifier),
#           groq/compound (250 RPD too low), whisper (audio).
GROQ_MODEL_POOL = [
    ("meta-llama/llama-4-scout-17b-16e-instruct", 30,  30_000, 1_000),
    ("moonshotai/kimi-k2-instruct",               60,  10_000, 1_000),
    ("moonshotai/kimi-k2-instruct-0905",          60,  10_000, 1_000),
    ("llama-3.3-70b-versatile",                   30,  12_000, 1_000),
    ("openai/gpt-oss-120b",                       30,   8_000, 1_000),
    ("qwen/qwen3-32b",                            60,   6_000, 1_000),
    ("llama-3.1-8b-instant",                      30,   6_000, 14_400),  # overflow / high-RPD safety net
]

# Output
OUTPUT_DIR     = "output"
RAW_DATA_FILE  = "raw_reddit_data.json"
SENTIMENT_FILE = "sentiment_results.json"
RANKINGS_FILE  = "figure_rankings.json"
REPORT_FILE    = "historacle_report.csv"
