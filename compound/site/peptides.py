"""Peptides research hub: loads content/peptides.yml into the /peptides/ hub page.

Each entry points to an existing published article (the research page). The hub only
lists what the articles cover, so every claim on it is sourced in the linked page.
"""
from __future__ import annotations

from pathlib import Path

import yaml

HUB_URL = "/peptides/"
GROUPS = {
    "approved": "Approved peptide medicines",
    "unapproved": "Popular unapproved peptides",
    "guide": "Peptide guides",
}
STATUSES = {
    "authorised": "Authorised medicine (prescription)",
    "not-authorised": "Not authorised in Ireland or the EU",
    "trial": "In clinical trials, not authorised",
    "cosmetic-only": "Cosmetic ingredient only; injections not authorised",
    "eu-recommended": "Recommended for EU approval; not yet authorised",
    "us-only": "Approved in the US only; not authorised in the EU",
}


def load_peptides(content: Path, articles_by_url: dict) -> dict | None:
    path = content / "peptides.yml"
    if not path.is_file():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    for key in ("checked", "entries", "faqs"):
        if not data.get(key):
            raise ValueError(f"peptides.yml missing {key}")
    entries = []
    for raw in data["entries"]:
        where = raw.get("name", "?")
        for key in ("name", "group", "url", "sold_for", "line"):
            if not raw.get(key):
                raise ValueError(f"Peptide entry missing {key}: {where}")
        if raw["group"] not in GROUPS:
            raise ValueError(f"Unknown peptide group for {where}: {raw['group']}")
        if raw["group"] != "guide" and raw.get("status") not in STATUSES:
            raise ValueError(f"Unknown peptide status for {where}: {raw.get('status')}")
        article = articles_by_url.get(raw["url"])
        if article is None:
            raise ValueError(f"Peptide entry links to an unknown or unpublished page: {raw['url']}")
        entries.append({**raw, "status_label": STATUSES.get(raw.get("status"), ""),
                        "title": article.title, "image": article.image, "article": article})
    groups = [{"slug": slug, "label": label, "entries": [e for e in entries if e["group"] == slug]}
              for slug, label in GROUPS.items()]
    return {"url": HUB_URL, "checked": str(data["checked"]), "entries": entries,
            "groups": [g for g in groups if g["entries"]], "faqs": data["faqs"],
            "compounds": [e for e in entries if e["group"] != "guide"]}


def peptides_schema(hub: dict, site_url: str) -> dict:
    url = site_url + HUB_URL
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": "Peptides in Ireland: research library", "url": url,
         "inLanguage": "en-IE", "dateModified": hub["checked"],
         "about": {"@type": "Thing", "name": "Peptides"}},
        {"@type": "ItemList", "name": "Peptides covered", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": e["name"], "url": site_url + e["url"]}
            for i, e in enumerate(hub["entries"], 1)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": site_url + "/"},
            {"@type": "ListItem", "position": 2, "name": "Health", "item": site_url + "/health/"},
            {"@type": "ListItem", "position": 3, "name": "Peptides", "item": url}]},
    ]}
