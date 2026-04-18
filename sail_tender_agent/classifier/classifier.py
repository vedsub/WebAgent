from __future__ import annotations

from collections import Counter
from datetime import datetime, date
from typing import Any


# ── Plant-unit → category mapping ──────────────────────────────────────────

_PLANT_CATEGORY_RULES: list[tuple[str, list[str]]] = [
    ("Steel Plants", ["Bhilai", "Durgapur", "Rourkela", "Bokaro", "IISCO", "Alloy", "Salem", "Visvesvaraya"]),
    ("Commercial & Marketing", ["CMO", "Marketing"]),
    ("Raw Materials", ["RMD", "Collieries", "Coal"]),
    ("Corporate & Support", ["Corporate", "RDCIS", "SSO", "CET", "MTI", "EMD", "Logistics"]),
    ("Subsidiaries", ["SRCL", "ICVL", "Growth", "Chandrapur", "Kulti", "Refractory"]),
]

_DATE_FORMATS = ["%d-%b-%Y", "%d/%m/%Y", "%Y-%m-%d"]


# ── Helpers ────────────────────────────────────────────────────────────────

def _resolve_plant_category(plant_unit: str | None) -> str:
    """Map a plant_unit string to a high-level category."""
    if not plant_unit:
        return "Unknown"
    for category, keywords in _PLANT_CATEGORY_RULES:
        if any(kw.lower() in plant_unit.lower() for kw in keywords):
            return category
    return "Unknown"


def _parse_closing_date(raw: str | None) -> date | None:
    """Try multiple date formats and return a date or None."""
    if not raw or not raw.strip():
        return None
    raw = raw.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
    return None


def _compute_urgency(closing_date_str: str | None) -> str:
    """Return an urgency bucket based on the closing date."""
    parsed = _parse_closing_date(closing_date_str)
    if parsed is None:
        return "unknown"

    delta_days = (parsed - date.today()).days

    if delta_days < 0:
        return "closed"
    if delta_days == 0:
        return "closing_today"
    if delta_days <= 3:
        return "closing_3_days"
    if delta_days <= 7:
        return "closing_this_week"
    if delta_days <= 30:
        return "closing_this_month"
    return "future"


# ── Public API ─────────────────────────────────────────────────────────────

def classify(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Enrich every record with plant_category, tender_category, and urgency.

    Returns a new list of dicts; the originals are not mutated.
    """
    enriched: list[dict[str, Any]] = []

    for rec in records:
        row = rec.copy()
        row["plant_category"] = _resolve_plant_category(row.get("plant_unit"))
        row["tender_category"] = row.get("tender_category") or "Uncategorized"
        if not row["tender_category"].strip():
            row["tender_category"] = "Uncategorized"
        row["urgency"] = _compute_urgency(row.get("closing_date"))
        enriched.append(row)

    return enriched


def classify_summary(records: list[dict[str, Any]]) -> None:
    """Print a count breakdown per urgency bucket."""
    counts = Counter(r.get("urgency", "unknown") for r in records)

    print("\n── Urgency Breakdown ──")
    for bucket in [
        "closing_today",
        "closing_3_days",
        "closing_this_week",
        "closing_this_month",
        "future",
        "closed",
        "unknown",
    ]:
        count = counts.get(bucket, 0)
        print(f"  {bucket:25s} {count}")
    print(f"  {'TOTAL':25s} {len(records)}")
    print()
