import json
import csv
import os
import logging
from config import OUTPUT_DIR, SENTIMENT_FILE, RANKINGS_FILE, REPORT_FILE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

GROUPS = [
    ("Highly Positive",      0.4,   1.1),
    ("Moderately Positive",  0.1,   0.4),
    ("Mixed/Neutral",       -0.1,   0.1),
    ("Moderately Negative", -0.4,  -0.1),
    ("Highly Negative",     -1.1,  -0.4),
]


def assign_group(score):
    for name, low, high in GROUPS:
        if low <= score < high:
            return name
    return "Mixed/Neutral"


def run_rankings(sentiment_data=None):
    if sentiment_data is None:
        path = os.path.join(OUTPUT_DIR, SENTIMENT_FILE)
        with open(path) as f:
            sentiment_data = json.load(f)

    ranked = []
    for entry in sentiment_data:
        agg = entry.get("aggregate", {})
        score = agg.get("avg_llm_score", 0.0)
        ranked.append({
            "figure": entry["figure"],
            "avg_score": round(score, 4),
            "group": assign_group(score),
            "positive_pct": agg.get("positive_pct", 0),
            "negative_pct": agg.get("negative_pct", 0),
            "neutral_pct": agg.get("neutral_pct", 0),
            "total_texts": agg.get("total_texts", 0),
            "distilbert_positive_pct": agg.get("distilbert_positive_pct", 0),
        })

    ranked.sort(key=lambda x: x["avg_score"], reverse=True)

    # Group summary
    groups = {name: [] for name, _, _ in GROUPS}
    for entry in ranked:
        groups[entry["group"]].append(entry["figure"])

    output = {"ranked": ranked, "groups": groups}

    # Save JSON
    json_path = os.path.join(OUTPUT_DIR, RANKINGS_FILE)
    with open(json_path, "w") as f:
        json.dump(output, f, indent=2)

    # Save CSV
    csv_path = os.path.join(OUTPUT_DIR, REPORT_FILE)
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "rank", "figure", "avg_score", "group",
            "positive_pct", "negative_pct", "neutral_pct",
            "distilbert_positive_pct", "total_texts"
        ])
        writer.writeheader()
        for i, entry in enumerate(ranked, 1):
            writer.writerow({"rank": i, **entry})

    # Print summary
    print("\n" + "="*70)
    print("HISTORACLE - HISTORICAL FIGURE SENTIMENT RANKINGS")
    print("="*70)
    for group_name, _, _ in GROUPS:
        figures = groups[group_name]
        if figures:
            print(f"\n{group_name.upper()}:")
            for fig in figures:
                row = next(r for r in ranked if r["figure"] == fig)
                print(f"  {row['figure']:<30} score: {row['avg_score']:+.3f}  "
                      f"(+{row['positive_pct']}% / -{row['negative_pct']}% / ~{row['neutral_pct']}%)")

    print(f"\nFull report saved to: {csv_path}")
    print(f"Rankings JSON saved to: {json_path}")
    return output


if __name__ == "__main__":
    run_rankings()
