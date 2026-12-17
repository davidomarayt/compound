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


def render_tradingview_panel(symbol: str, company_name: str = "", variant: str = "compact") -> str:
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
    url = "https://www.tradingview.com/symbols/" + ticker.replace(":", "-") + "/"
    aff_url = tradingview_affiliate_url(ticker)
    return (
        f'<section class="compound-tv-panel compound-tv-{variant}" '
        f'data-compound-tradingview data-tv-symbol="{safe_ticker}" data-tv-variant="{variant}" '
        f'aria-labelledby="compound-tv-title">'
        f'<div class="compound-tv-heading"><div><p class="compound-tv-eyebrow">MARKET DATA / TRADINGVIEW</p>'
        f'<h2 id="compound-tv-title">{heading}</h2>'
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
        f'<p class="compound-tv-affiliate"><a href="{escape(aff_url, quote=True)}" target="_blank" '
        f'rel="sponsored noopener">Open the full {safe_ticker} chart on TradingView</a> '
        '<span class="compound-tv-disclosure">(affiliate link: Compound.ie may earn a commission '
        'if you buy a paid TradingView plan, at no extra cost to you)</span></p>'
        '</section>'
    )


# Banner creatives supplied by the TradingView Partner Program (300x250 + 2x, 728x90 + 2x).
# Only shown on investing, stock and company articles, always labelled as sponsored.
BANNER_TAGS = frozenset({"stocks", "investing", "company-research", "mag8-analysis"})


def banner_eligible(tags: list[str] | tuple[str, ...], *, automated_earnings: bool = False,
                    private_company: bool = False) -> bool:
    """Markets/company/wealth-investing articles only; earnings pages already carry a chart panel."""
    if automated_earnings or private_company:
        return False
    return bool(BANNER_TAGS.intersection(tags or ()))


def render_tradingview_banner(position: str, symbol: str = "") -> str:
    """Sponsored banner markup. position: "mid" (300x250) or "end" (728x90 on wider screens)."""
    if position not in {"mid", "end"}:
        return ""
    url = tradingview_affiliate_url(symbol) if symbol else ""
    url = url or f"https://www.tradingview.com/?aff_id={TRADINGVIEW_AFFILIATE_ID}"
    base = "/static/images/ads/tradingview-"
    square = (f'<img src="{base}300x250.jpg" srcset="{base}300x250.jpg 1x, {base}600x500.jpg 2x" '
              'width="300" height="250" loading="lazy" decoding="async" alt="TradingView: the fastest way to follow markets. Launch Chart.">')
    if position == "mid":
        picture = square
    else:
        picture = (f'<picture><source media="(min-width: 760px)" '
                   f'srcset="{base}728x90.jpg 1x, {base}1456x180.jpg 2x" width="728" height="90">'
                   f'{square}</picture>')
    return (
        f'<aside class="tv-banner tv-banner-{position}" aria-label="Sponsored: TradingView">'
        '<p class="tv-banner-label">Sponsored</p>'
        f'<a href="{escape(url, quote=True)}" target="_blank" rel="sponsored noopener nofollow">{picture}</a>'
        '<p class="tv-banner-disclosure">Affiliate link: Compound.ie may earn a commission if you buy a paid '
        'TradingView plan, at no extra cost to you.</p></aside>'
    )


def insert_mid_banner(body: str, banner: str) -> str:
    """Place the banner after the ~40% paragraph, never next to another aside, and never in short pieces."""
    import re as _re
    ends = [m.end() for m in _re.finditer(r"</p>", body, _re.IGNORECASE)]
    if len(ends) < 6 or not banner:
        return body
    lo, hi, target = len(body) * 0.30, len(body) * 0.65, len(body) * 0.42
    ok = [p for p in ends[2:] if lo <= p <= hi
          and not _re.match(r"\s*<(aside|figure|table)", body[p:p + 20], _re.IGNORECASE)
          and not body[max(0, p - 400):p].count("</aside>")]
    if not ok:
        return body
    at = min(ok, key=lambda p: abs(p - target))
    return body[:at] + banner + body[at:]
