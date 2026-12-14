"""Prize money database: loads content/prize-money/*.yml into hub, sport and event pages."""
from __future__ import annotations

from urllib.parse import urlsplit

import yaml

HUB_URL = "/sport/prize-money/"
SYMBOLS = {"GBP": "£", "USD": "$", "AUD": "A$", "EUR": "€"}


def money(amount: float, currency: str) -> str:
    return f"{SYMBOLS[currency]}{amount:,.0f}"


def compact(amount: float, currency: str) -> str:
    sym = SYMBOLS[currency]
    if amount >= 1_000_000:
        return f"{sym}{amount / 1_000_000:,.3f}".rstrip("0").rstrip(".") + "m"
    return f"{sym}{amount:,.0f}"


def euro(amount: float, currency: str, rates: dict) -> str:
    value = amount / rates[currency]["rate"]
    return f"€{value / 1_000_000:,.2f}m" if value >= 1_000_000 else f"€{value:,.0f}"


def _check_source(item: dict, where: str) -> None:
    if urlsplit(item.get("url", "")).scheme != "https" or not item.get("title"):
        raise ValueError(f"Prize money source needs a title and https URL: {where}")


def load_prize_money(content, article_urls):
    folder = content / "prize-money"
    config_path = folder / "_config.yml"
    if not config_path.is_file():
        return None
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    rates = config["rates"]
    sports = []
    events = []
    for slug, meta in config["sports"].items():
        data_path = folder / f"{slug}.yml"
        if not data_path.is_file():
            continue
        sport = {"slug": slug, **meta, "url": f"{HUB_URL}{slug}/", "events": []}
        for raw in yaml.safe_load(data_path.read_text(encoding="utf-8")) or []:
            where = f"{slug}/{raw.get('slug')}"
            for key in ("slug", "name", "edition", "currency", "summary", "context", "rows", "sources", "checked"):
                if not raw.get(key):
                    raise ValueError(f"Prize money event missing {key}: {where}")
            if raw["currency"] not in rates:
                raise ValueError(f"No exchange rate for {raw['currency']}: {where}")
            for src in raw["sources"]:
                _check_source(src, where)
            for rel in raw.get("related") or []:
                if rel["url"] not in article_urls:
                    raise ValueError(f"Unknown related article for {where}: {rel['url']}")
            cur = raw["currency"]
            rows = []
            for row in raw["rows"]:
                if not isinstance(row.get("amount"), (int, float)) or row["amount"] <= 0:
                    raise ValueError(f"Bad amount in {where}: {row}")
                rows.append({**row, "money": money(row["amount"], cur), "euro": euro(row["amount"], cur, rates),
                             "loser_money": money(row["loser"], cur) if row.get("loser") else "",
                             "loser_euro": euro(row["loser"], cur, rates) if row.get("loser") else ""})
            top = raw["rows"][0]["amount"]
            event = {
                **raw, "sport": slug, "sport_label": meta["label"], "rows": rows,
                "url": f"{HUB_URL}{slug}/{raw['slug']}/", "sport_url": sport["url"],
                "title": f"{raw['name']} prize money {raw['edition']}",
                "top_money": money(top, cur), "top_euro": euro(top, cur, rates),
                "total_money": money(raw["total"], cur) if raw.get("total") else "",
                "total_compact": compact(raw["total"], cur) if raw.get("total") else "",
                "total_euro": euro(raw["total"], cur, rates) if raw.get("total") else "",
                "rate": rates[cur], "checked": raw["checked"].isoformat(),
                "history": [{**h, "money": money(h["total"], cur), "euro": euro(h["total"], cur, rates)}
                            for h in raw.get("history") or []],
                "has_loser": "loser" in (raw.get("columns") or []),
            }
            if event["has_loser"] is False and any(r["loser_money"] for r in rows):
                event["has_loser"] = True
            if raw.get("total") and raw["rows"][0].get("count") and "amount" in raw["rows"][0]:
                event["winner_share"] = f"{top / raw['total'] * 100:.0f}%"
            sport["events"].append(event)
            events.append(event)
        if sport["events"]:
            sports.append(sport)
    seen = set()
    for e in events:
        if e["url"] in seen:
            raise ValueError(f"Duplicate prize money page: {e['url']}")
        seen.add(e["url"])
    return {"sports": sports, "events": events, "checked": config["checked"].isoformat(),
            "rates": rates, "rate_source": config["rate_source"], "url": HUB_URL}


def event_faqs(e: dict) -> list[tuple[str, str]]:
    rate = e["rate"]
    faqs = [(f"How much does the {e['name']} winner get in {e['edition']}?",
             f"{e['rows'][0]['label']}: {e['top_money']} (about {e['top_euro']}), according to the published schedule.")]
    if e["total_money"]:
        faqs.append((f"What is the total prize money at the {e['name']}?",
                     f"The {e['edition']} total is {e['total_money']} (about {e['total_euro']})."))
    faqs.append(("Where do these figures come from?",
                 "From " + "; ".join(s["title"] for s in e["sources"]) + f". Last checked {e['checked']}."))
    faqs.append(("How are the euro amounts worked out?",
                 f"We divide the {e['currency']} amount by the ECB reference rate of {rate['rate']} on {rate['date'].isoformat()}. "
                 "They are approximate and not the amounts players receive."))
    return faqs
