from __future__ import annotations

import asyncio
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from config import Config
from scrapers.active_tenders import scrape_active_tenders
from scrapers.archived_tenders import scrape_archived_tenders
from scrapers.eoi_scraper import scrape_eois
from classifier.classifier import classify, classify_summary


config = Config()


async def main() -> None:
    """Run all three scrapers concurrently, classify, and write output JSON."""

    # 1. Scrape all sources concurrently
    active, archived, eois = await asyncio.gather(
        scrape_active_tenders(),
        scrape_archived_tenders(),
        scrape_eois(),
    )

    # 2. Merge into one combined list
    all_records = active + archived + eois

    # 3. Classify
    classified = classify(all_records)

    # 4. Build summary breakdowns
    by_plant = dict(Counter(r.get("plant_category", "Unknown") for r in classified))
    by_tender = dict(Counter(r.get("tender_category", "Uncategorized") for r in classified))
    by_urgency = dict(Counter(r.get("urgency", "unknown") for r in classified))

    output = {
        "metadata": {
            "scraped_at": datetime.now(timezone.utc).isoformat(),
            "llm_model": "gpt-4o",
            "total_records": len(classified),
            "sources": {
                "active_tenders": len(active),
                "archived_tenders": len(archived),
                "eois": len(eois),
            },
        },
        "summary": {
            "by_plant_category": by_plant,
            "by_tender_category": by_tender,
            "by_urgency": by_urgency,
        },
        "records": classified,
    }

    # 5. Write to output JSON
    out_path = Path(config.OUTPUT_PATH)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False), encoding="utf-8")

    # 6. Print completion message
    print(f"Done — {len(classified)} records saved to {config.OUTPUT_PATH}")

    # 7. Print urgency breakdown
    classify_summary(classified)


if __name__ == "__main__":
    asyncio.run(main())
