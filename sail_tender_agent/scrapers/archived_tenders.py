from __future__ import annotations

import json
from typing import Any

from browser_use import Agent
from langchain_openai import ChatOpenAI

from config import Config
from scrapers import create_browser


config = Config()
llm = ChatOpenAI(model="gpt-4o", api_key=config.OPENAI_API_KEY)

AGENT_TASK_PROMPT = """\
You are a web-scraping assistant. Follow these steps EXACTLY:

1. Navigate to {url}
2. In the "Document Type" dropdown/field, select "Tender".
3. Leave ALL other filters at their default values.
4. Click the "Search" button.
5. Wait for the results table to fully load.
6. If the results table is empty or shows "No records found", return an empty
   JSON array: []
7. For EVERY row visible in the results table, extract these fields exactly:
     - tender_title
     - tender_number
     - tender_date
     - plant_unit
     - issue_date
     - issue_time
     - closing_date
     - closing_time
     - status  (always set this to "archived")
8. If pagination controls exist (e.g. a "Next" button or page numbers), click
   Next to go to the next page and repeat step 7 for every subsequent page
   until no more pages remain.
9. Return the COMPLETE data as a JSON array of objects. Each object must have
   all nine fields listed above. Do NOT skip any rows or pages.
"""


async def scrape_archived_tenders() -> list[dict[str, Any]]:
    """Scrape all archived tenders from the SAIL Archive Search page.

    Uses a Browserbase-hosted Chrome browser and a GPT-4o agent to navigate
    the archive search form, paginate through results, and extract structured
    data. Each returned dict includes a ``status`` field set to ``"archived"``.

    Returns:
        A list of dicts, one per tender row. Returns an empty list when no
        results are found.
    """
    browser = await create_browser()

    agent = Agent(
        task=AGENT_TASK_PROMPT.format(url=config.TARGET_URL + "/Home/ArchiveSearch"),
        llm=llm,
        browser=browser,
    )

    try:
        result = await agent.run()
        raw = result.final_result()

        if not raw:
            print("Scraped page 1 — 0 archived tenders found")
            return []

        # Parse JSON; strip markdown code fences if present.
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]

        tenders: list[dict[str, Any]] = json.loads(text)

        if not isinstance(tenders, list):
            tenders = [tenders]

        # Ensure every row carries the archived status.
        for t in tenders:
            t.setdefault("status", "archived")

        print(f"Scraped page 1 — {len(tenders)} archived tenders found")
        return tenders

    finally:
        await browser.close()
