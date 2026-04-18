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
2. Wait for the EOI table to fully load.
3. If the table is empty or shows "No records found", return an empty
   JSON array: []
4. For EVERY row visible in the table, extract these fields exactly:
     - plant_unit
     - eoi_reference_number
     - eoi_description
     - eoi_type
     - document_type  (always set this to "EOI")
5. If pagination controls exist (e.g. a "Next" button or page numbers), click
   Next to go to the next page and repeat step 4 for every subsequent page
   until no more pages remain.
6. Return the COMPLETE data as a JSON array of objects. Each object must have
   all five fields listed above. Do NOT skip any rows or pages.
"""


async def scrape_eois() -> list[dict[str, Any]]:
    """Scrape all Expressions of Interest (EOIs) from the SAIL EOI page.

    Uses a Browserbase-hosted Chrome browser and a GPT-4o agent to read the
    EOI listing table, paginate through results, and extract structured data.
    Each returned dict includes a ``document_type`` field set to ``"EOI"``.

    Returns:
        A list of dicts, one per EOI row. Returns an empty list when no
        results are found.
    """
    browser = await create_browser()

    agent = Agent(
        task=AGENT_TASK_PROMPT.format(url="https://sailtenders.co.in/ANB/EOI"),
        llm=llm,
        browser=browser,
    )

    try:
        result = await agent.run()
        raw = result.final_result()

        if not raw:
            print("Scraped page 1 — 0 EOIs found")
            return []

        # Parse JSON; strip markdown code fences if present.
        text = raw.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]

        eois: list[dict[str, Any]] = json.loads(text)

        if not isinstance(eois, list):
            eois = [eois]

        # Ensure every row carries the EOI document type.
        for e in eois:
            e.setdefault("document_type", "EOI")

        print(f"Scraped page 1 — {len(eois)} EOIs found")
        return eois

    finally:
        await browser.close()
