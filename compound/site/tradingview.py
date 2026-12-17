"""Safe, accessible TradingView price-chart panels for SEC earnings pages.

The ticker comes from the monitored company register, not arbitrary page input.
TradingView price data is distinct from the site's source-verified SEC metrics.
"""
from __future__ import annotations

from html import escape
import re

# TradingView Partner Program ID (publisher's own, 17 December 2026).
# Only used on the visible "open in TradingView" text link with a disclosure;
# the embedded widget's own attribution link must stay organic per the partner rules.
TRADINGVIEW_AFFILIATE_ID = "1177835"


_TICKER_RE = r"(?:[A-Z][A-Z0-9_]{1,14}:)?[A-Z0-9][A-Z0-9.-]{0,11}"


def tradingview_affiliate_url(symbol: str) -> str:
    """Affiliate link to a symbol's TradingView page, or "" for an invalid ticker."""
    ticker = str(symbol or "").strip().upper()
    if not re.fullmatch(_TICKER_RE, ticker):
        return ""
    ticker = ticker.replace("-", ".").replace(":", "-")
    return f"https://www.tradingview.com/symbols/{ticker}/?aff_id={TRADINGVIEW_AFFILIATE_ID}"


_RANGES = {"1m", "3m", "6m", "12m", "60m", "all"}


def render_tradingview_panel(symbol: str, company_name: str = "", variant: str = "compact",
                             placement: str = "earnings", title: str = "",
                             time_range: str = "") -> str:
    """Return progressive-enhancement markup without blocking external scripts.

    Any unrecognised ticker or variant fails closed, rather than rendering an
    arbitrary external symbol or injecting untrusted content into the DOM.
    """
    ticker = str(symbol or "").strip().upper()
    if not re.fullmatch(_TICKER_RE, ticker):
        return ""
    if variant not in {"compact", "advanced"}:
        return ""
    # The SEC constituent register uses e.g. BRK-B / BF-B; TradingView uses dots.
    ticker = ticker.replace("-", ".")
    name = escape(str(company_name or ticker).strip())
    safe_ticker = escape(ticker, quote=True)
    heading = "Interactive stock chart" if variant == "advanced" else "Share price context"
    description = (
        "Explore the historical share price. The chart below is supplied by TradingView, "
        "not the SEC, and is separate from the financial results on this page."
        if variant == "advanced" else
        "Historical market prices, separate from the SEC financial results above."
    )
    if placement == "article":
        heading = f"{name} share price"
        description = "Live price chart supplied by TradingView. Market data may be delayed."
        if title:
            heading = escape(title.strip())
            description = "Chart supplied by TradingView. Data may be delayed or revised."
    rng = time_range.lower() if time_range.lower() in _RANGES else ""
    range_attr = f' data-tv-range="{rng}"' if rng else ""
    url = "https://www.tradingview.com/symbols/" + ticker.replace(":", "-") + "/"
    aff_url = tradingview_affiliate_url(ticker)
    # In articles the heading must not be picked up as a table-of-contents section.
    tag = "h3" if placement == "article" else "h2"
    extra = " compound-tv-in-article" if placement == "article" else ""
    return (
        f'<section class="compound-tv-panel compound-tv-{variant}{extra}" '
        f'data-compound-tradingview data-tv-symbol="{safe_ticker}" data-tv-variant="{variant}"{range_attr} '
        f'aria-labelledby="compound-tv-title">'
        f'<div class="compound-tv-heading"><div><p class="compound-tv-eyebrow">MARKET DATA / TRADINGVIEW</p>'
        f'<{tag} id="compound-tv-title">{heading}</{tag}>'
        f'<p class="compound-tv-description">{description}</p></div>'
        f'<div class="compound-tv-actions"><span class="compound-tv-ticker">{safe_ticker}</span>'
        '<button type="button" class="compound-tv-expand" data-tv-expand aria-pressed="false" '
        'aria-label="Expand interactive stock chart">Expand chart</button></div></div>'
        '<div class="tradingview-widget-container">'
        '<div class="tradingview-widget-container__widget" aria-label="Interactive share price chart">'
        '<p class="compound-tv-loading">Interactive chart loads as you scroll to it.</p>'
        '</div><div class="tradingview-widget-copyright">'
        f'<a href="{url}" target="_blank" rel="noopener nofollow">{safe_ticker} stock price</a>'
        '<span> by TradingView</span></div></div>'
        f'<p class="compound-tv-footnote">Market data may be delayed or unavailable for some securities. '
        f'<a href="{url}" target="_blank" rel="noopener nofollow">'
        f'{name} ({safe_ticker}) chart</a> by TradingView. '
        'TradingView branding and market-data attribution remain visible.</p>'
        f'<p class="compound-tv-affiliate"><a class="compound-tv-affiliate-button" '
        f'href="{escape(aff_url, quote=True)}" target="_blank" '
        f'rel="sponsored noopener">Open the full {safe_ticker} chart on TradingView ↗</a> '
        '<span class="compound-tv-disclosure">(affiliate link: Compound.ie may earn a commission '
        'if you buy a paid TradingView plan, at no extra cost to you)</span></p>'
        '</section>'
    )


def insert_mid_article(body: str, block: str) -> str:
    """Place a block after the paragraph nearest 40% of the article, away from other
    asides/figures/tables. Short pieces (fewer than 6 paragraphs) are left unchanged."""
    ends = [m.end() for m in re.finditer(r"</p>", body, re.IGNORECASE)]
    if not block or len(ends) < 6:
        return body
    lo, hi, target = len(body) * 0.25, len(body) * 0.65, len(body) * 0.40
    ok = [p for p in ends[2:] if lo <= p <= hi
          and not re.match(r"\s*<(aside|figure|table|div)", body[p:p + 20], re.IGNORECASE)]
    if not ok:
        return body
    at = min(ok, key=lambda p: abs(p - target))
    return body[:at] + block + body[at:]
