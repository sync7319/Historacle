import argparse
import logging
import os
from config import HISTORICAL_FIGURES, OUTPUT_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

os.makedirs(OUTPUT_DIR, exist_ok=True)


def parse_args():
    parser = argparse.ArgumentParser(description="HistOracle Reddit Sentiment Pipeline")
    parser.add_argument("--figures", type=str, default=None,
                        help="Comma-separated list of figures to analyze (overrides config)")
    parser.add_argument("--skip-scrape", action="store_true",
                        help="Skip scraping, use existing raw data file")
    parser.add_argument("--skip-sentiment", action="store_true",
                        help="Skip sentiment analysis, use existing sentiment file")
    parser.add_argument("--only-rank", action="store_true",
                        help="Only run rankings on existing sentiment data")
    parser.add_argument("--skip-report", action="store_true",
                        help="Skip the LLM marketing report generation (Stage 4)")
    parser.add_argument("--report-top", type=int, default=15,
                        help="Number of top figures to write briefs for (default 15)")
    return parser.parse_args()


def main():
    args = parse_args()

    figures = HISTORICAL_FIGURES
    if args.figures:
        figures = [f.strip() for f in args.figures.split(",")]
        logger.info(f"Using custom figures list: {figures}")

    dataset = None
    sentiment_data = None

    # Stage 1: Scrape
    if not args.skip_scrape and not args.only_rank:
        logger.info("=" * 50)
        logger.info("STAGE 1: REDDIT SCRAPING")
        logger.info("=" * 50)
        from scraper import run_scraper
        dataset = run_scraper(figures)
        logger.info(f"Scraping complete. {len(dataset)} figures collected.")
    else:
        logger.info("Skipping scrape stage.")

    # Stage 2: Sentiment
    if not args.skip_sentiment and not args.only_rank:
        logger.info("=" * 50)
        logger.info("STAGE 2: SENTIMENT ANALYSIS")
        logger.info("=" * 50)
        from sentiment import run_sentiment
        sentiment_data = run_sentiment(dataset)
        logger.info("Sentiment analysis complete.")
    else:
        logger.info("Skipping sentiment stage.")

    # Stage 3: Rankings
    logger.info("=" * 50)
    logger.info("STAGE 3: RANKINGS & GROUPING")
    logger.info("=" * 50)
    from rankings import run_rankings
    results = run_rankings(sentiment_data)
    logger.info("Rankings complete.")

    # Stage 4: LLM Marketing Report
    if not args.skip_report:
        logger.info("=" * 50)
        logger.info("STAGE 4: MARKETING REPORT")
        logger.info("=" * 50)
        from report import run_report
        run_report(top_n=args.report_top)
        logger.info("Report complete.")
    else:
        logger.info("Skipping report stage.")

    logger.info("Pipeline complete.")
    return results


if __name__ == "__main__":
    main()
