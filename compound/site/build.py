"""Static site generator. Reads content/**/*.md (YAML front matter + markdown) and renders public/.

URL structure: evergreen articles live under their pillar; timely news may use /news/<slug>/ via canonical_path.
Previews render to /preview/<token>/ with noindex and are never listed anywhere.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from html import escape as html_escape, unescape as html_unescape
from urllib.parse import urlparse
import re
import shutil
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import markdown
import yaml
from PIL import Image, ImageOps
from jinja2 import Environment, FileSystemLoader, select_autoescape

from compound.config import Settings
from compound.site.health_conditions import CONDITIONS_URL, condition_search_entries, load_conditions
from compound.site.finance_discovery import catalogue, source_links, write_discovery
from compound.site.stock_names import normalise_company_names
from compound.site.pia import load_pia_tracker, load_pia_launch_tracker
from compound.site.spending_explorer import prepare_spending_explorer
from compound.site.spending_programmes import prepare_programmes
from compound.site.spending_votes import prepare_votes
from compound.site.spending_vote30 import prepare_vote30_subheads
from compound.site.earnings_view import load_company_report
from compound.site.incremental import ArticleRenderCache, render_key
from compound.site.earnings_archive import prepare_recent_earnings
from compound.site.earnings_seo import PRIORITY as EARNINGS_SEO_PRIORITY, ORDER as EARNINGS_SEO_ORDER, build_earnings_seo, fiscal_period_display

PILLARS = ["health", "wealth", "happiness", "sport"]
PILLAR_LABELS = {"wealth": "Wealth", "health": "Health", "happiness": "Life", "sport": "Sport"}
PILLAR_PUBLIC_SLUGS = {"wealth": "wealth", "health": "health", "happiness": "life", "sport": "sport"}
from compound.site.funding import EU_URL as FUNDING_EU_URL, HUB_URL as FUNDING_URL, RI_URL as FUNDING_RI_URL, eur as funding_eur, eu_project_answer, funding_schema, institution_answer, load_funding, ri_award_answer
from compound.site.people import HUB_URL as PEOPLE_URL, fy_label as people_fy_label, load_people, people_schema, usd as people_usd, usd_m as people_usd_m, shares as people_shares, pct as people_pct, PVP_URL as PEOPLE_PVP_URL
from compound.site.prize_money import HUB_URL as PRIZE_MONEY_URL, event_faqs, load_prize_money
from compound.site.peptides import HUB_URL as PEPTIDES_URL, load_peptides, peptides_schema
from compound.site.sport import (SPORT_CATEGORIES, SPORT_CATEGORY_BY_SLUG, SPORT_FINANCE_TAGS,
                                 sport_article_url, sport_category_for)

MEDICINES_HUB_URL = "/health/medicines/"

COURSE_PARENTS = {
    # Investing in Ireland 101
    "before-you-invest-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "pension-vs-investing-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "shares-etfs-funds-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "investment-tax-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "diversification-portfolio-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "choose-investment-broker-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "investment-fees-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "how-much-to-invest-per-month-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "maintain-investment-portfolio-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "personal-investment-account-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    "personal-investment-account-ireland": ("Investing in Ireland 101", "/wealth/how-to-start-investing-in-ireland/"),
    # Pensions in Ireland 101
    "how-pensions-work-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "pension-options-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "pension-tax-relief-ireland-how-to-claim": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "how-much-pension-contribute-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "pension-funds-fees-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "changing-jobs-transfer-pension-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "when-can-i-access-pension-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    "pension-lump-sum-tax-ireland": ("Pensions in Ireland 101", "/wealth/pensions-in-ireland/"),
    # Buying a Home in Ireland 101
    "buying-home-budget-deposit-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "mortgage-approval-affordability-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "first-time-buyer-supports-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "house-hunting-bidding-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "sale-agreed-survey-valuation-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "solicitor-conveyancing-stamp-duty-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "fixed-vs-variable-mortgage-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "mortgage-protection-drawdown-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
    "closing-buying-home-ireland": ("Buying a Home in Ireland 101", "/wealth/buying-a-home-in-ireland/"),
}

DISCOVER_IMAGE_SIZES = {
    "1x1": (1200, 1200),
    "4x3": (1200, 900),
    "16x9": (1200, 675),
}
FAQ_SCHEMA_BLOCK = re.compile(
    r'<script\s+type=["\']application/ld\+json["\']>\s*\{(?:(?!</script>).)*?"@type"\s*:\s*"FAQPage"(?:(?!</script>).)*?</script>',
    re.IGNORECASE | re.DOTALL,
)

# Homepage "Worth your time" is deliberately capped at ten evergreen pages per pillar.
# These are the pages we want to receive the strongest recurring homepage internal-link signal.
HOME_SEO_PRIORITY = {
    "health": [
        "how-much-protein-do-you-need-ireland",
        "macronutrients-micronutrients-guide-ireland",
        "creatine-benefits-dosage-safety-ireland",
        "wegovy-mounjaro-ozempic-cost-ireland",
        "glp1-medicines-ireland-rise-evidence",
        "pregnancy-due-date-accuracy-lmp-vs-scan-ireland",
        "how-much-sleep-do-adults-need",
        "how-to-lower-cholesterol-what-moves-ldl",
        "lower-blood-pressure-naturally-what-works",
        "vitamin-d-ireland-winter-who-should-take-it",
    ],
    "wealth": [
        "health-insurance-ireland",
        "how-to-start-investing-in-ireland",
        "personal-investment-account-ireland",
        "pensions-in-ireland",
        "buying-a-home-in-ireland",
        "saving-for-your-child-ireland",
        "is-switching-your-mortgage-worth-it-ireland",
        "mortgage-overpayments-100-euro-ireland",
        "pension-tax-relief-ireland-how-to-claim",
        "rent-tax-credit-ireland-who-can-claim",
        "tax-credits-ireland-explained",
        "personal-investment-account-ireland",
    ],
    "happiness": [
        "how-to-be-happier-evidence-ireland",
        "burnout-symptoms-recovery-ireland",
        "how-to-make-friends-as-an-adult-ireland",
        "stress-symptoms-what-helps-ireland",
        "how-to-improve-self-esteem-confidence",
        "loneliness-ireland-how-common-what-helps",
        "how-to-stop-worrying-and-overthinking",
        "why-time-off-doesnt-feel-like-a-break",
        "when-did-you-last-do-something-for-fun",
        "happiness-for-a-100-year-life",
    ],
}

TOOL_SPONSORSHIP_CATEGORY_ORDER = [
    "Mortgages & Home Buying",
    "Pensions & Investing",
    "Home Energy",
    "Tax & Take-Home Pay",
    "Loans & Debt",
    "EV & Motoring",
    "Health",
    "Family & Life Planning",
]
TOOL_SPONSORSHIP_CATEGORY_BLURBS = {
    "Mortgages & Home Buying": "Mortgage, affordability, deposits, switching and home-buying costs.",
    "Pensions & Investing": "Long-term saving, pensions, retirement planning, net worth and investing.",
    "Home Energy": "Solar, electricity, BER, retrofit and home-energy planning.",
    "Tax & Take-Home Pay": "Irish income tax, take-home pay, USC, PRSI and other common taxes.",
    "Loans & Debt": "Repayment planning, debt payoff strategies and borrowing costs.",
    "EV & Motoring": "Driving costs, EV charging and car-finance comparisons.",
    "Health": "Evidence-based calculators for everyday health decisions.",
    "Family & Life Planning": "Childcare, pregnancy and longer-term household planning.",
}


TOOL_PRIMARY_RESULTS = {
    "mortgage-calculator": "monthly",
    "mortgage-overpayment-calculator": "interest_saved",
    "mortgage-borrowing-calculator": "purchase_price",
    "house-deposit-calculator": "deposit",
    "stamp-duty-calculator": "duty",
    "local-property-tax-calculator": "lpt",
    "loan-repayment-calculator": "monthly",
    "debt-repayment-calculator": "avalanche_interest",
    "savings-goal-calculator": "time",
    "net-worth-calculator": "net_worth",
    "regular-savings-calculator": "final",
    "pension-tax-relief-calculator": "relief",
    "capital-gains-tax-calculator": "tax",
    "pia-calculator": "projected_balance",
    "vat-calculator": "vat",
    "inflation-calculator": "future_cost",
    "emergency-fund-calculator": "target",
    "salary-hourly-rate-calculator": "hourly",
    "fuel-cost-calculator": "cost",
    "ev-charging-cost-calculator": "cost",
    "electricity-cost-calculator": "monthly",
    "budget-2027-calculator": "annual_gain",
    "employer-cost-calculator": "total_cost",
    "take-home-pay-calculator": "monthly_net",
    "income-tax-calculator": "final_tax",
    "usc-calculator": "usc",
    "prsi-calculator": "annual",
    "inheritance-tax-calculator": "cat",
    "rent-tax-credit-calculator": "credit",
    "help-to-buy-calculator": "claim",
    "first-home-scheme-calculator": "gap",
    "dirt-calculator": "net",
    "contractor-vs-salary-calculator": "net_difference",
    "investment-fee-calculator": "fee_gap",
    "fire-number-calculator": "target",
    "retirement-income-calculator": "monthly_income",
    "pension-projection-calculator": "projected",
    "rent-vs-buy-calculator": "difference",
    "mortgage-affordability-calculator": "indicative_price",
    "house-buying-costs-calculator": "total_upfront",
    "solar-payback-calculator": "payback",
    "ber-energy-cost-calculator": "saving",
    "solar-ev-battery-optimiser": "best_scenario",
    "whole-house-retrofit-planner": "payback",
    "myfuturefund-calculator": "total_2026",
    "home-care-cost-calculator": "after_weekly",
    "college-cost-calculator": "net_year",
    "funeral-cost-calculator": "total_cost",
    "nursing-home-cost-calculator": "first_year",
    "childcare-cost-calculator": "monthly",
    "childcare-return-to-work-calculator": "household_gain",
    "mortgage-switch-calculator": "lifetime_difference",
    "lifetime-cost-calculator": "lifetime_today_money",
    "car-finance-calculator": "ownership_summary",
    "nutrition-needs-calculator": "maintenance",
    "weight-loss-calculator": "kg_to_target",
    "glp1-cost-calculator-ireland": "total_cost",
    "pregnancy-due-date-calculator": "due_date",
    "alcohol-units-calories-cost-calculator": "standard_drinks",
    "redundancy-calculator-ireland": "statutory",
    "self-employed-tax-calculator-ireland": "net_income",
    "pension-lump-sum-calculator-ireland": "net_lump",
}

TOOL_CATEGORY_RESULT_NOTES = {
    "Mortgages & Home Buying": "Illustrative mortgage and home-buying estimate. Lender underwriting, product terms, fees and eligibility can change the real outcome.",
    "Pensions & Investing": "Long-term planning illustration, not a forecast. Returns, fees, tax, inflation and market conditions can materially change the outcome.",
    "Home Energy": "Energy-cost scenario using the assumptions entered. Actual generation, consumption, tariffs, grants and building performance can differ.",
    "Tax & Take-Home Pay": "2026/2027 planning estimate under the assumptions shown. Revenue records, personal circumstances, legislation and payroll treatment determine the actual liability.",
    "Loans & Debt": "Repayment illustration only. Use the APR, fees and contractual terms from the actual lender agreement before making a borrowing decision.",
    "EV & Motoring": "Running-cost illustration. Real-world efficiency, tariffs, fuel prices, finance, depreciation and driving conditions can change the result.",
    "Health": "Educational estimate, not a diagnosis or personalised clinical recommendation. Use the context and limitations below.",
    "Family & Life Planning": "Household planning estimate. Personal circumstances, eligibility, costs and future conditions can change the result.",
}

TOOL_FIELD_HELP = {
    "mortgage-calculator": {"rate": "Use the mortgage interest rate, not APRC. Test a higher rate as a stress scenario."},
    "mortgage-overpayment-calculator": {"overpayment": "Extra capital you intend to pay every month on top of the scheduled repayment."},
    "mortgage-borrowing-calculator": {"deposit": "Cash available for the property deposit only; keep buying costs and emergency savings separate."},
    "house-deposit-calculator": {"buyer_type": "Principal-home and buy-to-let purchases use different standard LTV limits."},
    "stamp-duty-calculator": {"price": "Enter the residential consideration/purchase price for a straightforward purchase."},
    "local-property-tax-calculator": {"value": "Use the property value relevant to the current LPT valuation rules, not the mortgage balance."},
    "loan-repayment-calculator": {"rate": "Use the annual borrowing rate from the quote; lender APR/fees can make the real cost differ."},
    "debt-repayment-calculator": {"extra_payment": "Money available each month after all required debt payments are maintained."},
    "savings-goal-calculator": {"rate": "A constant annual return assumption. Use a conservative figure for short-term goals."},
    "net-worth-calculator": {"home_value": "Use a realistic current market value, not the original purchase price."},
    "regular-savings-calculator": {"rate": "Modelled annual return before any tax or product-specific charges not already reflected."},
    "pension-tax-relief-calculator": {"earnings": "Relevant annual earnings used for the age-related relief limit; the calculation caps this at €115,000."},
    "capital-gains-tax-calculator": {"losses": "Enter allowable capital losses you intend to offset in this simplified scenario."},
    "vat-calculator": {"direction": "Choose whether the amount you entered is before VAT or already VAT-inclusive."},
    "inflation-calculator": {"rate": "A constant annual inflation assumption, not a forecast of future CPI."},
    "emergency-fund-calculator": {"expenses": "Use essential monthly spending that would continue if household income suddenly fell."},
    "salary-hourly-rate-calculator": {"hours": "Use paid working hours per week for the comparison, including regular paid hours only."},
    "fuel-cost-calculator": {"consumption": "Use real-world L/100 km if available; brochure figures can differ from actual driving."},
    "ev-charging-cost-calculator": {"loss": "Charging losses account for electricity drawn from the grid that does not reach the battery."},
    "electricity-cost-calculator": {"watts": "Rated appliance power can overstate average consumption for devices that cycle on and off."},
    "take-home-pay-calculator": {"band": "Use the standard-rate Income Tax band relevant to your circumstances, not automatically the default."},
    "income-tax-calculator": {"credits": "Tax credits reduce Income Tax euro-for-euro; they are different from deductions from taxable income."},
    "usc-calculator": {"income": "Enter annual income to which the standard USC schedule should be applied in this estimate."},
    "prsi-calculator": {"salary": "This calculator models employee Class A PRSI assumptions; other PRSI classes can differ."},
    "inheritance-tax-calculator": {"prior": "Relevant prior gifts/inheritances in the same CAT group can reduce the threshold remaining."},
    "rent-tax-credit-calculator": {"income_tax_liability": "The usable credit can be limited by the Income Tax you would otherwise owe."},
    "help-to-buy-calculator": {"tax_paid": "Enter qualifying Income Tax and DIRT available for refund under the scheme rules."},
    "first-home-scheme-calculator": {"deposit": "Cash deposit available before any shared-equity contribution."},
    "dirt-calculator": {"interest": "Enter gross deposit interest, not the deposit account balance."},
    "contractor-vs-salary-calculator": {"billable_days": "Use realistic paid client days after holidays, public holidays, admin, training and downtime."},
    "investment-fee-calculator": {"gross_return": "Use the same before-fee return for both scenarios so the fee difference is isolated."},
    "fire-number-calculator": {"withdrawal_rate": "A planning assumption, not a guaranteed sustainable withdrawal rate."},
    "retirement-income-calculator": {"withdrawal_rate": "Illustrative first-year withdrawal as a percentage of the retirement pot; it is not guaranteed income."},
    "pension-projection-calculator": {"annual_fee": "Annual percentage charge deducted from the modelled investment return."},
    "rent-vs-buy-calculator": {"years": "Time horizon is one of the strongest drivers because buying has large upfront transaction costs."},
    "mortgage-affordability-calculator": {"max_payment_pct": "Your own modelling limit as a share of gross monthly income; this is not a Central Bank rule."},
    "house-buying-costs-calculator": {"legal": "Use an itemised solicitor/conveyancing quote where possible, including VAT and relevant outlays."},
    "solar-payback-calculator": {"generation_per_kwp": "Use the installer/site-specific annual yield estimate where available instead of a national rule of thumb."},
    "ber-energy-cost-calculator": {"current_kwh_m2": "Use a relevant energy-use intensity figure; a BER letter alone is not a metered-consumption figure."},
    "solar-ev-battery-optimiser": {"ev_grid_rate": "Use the tariff the EV would genuinely use without solar, often a cheaper night/EV rate."},
    "whole-house-retrofit-planner": {"saving_pct": "Editable bill-saving assumption. Actual savings depend on the starting home, fuel, comfort and behaviour."},
    "myfuturefund-calculator": {"workplace_pension": "Existing qualifying pension contributions for the employment can affect auto-enrolment status."},
    "childcare-return-to-work-calculator": {"ncs_rate": "Enter the actual NCS hourly award available to your household if you know it."},
    "mortgage-switch-calculator": {"break_fee": "Ask the current lender for the actual fixed-rate break-fee quote rather than estimating it."},
    "lifetime-cost-calculator": {"inflation": "A constant scenario assumption across decades; category-specific prices will not all move at this rate."},
    "car-finance-calculator": {"pcp_balloon": "The final amount/GMFV left to pay at the end if you want to own the car."},
    "nutrition-needs-calculator": {"activity": "Choose the activity factor that best approximates your habitual activity; the result remains an estimate."},
    "pregnancy-due-date-calculator": {"assigned_due_date": "If your maternity team has assigned a due date from clinical dating, enter it here to use that date instead of LMP."},
    "alcohol-units-calories-cost-calculator": {"reduction_pct": "A what-if reduction applied to both intake and spend; it is not a clinical recommendation."},
}


PILLAR_BLURBS = {
    "wealth": "Irish tax credits, grants, pensions and money, explained for the person paying.",
    "health": "What the evidence actually says, without the hype.",
    "happiness": "Slower pieces on living well: relationships, habits, attention, and what the research says.",
    "sport": "The money behind sport: club finances, athlete earnings, sponsorship, investment and the cost of taking part.",
}
HERE = Path(__file__).parent
CEO_PROFILES_URL = "/stocks/profile/"
FRONT_MATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)


@dataclass
class Article:
    title: str
    slug: str
    pillar: str
    date: date
    summary: str
    body_html: str
    tags: list[str] = field(default_factory=list)
    sources: list[dict] = field(default_factory=list)
    figures: list[dict] = field(default_factory=list)
    email_cta: str = ""
    meta_description: str = ""
    charts: list[dict] = field(default_factory=list)
    pinned: bool = False
    path: Path | None = None
    image_path: str = ""
    image_alt: str = ""
    image_credit: str = ""
    image_source: str = ""
    series_id: str = ""
    series_order: int = 0
    publication_status: str = "published"
    canonical_path: str = ""
    seo_title: str = ""
    reviewed: date | None = None
    related_tools: list[str] = field(default_factory=list)
    tradingview_chart: dict = field(default_factory=dict)
    research_review_pending: bool = False
    research_checked: date | None = None
    medicine_use: str = ""
    medicine_conditions: list[str] = field(default_factory=list)
    medicine_index_name: str = ""
    medicine_search_aliases: list[str] = field(default_factory=list)
    sport_category: str = ""

    @property
    def body_with_charts(self) -> str:
        return place_charts(self.body_html, self.charts, self.pillar)

    @property
    def description(self) -> str:
        """Search-result description: the planned one, else the summary trimmed to ~155 chars."""
        d = (self.meta_description or self.summary or "").strip()
        return d if len(d) <= 160 else d[:157].rsplit(" ", 1)[0] + "…"

    @property
    def public_pillar_slug(self) -> str:
        return PILLAR_PUBLIC_SLUGS.get(self.pillar, self.pillar)

    @property
    def url(self) -> str:
        return sport_article_url(self.pillar, self.slug, self.canonical_path, self.sport_category)

    @property
    def sport_section(self) -> str:
        return sport_category_for(self.pillar, self.tags, self.sport_category)

    @property
    def sport_section_label(self) -> str:
        return SPORT_CATEGORY_BY_SLUG[self.sport_section]["label"] if self.sport_section else ""

    @property
    def pillar_label(self) -> str:
        return PILLAR_LABELS.get(self.pillar, self.pillar.title())

    @property
    def reading_minutes(self) -> int:
        return max(1, math.ceil(len(re.sub(r"<[^>]+>", " ", self.body_html).split()) / 220))

    @property
    def image(self) -> str:
        return self.image_path


@dataclass
class Page:
    title: str
    slug: str
    body_html: str
    canonical_path: str = ""
    meta_description: str = ""
    sources_checked: date | None = None
    hero_image_url: str = ""
    hero_image_alt: str = ""
    hero_image_credit: str = ""
    hero_image_source: str = ""
    seo_title: str = ""

    @property
    def is_claims_page(self) -> bool:
        return self.url.startswith("/wheres-my-money/what-can-i-claim/")

    @property
    def url(self) -> str:
        return self.canonical_path or f"/{self.slug}/"


def parse_markdown_file(path: Path) -> tuple[dict, str]:
    raw = path.read_text(encoding="utf-8")
    m = FRONT_MATTER.match(raw)
    if not m:
        return {}, raw
    meta = yaml.safe_load(m.group(1)) or {}
    return meta, raw[m.end():]


def render_markdown(text: str) -> str:
    return markdown.markdown(text, extensions=["extra", "sane_lists", "smarty"], output_format="html5")


def render_tool_guide(text: str) -> tuple[str, list[dict]]:
    """Render calculator guidance with stable H2 anchors for a compact on-page contents nav."""
    html = render_markdown(text)
    toc: list[dict] = []
    used: dict[str, int] = {}

    def anchor_heading(match: re.Match) -> str:
        heading_html = match.group(1)
        title = html_unescape(re.sub(r"<[^>]+>", "", heading_html)).strip()
        base = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "section"
        used[base] = used.get(base, 0) + 1
        ident = base if used[base] == 1 else f"{base}-{used[base]}"
        toc.append({"id": ident, "title": title})
        return f'<h2 id="{ident}">{heading_html}</h2>'

    html = re.sub(r"<h2>(.*?)</h2>", anchor_heading, html, flags=re.DOTALL)
    return html, toc


def extract_tool_faq(text: str) -> list[dict]:
    """Extract displayed FAQ questions and plain-text answers from a calculator guide."""
    match = re.search(
        r"^##\s+Frequently asked questions\s*$\n(.*?)(?=^##\s+|\Z)",
        text,
        flags=re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    if not match:
        return []
    section = match.group(1)
    parts = re.split(r"^###\s+", section, flags=re.MULTILINE)
    faq = []
    for part in parts[1:]:
        lines = part.strip().splitlines()
        if not lines:
            continue
        question = lines[0].strip()
        answer_md = "\n".join(lines[1:]).strip()
        if not question or not answer_md:
            continue
        answer_html = render_markdown(answer_md)
        answer = " ".join(html_unescape(re.sub(r"<[^>]+>", " ", answer_html)).split())
        if answer:
            faq.append({"question": question, "answer": answer})
    return faq[:10]


# --- charts: single-series inline SVG built only from verified figures ---------------------
CHART_W = 640
CHART_PLACEHOLDER = re.compile(r"<p>\s*\[chart:(\d+)\]\s*</p>|\[chart:(\d+)\]")


def _nice_max(v: float) -> float:
    if v <= 0:
        return 1.0
    mag = 10 ** math.floor(math.log10(v))
    for m in (1, 2, 2.5, 5, 10):
        if v <= m * mag:
            return m * mag
    return 10 * mag


def _fmt(v: float) -> str:
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.1f}"


def chart_svg(chart: dict, pillar: str) -> str:
    """Bar (horizontal) or line chart as inline SVG. One series in the pillar colour; text in ink
    tokens; hairline grid; value labelled selectively; a <title> per mark for hover."""
    items = chart.get("items") or []
    kind = chart.get("kind", "bar")
    unit = html_escape(chart.get("unit") or "")
    color = f"var(--{pillar})"
    if kind == "line":
        return _line_svg(items, color, unit)
    return _bar_svg(items, color, unit)


def _bar_svg(items: list[dict], color: str, unit: str) -> str:
    row, bar_h, label_w, pad = 34, 20, 170, 8
    vmax = _nice_max(max(float(i["value"]) for i in items))
    plot_w = CHART_W - label_w - 90
    h = row * len(items) + 12
    top = max(range(len(items)), key=lambda k: float(items[k]["value"]))
    out = [f'<svg class="chart-svg" viewBox="0 0 {CHART_W} {h}" width="100%" role="img" aria-hidden="true">']
    for i, it in enumerate(items):
        y = i * row + 6
        w = max(2.0, plot_w * float(it["value"]) / vmax)
        x0 = label_w
        label = html_escape(str(it["label"]))
        text = html_escape(str(it["text"]))
        out.append(f'<text x="{label_w - pad}" y="{y + bar_h / 2 + 4}" text-anchor="end" class="chart-label">{label}</text>')
        # square at the baseline, 4px rounded data-end
        path = f"M{x0},{y} h{w - 4:.1f} a4,4 0 0 1 4,4 v{bar_h - 8} a4,4 0 0 1 -4,4 H{x0} z"
        out.append(f'<path d="{path}" fill="{color}"><title>{label}: {text}</title></path>')
        cls = "chart-value" + (" chart-value-strong" if i == top else "")
        out.append(f'<text x="{x0 + w + pad}" y="{y + bar_h / 2 + 4}" class="{cls}">{text}</text>')
    out.append("</svg>")
    return "".join(out)


def _line_svg(items: list[dict], color: str, unit: str) -> str:
    w, h, left, right, top, bottom = CHART_W, 260, 56, 24, 18, 40
    vals = [float(i["value"]) for i in items]
    vmax = _nice_max(max(vals))
    vmin = 0.0 if min(vals) >= 0 else min(vals)
    n = len(items)
    px = lambda k: left + (w - left - right) * (k / max(1, n - 1))
    py = lambda v: top + (h - top - bottom) * (1 - (v - vmin) / (vmax - vmin or 1))
    out = [f'<svg class="chart-svg" viewBox="0 0 {w} {h}" width="100%" role="img" aria-hidden="true">']
    for g in range(5):  # hairline grid with clean ticks
        v = vmin + (vmax - vmin) * g / 4
        y = py(v)
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y:.1f}" y2="{y:.1f}" class="chart-grid"/>')
        out.append(f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" class="chart-tick">{_fmt(v)}</text>')
    pts = " ".join(f"{px(k):.1f},{py(v):.1f}" for k, v in enumerate(vals))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
    for k, it in enumerate(items):
        label = html_escape(str(it["label"]))
        text = html_escape(str(it["text"]))
        out.append(f'<circle cx="{px(k):.1f}" cy="{py(vals[k]):.1f}" r="4" fill="{color}" stroke="var(--surface)" stroke-width="2"><title>{label}: {text}</title></circle>')
        out.append(f'<text x="{px(k):.1f}" y="{h - 14}" text-anchor="middle" class="chart-tick">{label}</text>')
    last = items[-1]
    out.append(f'<text x="{px(n - 1) - 6:.1f}" y="{py(vals[-1]) - 10:.1f}" text-anchor="end" class="chart-value chart-value-strong">{html_escape(str(last["text"]))}</text>')
    if unit:
        out.append(f'<text x="{left - 8}" y="{top - 6}" text-anchor="end" class="chart-tick">{unit}</text>')
    out.append("</svg>")
    return "".join(out)


def chart_figure(chart: dict, pillar: str) -> str:
    """Figure with the SVG, a plain table for screen readers and print, caption and source."""
    title = html_escape(chart.get("title") or "")
    caption = html_escape(chart.get("caption") or "")
    src = html_escape(chart.get("source_url") or "")
    unit = html_escape(chart.get("unit") or "")
    rows = "".join(f"<tr><th scope=\"row\">{html_escape(str(i['label']))}</th><td>{html_escape(str(i['text']))}</td></tr>" for i in chart.get("items") or [])
    return (
        f'<figure class="chart chart-{html_escape(chart.get("kind", "bar"))}">'
        f'<figcaption class="chart-title">{title}{f" <span class=chart-unit>({unit})</span>" if unit else ""}</figcaption>'
        f'<div class="chart-scroll">{chart_svg(chart, pillar)}</div>'
        f'<table class="chart-table"><caption class="sr-only">{title}</caption><tbody>{rows}</tbody></table>'
        f'<p class="chart-note">{caption}{" " if caption else ""}<a href="{src}" rel="noopener">Source</a></p>'
        f"</figure>"
    )


def place_charts(body_html: str, charts: list[dict], pillar: str) -> str:
    """Replace [chart:N] placeholders with rendered charts; append any the writer did not place."""
    if not charts:
        return CHART_PLACEHOLDER.sub("", body_html)
    used: set[int] = set()

    def sub(m):
        n = int(m.group(1) or m.group(2))
        if 1 <= n <= len(charts) and n not in used:
            used.add(n)
            return chart_figure(charts[n - 1], pillar)
        return ""

    out = CHART_PLACEHOLDER.sub(sub, body_html)
    for n in range(1, len(charts) + 1):
        if n not in used:
            out += chart_figure(charts[n - 1], pillar)
    return out


def _as_date(v) -> date:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    if isinstance(v, str) and v:
        return datetime.fromisoformat(v[:19]).date()
    return date.today()


def article_from_file(path: Path, *, include_drafts: bool = False) -> Article | None:
    meta, body = parse_markdown_file(path)
    status = str(meta.get("publication_status") or ("draft" if meta.get("draft") else "published"))
    if not meta.get("title") or (not include_drafts and (meta.get("draft") or status != "published")):
        return None
    if meta.get("draft"):
        status = "draft"
    canonical_path = str(meta.get("canonical_path") or "")
    if canonical_path and not re.fullmatch(r"/(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+", canonical_path):
        raise ValueError(f"Invalid canonical path in {path}")
    if meta.get("series_id") and status == "published" and not meta.get("date"):
        raise ValueError(f"Set the actual publication date before publishing {path}")
    pillar = str(meta.get("pillar") or path.parent.name)
    if pillar not in PILLARS:
        return None
    sport_category = str(meta.get("sport_category") or "")
    if sport_category and sport_category not in SPORT_CATEGORY_BY_SLUG:
        raise ValueError(f"Unknown sport_category in {path}: {sport_category}")
    return Article(
        title=str(meta["title"]),
        slug=str(meta.get("slug") or path.stem),
        pillar=pillar,
        date=_as_date(meta.get("date") or meta.get("reviewed")),
        summary=str(meta.get("summary") or ""),
        body_html=render_markdown(body),
        tags=[str(t) for t in (meta.get("tags") or [])],
        sources=list(meta.get("sources") or []),
        figures=list(meta.get("figures") or []),
        email_cta=str(meta.get("email_cta") or ""),
        meta_description=str(meta.get("meta_description") or ""),
        charts=list(meta.get("charts") or []),
        pinned=bool(meta.get("pinned")),
        path=path,
        image_path="" if "automated-earnings" in (meta.get("tags") or []) else str(meta.get("image") or ""),
        image_alt="" if "automated-earnings" in (meta.get("tags") or []) else str(meta.get("image_alt") or ""),
        image_credit="" if "automated-earnings" in (meta.get("tags") or []) else str(meta.get("image_credit") or ""),
        image_source="" if "automated-earnings" in (meta.get("tags") or []) else str(meta.get("image_source") or ""),
        series_id=str(meta.get("series_id") or ""),
        series_order=int(meta.get("series_order") or 0),
        publication_status=status,
        research_review_pending=meta.get("editorial_review_status") == "pending",
        research_checked=_as_date(meta["research_checked"]) if meta.get("research_checked") else None,
        medicine_use=str(meta.get("medicine_use") or ""),
        medicine_conditions=list(meta.get("medicine_conditions") or []),
        medicine_index_name=str(meta.get("medicine_index_name") or ""),
        medicine_search_aliases=[str(alias) for alias in (meta.get("medicine_search_aliases") or [])],
        canonical_path=canonical_path,
        sport_category=sport_category,
        seo_title=str(meta.get("seo_title") or ""),
        reviewed=_as_date(meta["reviewed"]) if meta.get("reviewed") else None,
        related_tools=[str(t) for t in (meta.get("related_tools") or [])],
        tradingview_chart=dict(meta.get("tradingview_chart") or {}),
    )


def load_articles(content_dir: Path) -> list[Article]:
    arts: list[Article] = []
    for pillar in PILLARS:
        d = content_dir / pillar
        if not d.exists():
            continue
        for p in sorted(d.glob("*.md")):
            a = article_from_file(p)
            if a:
                arts.append(a)
    arts.sort(key=lambda a: (a.date, a.slug), reverse=True)
    return arts


def load_merged_redirects(content_dir: Path) -> list[tuple[str, str]]:
    """Old URLs of articles folded into another article, with their targets.

    A duplicate is retired with ``publication_status: merged`` and
    ``merged_into: /target/``. It drops out of every listing and the sitemap,
    and its old URL becomes a noindex + canonical redirect to the survivor.
    """
    redirects: list[tuple[str, str]] = []
    for pillar in PILLARS:
        d = content_dir / pillar
        if not d.exists():
            continue
        for p in sorted(d.glob("*.md")):
            meta, _ = parse_markdown_file(p)
            if str(meta.get("publication_status") or "") != "merged":
                continue
            target = str(meta.get("merged_into") or "")
            if not re.fullmatch(r"/(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+", target):
                raise ValueError(f"Merged article needs a valid merged_into path: {p}")
            old = sport_article_url(
                str(meta.get("pillar") or pillar), str(meta.get("slug") or p.stem),
                str(meta.get("canonical_path") or ""), str(meta.get("sport_category") or ""),
            )
            if old == target:
                raise ValueError(f"Merged article cannot redirect to itself: {p}")
            redirects.append((old, target))
    return redirects


def select_sport_articles(articles: list[Article]) -> list[Article]:
    """Collect sports-finance coverage without moving established canonical URLs.

    General sports or exercise tags alone are deliberately not sufficient.
    """
    return sorted(
        (a for a in articles if a.sport_section),
        key=lambda a: (a.date, a.slug), reverse=True,
    )


def load_pages(content_dir: Path) -> list[Page]:
    pages: list[Page] = []
    d = content_dir / "pages"
    if not d.exists():
        return pages
    for p in sorted(d.glob("*.md")):
        meta, body = parse_markdown_file(p)
        canonical_path = str(meta.get("canonical_path") or f"/{p.stem}/")
        if not re.fullmatch(r"/(?:[a-z0-9]+(?:-[a-z0-9]+)*/)+", canonical_path):
            raise ValueError(f"Invalid page canonical path: {p}")
        page = Page(
            title=str(meta.get("title") or p.stem.title()),
            slug=p.stem,
            body_html=render_markdown(body),
            canonical_path=canonical_path,
            meta_description=str(meta.get("meta_description") or ""),
            seo_title=str(meta.get("seo_title") or ""),
            sources_checked=_as_date(meta["sources_checked"]) if meta.get("sources_checked") else None,
            hero_image_url=str(meta.get("hero_image_url") or ""),
            hero_image_alt=str(meta.get("hero_image_alt") or ""),
            hero_image_credit=str(meta.get("hero_image_credit") or ""),
            hero_image_source=str(meta.get("hero_image_source") or ""),
        )
        if page.is_claims_page and meta.get("require_pinned_hero"):
            asset = Path(__file__).parent / page.hero_image_url.lstrip("/")
            if not (page.hero_image_url.startswith("/static/") and asset.is_file()
                    and page.hero_image_alt and page.hero_image_credit and page.hero_image_source):
                raise ValueError(f"Missing pinned hero or photo credit: {p}")
        pages.append(page)
    return pages


def load_tools(content_dir: Path) -> list[dict]:
    """Load the scalable calculator catalogue from content/tools.yml."""
    path = content_dir / "tools.yml"
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    items = []
    seen = set()
    for raw in data.get("tools") or []:
        tool = dict(raw)
        slug = str(tool.get("slug") or "").strip()
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid tool slug: {slug!r}")
        if slug in seen:
            raise ValueError(f"Duplicate tool slug: {slug}")
        seen.add(slug)
        if not tool.get("title") or not tool.get("formula"):
            raise ValueError(f"Tool {slug} needs title and formula")
        tool["slug"] = slug
        tool["url"] = f"/{slug}/"
        guide_path = content_dir / "tool-guides" / f"{slug}.md"
        if guide_path.is_file():
            tool["guide"] = guide_path.read_text(encoding="utf-8")
        tool["guide_html"], tool["guide_toc"] = render_tool_guide(str(tool.get("guide") or ""))
        tool["faq"] = extract_tool_faq(str(tool.get("guide") or ""))
        tool["fields"] = list(tool.get("fields") or [])
        help_map = TOOL_FIELD_HELP.get(slug, {})
        for field in tool["fields"]:
            if not field.get("help") and field.get("id") in help_map:
                field["help"] = help_map[field["id"]]
        tool["results"] = list(tool.get("results") or [])
        tool["sources"] = list(tool.get("sources") or [])
        tool["primary_result"] = TOOL_PRIMARY_RESULTS.get(slug, (tool["results"][0]["id"] if tool["results"] else ""))
        if not tool.get("result_note"):
            tool["result_note"] = TOOL_CATEGORY_RESULT_NOTES.get(str(tool.get("category") or ""), "Planning estimate only. Read the methodology and limitations below.")
        source_section = str(tool.get("guide") or "").split("### Useful sources", 1)
        if len(source_section) == 2:
            seen_urls = {str(source.get("url") or "") for source in tool["sources"]}
            for title, url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", source_section[1]):
                if url not in seen_urls:
                    tool["sources"].append({"title": title.strip(), "url": url.strip()})
                    seen_urls.add(url)
        items.append(tool)
    return items


def tool_catalogue(content_dir: Path, tools: list[dict]) -> dict[str, dict]:
    """All linkable tools, including the two bespoke legacy calculator pages."""
    items = {tool["slug"]: tool for tool in tools}
    if (content_dir / "compound-calculator-guide.md").is_file():
        items["compound-interest-calculator"] = {
            "slug": "compound-interest-calculator",
            "title": "Compound Interest Calculator Ireland",
            "url": "/compound-interest-calculator/",
            "category": "Pensions & Investing",
            "summary": "Model contributions, growth, inflation, fees and long-term savings scenarios.",
        }
    if (content_dir / "bmi-guide.md").is_file():
        items["bmi-calculator"] = {
            "slug": "bmi-calculator",
            "title": "BMI Calculator Ireland",
            "url": "/bmi-calculator/",
            "category": "Health",
            "summary": "Calculate adult BMI, explore waist-to-height ratio and put the result in context.",
        }
    return items


def linked_articles(tool_slug: str, articles: list[Article], n: int = 4) -> list[Article]:
    """Articles that explicitly nominate this tool, prioritising the primary tool relationship."""
    matches = [a for a in articles if tool_slug in a.related_tools]
    matches.sort(
        key=lambda a: (
            1 if a.related_tools and a.related_tools[0] == tool_slug else 0,
            a.date,
            a.slug,
        ),
        reverse=True,
    )
    return matches[:n]


def insert_article_tool_cta(body: str, tool: dict, env: Environment, pillar: str) -> str:
    """Insert one contextual tool CTA into an article without requiring manual HTML.

    Writers can place it precisely with a standalone [tool-cta] paragraph. Otherwise
    it is inserted near the middle of the prose at a paragraph boundary. The full
    related-tools module still appears after the article.
    """
    if not body or not tool:
        return body
    banner = env.get_template("_article_tool_banner.html").render(tool=tool, pillar=pillar)
    placeholder = re.compile(r"<p>\s*\[tool-cta\]\s*</p>", re.IGNORECASE)
    if placeholder.search(body):
        return placeholder.sub(banner, body, count=1)

    paragraph_ends = [m.end() for m in re.finditer(r"</p>", body, re.IGNORECASE)]
    if len(paragraph_ends) < 4:
        return body + banner

    target = len(body) * 0.46
    candidates = [pos for pos in paragraph_ends if len(body) * 0.30 <= pos <= len(body) * 0.68]
    insert_at = min(candidates or paragraph_ends, key=lambda pos: abs(pos - target))
    return body[:insert_at] + banner + body[insert_at:]


def long_date(d: date) -> str:
    """'3 September 2026' without relying on strftime('%-d'), which Windows rejects."""
    return f"{d.day} {d.strftime('%B %Y')}"


def is_news_article(a: Article) -> bool:
    return "news" in a.tags or a.url.startswith("/news/")


def discover_image_paths(a: Article) -> list[str]:
    if not a.image or a.image.startswith(("https://", "http://")):
        # Approved remote editorial photographs use the original URL, not
        # locally generated Google Discover derivatives.
        return []
    # The bespoke Budget 2027 cover is already an optimised local WebP. The
    # GitHub Pages runner's Pillow/libwebp build cannot decode this particular
    # WebP for derivative generation, so serve the original image directly.
    if a.slug == "budget-2027-what-to-watch" and a.image.endswith(".webp"):
        return []
    return [f"/static/discover/{a.slug}-{ratio}.webp" for ratio in ("1x1", "4x3", "16x9")]


def discover_image_urls(a: Article, site_url: str) -> list[str]:
    base = site_url.rstrip("/")
    return [base + path for path in discover_image_paths(a)]


def generate_discover_images(a: Article, output_dir: Path) -> None:
    if not a.image or not discover_image_paths(a):
        return
    source = HERE / a.image.lstrip("/")

    # SVGs cannot be rasterised by Pillow. Keep their pre-existing behaviour.
    if source.suffix.lower() == ".svg":
        return

    target_dir = output_dir / "static" / "discover"
    target_dir.mkdir(parents=True, exist_ok=True)

    # Discover derivatives are expensive to encode (three WebP crops per
    # article). Use the original image bytes plus a versioned conversion
    # recipe; any new photograph regenerates all three sizes automatically.
    raw_cache = os.environ.get("COMPOUND_ARTICLE_CACHE_DIR", "").strip()
    cached = None
    if raw_cache:
        # Only invalidate the cached derivative for the approved Claude logo;
        # all other documentary photographs retain their verified image cache.
        recipe = (b"discover-webp-v2-claude-logo-lossless"
                  if a.slug == "anthropic-ipo-2026-prospectus-numbers-valuation"
                  else b"discover-webp-v1-88-6")
        digest = hashlib.sha256(source.read_bytes() + recipe).hexdigest()
        cached = Path(raw_cache).resolve() / "discover" / digest[:2] / digest
        names = [f"{a.slug}-{ratio}.webp" for ratio in DISCOVER_IMAGE_SIZES]
        if all((cached / name).is_file() and (cached / name).stat().st_size > 0
               for name in names):
            for name in names:
                shutil.copyfile(cached / name, target_dir / name)
            return

    with Image.open(source) as image:
        rgb = ImageOps.exif_transpose(image).convert("RGB")
        for ratio, size in DISCOVER_IMAGE_SIZES.items():
            rendered = ImageOps.fit(rgb, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
            name = f"{a.slug}-{ratio}.webp"
            destination = target_dir / name
            rendered.save(destination, "WEBP", quality=88, method=6)
            # This approved Anthropic wordmark has large flat areas: lossy WebP can
            # compress it below the mandatory 20 kB social-asset QA threshold.
            # Preserve authentic logo pixels using lossless encoding, not a
            # generic substitute or a weaker verification threshold.
            if (a.slug == "anthropic-ipo-2026-prospectus-numbers-valuation"
                    and ratio == "16x9" and destination.stat().st_size <= 20_000):
                rendered.save(destination, "WEBP", lossless=True, method=6)
            if cached is not None:
                cached.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(destination, cached / name)


def site_identity_jsonld(site_url: str) -> str:
    base = site_url.rstrip("/")
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{base}/#organization",
                "name": "Compound",
                "alternateName": "Compound.ie",
                "url": f"{base}/",
                "logo": {"@type": "ImageObject", "url": f"{base}/static/favicon.svg"},
                "email": "mailto:david@compound.ie",
            },
            {
                "@type": "WebSite",
                "@id": f"{base}/#website",
                "url": f"{base}/",
                "name": "Compound",
                "alternateName": "Compound.ie",
                "publisher": {"@id": f"{base}/#organization"},
                "inLanguage": "en-IE",
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False)


def article_jsonld(a: Article, site_url: str) -> str:
    """schema.org Article/NewsArticle markup for search engines."""
    base = site_url.rstrip("/")
    data = {
        "@context": "https://schema.org",
        "@type": "NewsArticle" if is_news_article(a) else "Article",
        "headline": a.title,
        "description": a.description,
        "datePublished": a.date.isoformat(),
        "dateModified": (a.research_checked or a.reviewed or a.date).isoformat(),
        "author": ({"@type": "Organization", "name": "Compound Research", "url": f"{base}/about/"}
                   if a.research_review_pending else {"@type": "Organization", "name": "Compound Earnings", "url": f"{base}/wealth/earnings/"}
                   if "automated-earnings" in a.tags else
                   {"@type": "Person", "name": "David", "url": f"{base}/about/"}),
        "publisher": {"@id": f"{base}/#organization"},
        "mainEntityOfPage": {"@type": "WebPage", "@id": f"{base}{a.url}"},
        "image": (discover_image_urls(a, base) or
                  ([a.image] if a.image.startswith("https://") else [])) if a.image else None,
        "articleSection": (
            f"News / {PILLAR_LABELS.get(a.pillar, a.pillar)}"
            if is_news_article(a)
            else PILLAR_LABELS.get(a.pillar, a.pillar)
        ),
        "keywords": ", ".join(a.tags),
        "citation": [s.get("url") for s in a.sources if s.get("url")],
        "inLanguage": "en-IE",
    }
    if a.publication_status != "published":
        data.pop("datePublished", None)
        data["creativeWorkStatus"] = "Draft"
    if a.series_id:
        data["isPartOf"] = {"@type": "CreativeWorkSeries", "name": "Live to 100"}
    return json.dumps(data, ensure_ascii=False)


def article_breadcrumb_jsonld(a: Article, site_url: str) -> str:
    base = site_url.rstrip("/")
    items = [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{base}/"},
    ]
    if a.series_id == "live-to-100":
        items.append({
            "@type": "ListItem",
            "position": 2,
            "name": "Live to 100",
            "item": f"{base}/live-to-100/",
        })
        if a.series_order > 1:
            items.append({
                "@type": "ListItem",
                "position": 3,
                "name": a.title,
                "item": f"{base}{a.url}",
            })
        return json.dumps({
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": items,
        }, ensure_ascii=False)
    if "ceo-profile" in a.tags:
        items.append({"@type": "ListItem", "position": 2, "name": "Stocks", "item": f"{base}/stocks/"})
        items.append({"@type": "ListItem", "position": 3, "name": "CEO Profiles",
                      "item": f"{base}{CEO_PROFILES_URL}"})
    elif a.sport_section:
        items.append({"@type": "ListItem", "position": 2, "name": "Sport", "item": f"{base}/sport/"})
        items.append({"@type": "ListItem", "position": 3, "name": a.sport_section_label,
                      "item": f"{base}/sport/{a.sport_section}/"})
    elif "automated-earnings" in a.tags:
        items.append({"@type": "ListItem", "position": 2, "name": "Earnings", "item": f"{base}/wealth/earnings/"})
    elif is_news_article(a):
        items.append({"@type": "ListItem", "position": 2, "name": "News", "item": f"{base}/news/"})
    else:
        items.append({
            "@type": "ListItem",
            "position": 2,
            "name": PILLAR_LABELS.get(a.pillar, a.pillar.title()),
            "item": f"{base}/{a.public_pillar_slug}/",
        })
        parent = (
            ("Common Medicines", MEDICINES_HUB_URL)
            if a.url.startswith(MEDICINES_HUB_URL)
            else COURSE_PARENTS.get(a.slug)
        )
        if parent:
            items.append({
                "@type": "ListItem",
                "position": 3,
                "name": parent[0],
                "item": base + parent[1],
            })
    items.append({
        "@type": "ListItem",
        "position": len(items) + 1,
        "name": a.title,
        "item": f"{base}{a.url}",
    })
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }, ensure_ascii=False)


def article_template(article: Article) -> str:
    return "series_article.html" if article.series_id == "live-to-100" else "article.html"


def series_context(article: Article, content_dir: Path) -> dict:
    """Series identity is independent of pillars. Only published articles receive links."""
    if not article.series_id:
        return {}
    if not re.fullmatch(r"[a-z0-9-]+", article.series_id):
        raise ValueError("Invalid series identifier")
    path = content_dir / "series" / f"{article.series_id}.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    published = {(a.series_id, a.series_order): a for a in load_articles(content_dir)}
    parts = []
    for part in data["parts"]:
        item = dict(part)
        item["current"] = int(item["order"]) == article.series_order
        live_article = published.get((article.series_id, int(item["order"])))
        item["url"] = live_article.url if live_article and item.get("status") == "published" else ""
        parts.append(item)
    return {"id": data["id"], "title": data["title"], "parts": parts}


def article_context(env: Environment, settings: Settings, article: Article, preview: bool,
                    earnings_ticker: str = "", earnings_company_name: str = "") -> dict:
    body = article.body_with_charts
    if "automated-earnings" in article.tags and article.path is not None:
        # Use SEC-verified dashboard metadata for new reports; older reports
        # can show only values already published in their SEC-backed table.
        # No fabricated quarters, images or client-side financial-data APIs.
        from compound.site.earnings_visuals import (
            from_existing_markdown, render_earnings_dashboard,
        )
        earnings_meta, earnings_markdown = parse_markdown_file(article.path)
        snapshot = earnings_meta.get("earnings_snapshot")
        if not snapshot:
            snapshot = from_existing_markdown(earnings_markdown, earnings_meta)
        from compound.site.tradingview import render_tradingview_panel
        # Market-price charts are separate from SEC financial charts.
        price_panel = render_tradingview_panel(earnings_ticker, earnings_company_name, "compact")
        if snapshot:
            body = render_earnings_dashboard(snapshot) + "\n" + price_panel + "\n" + body
        elif price_panel:
            body = price_panel + "\n" + body
    if article.url.startswith(MEDICINES_HUB_URL):
        from compound.site.medicine_trends import load_trends, medicine_block
        trends = load_trends(settings.content_dir)
        block = medicine_block(article.slug, article.medicine_index_name or article.title, trends) if trends else ""
        if block:
            marker = re.search(r"<h2 id=\"paying-for-it-in-ireland\"", body) or re.search(r"<h2 ", body)
            body = body[:marker.start()] + block + body[marker.start():] if marker else body + block
    series = series_context(article, settings.content_dir)
    if article.series_id == "live-to-100":
        for block in ("figures", "horizon", "timeline"):
            fragment = env.get_template(f"_live100_{block}.html").render()
            body = body.replace(f"<p>[live100:{block}]</p>", fragment)
    # Google retired FAQ rich results in May 2026. Keep visible FAQs, but strip
    # embedded FAQPage JSON-LD so future content doesn't accumulate obsolete markup.
    body = FAQ_SCHEMA_BLOCK.sub("", body)
    toc = [{"id": ident, "title": html_unescape(re.sub(r"<[^>]+>", "", heading))}
           for ident, heading in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.DOTALL)]
    images = discover_image_urls(article, settings.site_base_url)
    return dict(
        article=article,
        # Editorial review status controls attribution, not advertising eligibility.
        ads_allowed=True,
        medicines_hub_url=MEDICINES_HUB_URL if article.url.startswith(MEDICINES_HUB_URL) else "",
        preview=preview,
        series=series,
        article_body=body,
        article_toc=toc,
        title=article.seo_title or article.title,
        article_jsonld=article_jsonld(article, settings.site_base_url),
        breadcrumb_jsonld=article_breadcrumb_jsonld(article, settings.site_base_url),
        discover_images=images,
        social_image=(images[-1] if images else
                      (article.image if article.image.startswith("https://") else
                       (settings.site_base_url.rstrip("/") + article.image if article.image else ""))),
    )


def load_site_config(content_dir: Path) -> dict:
    """content/site.yml: committed, non-secret site settings (ads). Missing file = defaults."""
    f = content_dir / "site.yml"
    data = {}
    if f.exists():
        data = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    ads = data.get("adsense") or {}
    analytics = data.get("analytics") or {}
    slots = ads.get("slots") or {}
    return {
        "adsense": {
            "enabled": ads.get("enabled", True) is True,
            "club_ad_free": ads.get("club_ad_free", False) is True,
            "client": str(ads.get("client") or "").strip(),
            "slots": {k: str(slots.get(k) or "").strip() for k in ("article_top", "article_bottom", "earnings_mid", "feed", "stock_mid", "stock_lower", "wmm_receipt", "wmm_spending", "wmm_budget")},
        },
        "analytics": {"measurement_id": str(analytics.get("measurement_id") or "").strip()},
        "email_form_action": str(data.get("email_form_action") or "").strip(),
    }


def _env(settings: Settings) -> Environment:
    env = Environment(loader=FileSystemLoader(str(HERE / "templates")), autoescape=select_autoescape(["html"]))
    env.filters["long_date"] = long_date
    env.filters["eur"] = funding_eur
    env.globals.setdefault("people_pay_slugs", set())
    env.filters["usd"] = people_usd
    env.filters["usd_m"] = people_usd_m
    env.filters["shares"] = people_shares
    env.filters["pct"] = people_pct
    env.filters["fy_label"] = people_fy_label
    site_cfg = load_site_config(settings.content_dir)
    audit_mode = os.environ.get("COMPOUND_AUDIT_MODE", "").lower() in {"1", "true", "yes"}
    adsense_cfg = site_cfg["adsense"]
    if audit_mode or not adsense_cfg["enabled"]:
        # Suppress the loader and every manual slot in rendering only. The saved
        # publisher ID remains available to the ads.txt generator.
        adsense_cfg = {"enabled": False, "club_ad_free": False, "client": "", "slots": {k: "" for k in adsense_cfg["slots"]}}
    env.globals.update(adsense=adsense_cfg)
    env.globals.update(analytics=site_cfg["analytics"])
    env.globals.update(
        site_url=settings.site_base_url,
        site_identity_jsonld=site_identity_jsonld(settings.site_base_url),
        email_form_action=site_cfg["email_form_action"] or settings.email_form_action,
        pillars=PILLARS,
        pillar_labels=PILLAR_LABELS,
        pillar_public_slugs=PILLAR_PUBLIC_SLUGS,
        pillar_blurbs=PILLAR_BLURBS,
        year=date.today().year,
        today_ireland=datetime.now(ZoneInfo("Europe/Dublin")).date().isoformat(),
    )
    return env


def _write(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def _redirect_html(target: str, site_base_url: str = "") -> str:
    safe_target = html_escape(target, quote=True)
    canonical_target = (
        f"{site_base_url.rstrip('/')}{target}"
        if site_base_url and target.startswith("/")
        else target
    )
    safe_canonical = html_escape(canonical_target, quote=True)
    return (
        "<!doctype html><html><head><meta charset=\"utf-8\">"
        "<meta name=\"robots\" content=\"noindex,follow\">"
        f"<link rel=\"canonical\" href=\"{safe_canonical}\">"
        f"<meta http-equiv=\"refresh\" content=\"0; url={safe_target}\">"
        f"<script>location.replace({json.dumps(target)})</script>"
        "</head><body>"
        f"<p>This page has moved to <a href=\"{safe_target}\">{safe_target}</a>.</p>"
        "</body></html>"
    )


def related(article: Article, all_articles: list[Article], n: int = 3) -> list[Article]:
    """Choose related stories using specific topic tags and shared calculator intent."""
    generic_tags = {"news", "ireland", "wealth", "health", "happiness", "sport"}
    tags = set(article.tags) - generic_tags
    tools = set(article.related_tools)
    scored = []
    for a in all_articles:
        if a.slug == article.slug and a.pillar == article.pillar:
            continue

        candidate_tags = set(a.tags) - generic_tags
        shared_tags = len(tags & candidate_tags)
        shared_tools = len(tools & set(a.related_tools))
        relevance = shared_tags * 2 + shared_tools * 4
        if not relevance:
            continue

        same_pillar_bonus = 1 if a.pillar == article.pillar else 0
        scored.append((relevance + same_pillar_bonus, a.date, a))

    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    selected = [a for _, _, a in scored[:n]]

    # Sparse or genuinely standalone topics still get navigation, but only as a
    # fallback after all real topical matches have been exhausted.
    if len(selected) < n:
        selected_slugs = {a.slug for a in selected}
        fallback = [
            a for a in all_articles
            if a.pillar == article.pillar
            and a.slug != article.slug
            and a.slug not in selected_slugs
        ]
        fallback.sort(key=lambda a: (is_news_article(a), -a.date.toordinal(), a.slug))
        selected.extend(fallback[: n - len(selected)])

    return selected


def select_latest_finance_articles(articles: list, limit: int = 4) -> list:
    """Display the newest Wealth articles, regardless of their publishing workflow.

    Include Wealth and company research; exclude news-tagged and archived quarterly pages.
    The incoming collection contains published articles loaded for the live site.
    """
    eligible = (
        article for article in articles
        if article.pillar == "wealth" and "automated-earnings" not in article.tags and "news" not in article.tags
    )
    return sorted(eligible, key=lambda article: (article.date, article.slug), reverse=True)[:limit]


def build_site(settings: Settings) -> dict:
    """Render the whole site. Returns a small stats dict. Preview pages are left untouched."""
    env = _env(settings)
    out = settings.public_dir
    all_articles = load_articles(settings.content_dir)
    legacy_earnings_articles = [a for a in all_articles if "automated-earnings" in a.tags]
    # Consolidated company profiles supersede individual quarterly article URLs.
    articles = [a for a in all_articles if "automated-earnings" not in a.tags]
    pages = load_pages(settings.content_dir)
    conditions = load_conditions(settings.content_dir, {article.url for article in articles})
    conditions_url = CONDITIONS_URL if conditions else ""
    prize_money = load_prize_money(settings.content_dir, {article.url for article in articles})
    funding = load_funding(settings.content_dir)
    peptides = load_peptides(settings.content_dir, {a.url: a for a in articles if a.publication_status == "published"})
    tools = load_tools(settings.content_dir)
    tools_by_slug = tool_catalogue(settings.content_dir, tools)
    # A source-backed snapshot; never manufacture programme-level allocations.
    spending_path = settings.content_dir / "public-spending-2026.json"
    if not spending_path.is_file():
        # Test fixture content trees omit site-wide data: use the checked-in snapshot.
        spending_path = Path(__file__).resolve().parents[2] / "content" / "public-spending-2026.json"
    spending = json.loads(spending_path.read_text(encoding="utf-8"))
    if spending.get("year") != 2026 or not spending.get("categories"):
        raise ValueError("Where's My Money spending snapshot is missing or invalid")
    if abs(sum(float(c["billion"]) for c in spending["categories"]) - float(spending["total_billion"])) > 0.051:
        raise ValueError("Where's My Money spending categories do not reconcile")
    spending_pages_path = settings.content_dir / "public-spending-sector-pages.json"
    if not spending_pages_path.is_file():
        # Some existing tests construct an isolated temporary content directory.
        spending_pages_path = Path(__file__).resolve().parents[2] / "content" / "public-spending-sector-pages.json"
    spending = prepare_spending_explorer(
        spending, json.loads(spending_pages_path.read_text(encoding="utf-8"))
    )
    programme_path = settings.content_dir / "public-spending-programmes-2026.json"
    if not programme_path.is_file():
        # Publishing tests use temporary article-only content trees.
        programme_path = Path(__file__).resolve().parents[2] / "content" / "public-spending-programmes-2026.json"
    spending = prepare_programmes(
        spending, json.loads(programme_path.read_text(encoding="utf-8"))
    )
    vote_path = settings.content_dir / "public-spending-votes-2026.json"
    if not vote_path.is_file():
        # Older publishing tests assemble isolated temporary content fixtures.
        vote_path = Path(__file__).resolve().parents[2] / "content" / "public-spending-votes-2026.json"
    spending = prepare_votes(
        spending, json.loads(vote_path.read_text(encoding="utf-8"))
    )
    vote30_path = settings.content_dir / "public-spending-vote30-subheads-2026.json"
    if not vote30_path.is_file():
        vote30_path = Path(__file__).resolve().parents[2] / "content" / "public-spending-vote30-subheads-2026.json"
    spending = prepare_vote30_subheads(spending, json.loads(vote30_path.read_text(encoding="utf-8")))
    for article in articles:
        if len(article.related_tools) > 4:
            raise ValueError(f"Keep related_tools to four or fewer on {article.slug}")
        if tools_by_slug:
            unknown = [slug for slug in article.related_tools if slug not in tools_by_slug]
            if unknown:
                raise ValueError(f"Unknown related_tools on {article.slug}: {unknown}")
    reserved = {"/finance/", "/", "/search/", "/tools/", "/news/", "/pia/", "/pia/providers/", "/wealth/earnings/", "/stocks/", "/companies/", "/compound-interest-calculator/", "/bmi-calculator/", "/wheres-my-money/"}
    reserved.add("/wheres-my-money/spending/")
    reserved.add("/wheres-my-money/spending/programmes/")
    reserved.add("/wheres-my-money/spending/votes/")
    reserved.add(spending["vote30_account"]["url"])
    reserved.update(item["url"] for item in spending["vote30_account"]["subheads"])
    reserved.update(vote["url"] for vote in spending["vote_details"])
    reserved.update(category["url"] for category in spending["categories"])
    reserved.update(programme["url"] for programme in spending["programmes"])
    reserved.update(tool["url"] for tool in tools)
    reserved.update(f"/{p}/" for p in PILLARS)
    sport_routes = {f'/sport/{category["slug"]}/' for category in SPORT_CATEGORIES}
    if sport_routes.intersection(reserved | {pg.url for pg in pages}):
        raise ValueError("Sport category route conflicts with an existing page")
    reserved.update(sport_routes)
    if prize_money:
        prize_urls = {PRIZE_MONEY_URL, *(s["url"] for s in prize_money["sports"]), *(e["url"] for e in prize_money["events"])}
        if conflict := prize_urls.intersection(reserved):
            raise ValueError(f"Prize money routes conflict with existing pages: {sorted(conflict)}")
        reserved.update(prize_urls)
    if funding:
        funding_urls = {FUNDING_URL, FUNDING_EU_URL, FUNDING_RI_URL, *(i["url"] for i in funding["institution_pages"]), *(x["url"] for x in funding["eu_projects"].values()), *(x["url"] for x in funding["ri_awards"].values())}
        if conflict := funding_urls.intersection(reserved | {pg.url for pg in pages}):
            raise ValueError(f"Funding routes conflict with existing pages: {sorted(conflict)}")
        reserved.update(funding_urls)
    reserved.add(MEDICINES_HUB_URL)
    reserved.update(pg.url for pg in pages)
    if conditions:
        condition_urls = {CONDITIONS_URL, *(entry["url"] for entry in conditions["featured"])}
        if conflict := reserved.intersection(condition_urls):
            raise ValueError(f"Condition routes conflict with existing pages: {sorted(conflict)}")
        reserved.update(condition_urls)
    if peptides:
        if PEPTIDES_URL in reserved:
            raise ValueError("Peptides hub route conflicts with an existing page")
        reserved.add(PEPTIDES_URL)
    if len({pg.url for pg in pages}) != len(pages):
        raise ValueError("Duplicate static page canonical routes")
    if CEO_PROFILES_URL in reserved:
        raise ValueError(f"CEO profile directory conflicts with another page: {CEO_PROFILES_URL}")
    seen_urls = reserved | {CEO_PROFILES_URL}
    ceo_profiles = []
    for article in articles:
        is_ceo_profile = "ceo-profile" in article.tags
        if is_ceo_profile:
            if article.pillar != "wealth" or article.url != f"{CEO_PROFILES_URL}{article.slug}/":
                raise ValueError(f"Invalid CEO profile route: {article.url}")
            ceo_profiles.append(article)
        is_reserved_stock_route = article.url.startswith("/stocks/") and not is_ceo_profile
        if (article.url in seen_urls or is_reserved_stock_route
                or article.url.startswith(("/preview/", "/static/", "/tag/", "/companies/"))):
            raise ValueError(f"Article route conflicts with another page: {article.url}")
        seen_urls.add(article.url)
    image_owners = {}
    for article in articles:
        is_news = "news" in article.tags or article.url.startswith("/news/")
        if is_news and not article.image_path:
            raise ValueError(f"Published News article needs an image: {article.slug}")
        if not article.image_path:
            # New editorial company/stock research must not silently acquire
            # unrelated stock photography from an automated fallback.
            is_stock_story = bool({"stocks", "company-research", "stock-analysis"} & set(article.tags))
            if is_stock_story and "automated-earnings" not in article.tags and article.date >= date(2026, 10, 11):
                raise ValueError(f"Editorial stock article needs a relevant cover image: {article.slug}")
            continue  # Other evergreen articles may render without a generic cover.
        if not article.image_alt:
            raise ValueError(f"Add cover alt text for {article.slug}")
        if article.image in image_owners:
            raise ValueError(f"Cover image reused by {article.slug} and {image_owners[article.image]}")
        image_owners[article.image] = article.slug
        # Use local owned assets by default. A clearly credited Commons-hosted
        # CC0 source is also permitted for editorial stock photos.
        if article.image.startswith("https://upload.wikimedia.org/wikipedia/commons/"):
            if not article.image_source.startswith("https://commons.wikimedia.org/wiki/File"):
                raise ValueError(f"Credit the Wikimedia Commons file page: {article.slug}")
        elif not article.image.startswith("/static/images/") or not (HERE / article.image.lstrip("/")).is_file():
            raise ValueError(f"Missing local cover image for {article.slug}")

    # Fingerprinted article cache; non-article pages and discovery files are always regenerated.
    article_cache = ArticleRenderCache.from_environment(
        site_root=HERE, content_dir=settings.content_dir,
        site_base_url=settings.site_base_url,
        email_form_action=settings.email_form_action,
    )

    # Wipe rendered output except previews (they belong to the pending queue, not the content dir).
    if out.exists():
        for child in out.iterdir():
            if child.name == "preview":
                continue
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(HERE / "static", out / "static", dirs_exist_ok=True)
    known_urls = {a.url for a in all_articles}
    for old_url, target in load_merged_redirects(settings.content_dir):
        if target not in known_urls:
            raise ValueError(f"merged_into target is not a published article: {target}")
        _write(out / old_url.strip("/") / "index.html", _redirect_html(target, settings.site_base_url))
    # Condition guides retired into another guide (``merged:`` in health-conditions.yml).
    conditions_yml = settings.content_dir / "health-conditions.yml"
    if conditions_yml.is_file():
        merged_guides = (yaml.safe_load(conditions_yml.read_text(encoding="utf-8")) or {}).get("merged") or {}
        for old_slug, new_slug in merged_guides.items():
            _write(out / "health" / "conditions" / old_slug / "index.html",
                   _redirect_html(f"{CONDITIONS_URL}{new_slug}/", settings.site_base_url))
    for article in articles:
        generate_discover_images(article, out)

    news_articles = [a for a in articles if "news" in a.tags or a.url.startswith("/news/")]
    news_articles.sort(key=lambda a: (a.date, a.slug), reverse=True)
    by_pillar = {p: [a for a in articles if a.pillar == p and a not in news_articles] for p in PILLARS}
    columns = {}
    for p in PILLARS:
        arts = by_pillar[p]
        pinned = next((a for a in arts if a.pinned), None)
        feed = [a for a in arts if a is not pinned]
        columns[p] = {"pinned": pinned, "feed": feed[:8]}

    # Homepage authority is concentrated on up to four SEO-priority evergreen pages per pillar.
    # Pillar pages still receive the complete evergreen archive.
    home_by_pillar = {}
    for p in PILLARS:
        available = {a.slug: a for a in by_pillar[p]}
        selected = [available[slug] for slug in HOME_SEO_PRIORITY.get(p, []) if slug in available]
        if len(selected) < 4:
            selected_slugs = {a.slug for a in selected}
            selected.extend(a for a in by_pillar[p] if a.slug not in selected_slugs)
        home_by_pillar[p] = selected[:4]

    # Interleave the selected pages so template filtering preserves the curated order in each column.
    home_articles = []
    for i in range(max((len(items) for items in home_by_pillar.values()), default=0)):
        for p in PILLARS:
            if i < len(home_by_pillar[p]):
                home_articles.append(home_by_pillar[p][i])
    preferred_home_tools = [
        "compound-interest-calculator",
        "pia-calculator",
        "mortgage-overpayment-calculator",
        "savings-goal-calculator",
        "take-home-pay-calculator",
    ]
    home_tools = [tools_by_slug[s] for s in preferred_home_tools if s in tools_by_slug]
    _write(out / "index.html", env.get_template("home.html").render(
        columns=columns, articles=articles, home_articles=home_articles,
        home_finance_articles=select_latest_finance_articles(articles), home_tools=home_tools, title="Compound"))
    _write(out / "wheres-my-money" / "index.html",
           env.get_template("wheres_my_money.html").render(
               title="Where's My Money? Irish Tax Receipt", pillar="wealth",
               wmm_page=True, spending=spending))
    spending_hub_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Irish Government Spending 2026–2027 by Sector",
        "url": settings.site_base_url + "/wheres-my-money/spending/",
        "description": "Official Irish spending sector estimates visualised in original Compound charts.",
        "isPartOf": settings.site_base_url + "/wheres-my-money/",
        "citation": [spending["source"], spending["comparison_source"], spending["methodology"]],
    }
    _write(out / "wheres-my-money" / "spending" / "index.html",
           env.get_template("spending_hub.html").render(
               title="Irish Government Spending by Sector 2026–2027",
               pillar="wealth", wmm_page=True, spending=spending,
               max_billion=max(c["billion"] for c in spending["categories"]),
               schema=spending_hub_schema))
    programme_hub_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Irish Government Programme Spending 2026",
        "url": settings.site_base_url + "/wheres-my-money/spending/programmes/",
        "description": "Source-linked published allocations grouped by government spending sector.",
        "dateModified": spending["programme_updated"],
        "hasPart": [settings.site_base_url + p["url"] for p in spending["programmes"]],
    }
    _write(out / "wheres-my-money" / "spending" / "programmes" / "index.html",
           env.get_template("spending_programmes_hub.html").render(
               title="Irish Government Programme Spending 2026", pillar="wealth",
               wmm_page=True, spending=spending, schema=programme_hub_schema))
    # Machine-readable public catalogue mirrors the same validated records as the pages.
    # Never imply records are exhaustive or additive, and retain the original source URLs.
    _write(out / "wheres-my-money" / "spending" / "programmes" / "index.json",
           json.dumps({
               "version": 1,
               "year": 2026,
               "updated": spending["programme_updated"],
               "scope": "Selected published allocations; not an exhaustive or additive sector breakdown.",
               "sector_count": len(spending["categories"]),
               "programme_count": spending["programme_count"],
               "programmes": [{
                   "title": p["title"], "url": settings.site_base_url + p["url"],
                   "sector": p["sector_name"], "year": p["year"],
                   "amount_eur_million": p["amount_m"], "qualifier": p["qualifier"],
                   "basis": p["kind"], "source": p["source"],
                   "parent": p.get("parent"),
               } for p in spending["programmes"]],
           }, ensure_ascii=False, indent=2))
    for programme in spending["programmes"]:
        programme_schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": programme["title"] + " — Irish Funding 2026",
            "url": settings.site_base_url + programme["url"],
            "description": programme["description"],
            "dateModified": spending["programme_updated"],
            "isPartOf": settings.site_base_url + programme["sector_url"],
            "citation": [programme["source"]],
        }
        _write(out / programme["url"].strip("/") / "index.html",
               env.get_template("spending_programme.html").render(
                   title=programme["title"] + " — Irish Funding 2026",
                   pillar="wealth", wmm_page=True,
                   programme=programme, spending=spending, schema=programme_schema))
    vote_hub_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "2026 Irish Dáil Voted Estimates: Net Supply Grants",
        "url": settings.site_base_url + "/wheres-my-money/spending/votes/",
        "description": "The exact net Exchequer supply grants approved for 37 numbered Votes in the 2026 Dáil resolution.",
        "dateModified": spending["vote_date"],
        "citation": [spending["vote_source"]],
        "hasPart": [settings.site_base_url + v["url"] for v in spending["vote_details"]],
    }
    _write(out / "wheres-my-money" / "spending" / "votes" / "index.html",
           env.get_template("spending_votes_hub.html").render(
               title="Irish Voted Estimates 2026: Net Supply Grants",
               pillar="wealth", wmm_page=True, spending=spending, schema=vote_hub_schema))
    _write(out / "wheres-my-money" / "spending" / "votes" / "index.json",
           json.dumps({
               "version": 1, "year": 2026,
               "source": spending["vote_source"],
               "approved_date": "2026-03-25",
               "definition": spending["vote_statistic"],
               "scope": spending["vote_scope"],
               "records": [
                   {"number": v["number"], "title": v["title"],
                    "net_supply_eur": v["net_supply_eur"],
                    "sector_navigation": v["sector_record"]["name"],
                    "url": settings.site_base_url + v["url"] if v["detail"] else None}
                   for v in spending["votes"]
               ],
           }, ensure_ascii=False, indent=2))
    vote30 = spending["vote30_account"]
    subhead_hub_schema = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "2026 Agriculture Vote 30 Revised Estimates: 34 Expenditure Subheads",
        "url": settings.site_base_url + vote30["url"],
        "dateModified": vote30["updated"],
        "citation": [vote30["source"]],
    }
    _write(out / vote30["url"].strip("/") / "index.html",
           env.get_template("spending_subheads_vote30.html").render(
               title="Agriculture Vote 30 — 2026 Revised Estimates Subheads",
               pillar="wealth", wmm_page=True,
               account=vote30, spending=spending, schema=subhead_hub_schema))
    for item in vote30["subheads"]:
        subhead_schema = {
            "@context": "https://schema.org", "@type": "WebPage",
            "name": "Agriculture Vote 30 Subhead " + item["code"] + " — " + item["title"],
            "url": settings.site_base_url + item["url"],
            "dateModified": vote30["updated"],
            "citation": [vote30["source"]],
            "isPartOf": settings.site_base_url + vote30["url"],
        }
        _write(out / item["url"].strip("/") / "index.html",
               env.get_template("spending_subhead_detail.html").render(
                   title=item["title"] + " — Agriculture Vote 30 2026",
                   pillar="wealth", wmm_page=True, account=vote30,
                   item=item, spending=spending, schema=subhead_schema))
    _write(out / vote30["url"].strip("/") / "index.json",
           json.dumps({
               "year": 2026, "vote": 30, "source": vote30["source"],
               "unit": vote30["unit"], "comparison": vote30["comparison"],
               "totals": vote30["totals"],
               "subheads": [{"code": item["code"], "name": item["title"],
                   "amount_2025_eur_thousands": item["amount_2025"],
                   "amount_2026_eur_thousands": item["amount_2026"],
                   "url": settings.site_base_url + item["url"]}
                   for item in vote30["subheads"]],
           }, ensure_ascii=False, indent=2))
    for vote in spending["vote_details"]:
        vote_schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": "Vote " + str(vote["number"]) + " — " + vote["title"] + " 2026",
            "url": settings.site_base_url + vote["url"],
            "dateModified": spending["vote_date"],
            "description": vote["description"],
            "isPartOf": settings.site_base_url + "/wheres-my-money/spending/votes/",
            "citation": [spending["vote_source"]],
        }
        _write(out / vote["url"].strip("/") / "index.html",
               env.get_template("spending_vote_detail.html").render(
                   title=vote["title"] + " — 2026 Net Supply Grant",
                   pillar="wealth", wmm_page=True, spending=spending,
                   vote=vote, schema=vote_schema))
    for index, sector in enumerate(spending["categories"], start=1):
        sector_schema = {
            "@context": "https://schema.org",
            "@type": "WebPage",
            "name": f'{sector["name"]} Spending in Ireland: 2026–2027',
            "url": settings.site_base_url + sector["url"],
            "description": sector["intro"],
            "isPartOf": settings.site_base_url + "/wheres-my-money/spending/",
            "citation": [sector["source"], spending["comparison_source"], spending["methodology"]],
            "dateModified": spending["updated"],
        }
        _write(out / sector["url"].strip("/") / "index.html",
               env.get_template("spending_sector.html").render(
                   title=sector["name"] + " Spending in Ireland",
                   pillar="wealth", wmm_page=True, sector=sector,
                   sector_index=index, spending=spending, schema=sector_schema))

    _write(out / "news" / "index.html", env.get_template("news.html").render(
        articles=news_articles, title="Latest News for Ireland", news=True, ads_allowed=False))

    # Permanent earnings archive: source-linked automated filings are ordinary
    # Wealth articles with stable canonical URLs, not Google News submissions.
    earnings_articles = legacy_earnings_articles
    registry_path = settings.content_dir / "earnings-sp500.json"
    if registry_path.is_file():
        earnings_registry = json.loads(registry_path.read_text(encoding="utf-8"))
        if not isinstance(earnings_registry.get("members"), list):
            raise ValueError("Malformed S&P 500 company registry")
    else:
        earnings_registry = {
            "members": [], "company_count": 0, "security_count": 0, "checked": None,
            "source": "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
        }
    # Apply reviewed company names at display time, even when a third-party
    # constituent feed has supplied reversed names or share-class suffixes.
    registry_members = normalise_company_names(earnings_registry["members"])
    people = load_people(
        settings.content_dir, articles,
        {f'/stocks/{c["symbol"].lower()}/' for c in registry_members},
        {a.url for a in ceo_profiles})
    env.globals["people_pay_slugs"] = {x["slug"] for x in people["people"]} if people else set()
    if people:
        people["checked_date"] = date.fromisoformat(people["checked"])
        people_urls = {PEOPLE_URL, PEOPLE_PVP_URL, *(x["url"] for x in people["people"])}
        if conflict := people_urls.intersection(seen_urls | reserved):
            raise ValueError(f"CEO pay routes conflict with existing pages: {sorted(conflict)}")
    active_earnings_companies = sorted(
        (c for c in registry_members if c.get("active")),
        key=lambda c: (c["name"].casefold(), c["symbol"]),
    )
    company_reports = {
        str(c["cik"]): [
            a for a in earnings_articles
            if any(symbol.lower() in a.tags for symbol in c["symbols"])
        ]
        for c in registry_members
    }
    company_dashboards = {
        str(c["cik"]): load_company_report(settings.content_dir, c["symbol"], legacy_earnings_articles)
        for c in registry_members
    }
    report_counts = {cik: int(company_dashboards[cik] is not None)
                     for cik in company_reports}
    # Explicit per-ticker tags connect future analysis and news to the correct
    # company hub. No headline matching or guessed company affiliations.
    company_stories = {
        str(c["cik"]): sorted(
            (a for a in articles
             if "automated-earnings" not in a.tags
             and any(symbol.casefold() in a.tags for symbol in c["symbols"])),
            key=lambda a: (a.date, a.slug), reverse=True,
        )
        for c in registry_members
    }
    def stock_coverage(company: dict) -> bool:
        cik = str(company["cik"])
        return bool(company_dashboards[cik] or company_stories[cik])

    # Match ticker tags to the canonical stock hub, including
    # multiple share classes (GOOG / GOOGL share one permanent profile).
    earnings_profile_by_ticker = {
        symbol.lower(): (f'/stocks/{company["symbol"].lower()}/', company["name"], company["symbol"])
        for company in registry_members
        for symbol in company["symbols"]
    }

    # Explicit editorial watchlist; never treat global issuers as members of
    # the monitored S&P 500 or as SEC 10-Q earnings automation candidates.
    watchlist_path = settings.content_dir / "company-watchlist.json"
    watchlist = json.loads(watchlist_path.read_text(encoding="utf-8")) if watchlist_path.is_file() else {"listed": [], "private": [], "checked": "not yet"}
    monitored_companies = watchlist.get("listed", [])
    editorial_companies = watchlist.get("editorial_listed", [])
    private_companies = watchlist.get("private", [])
    if not all(isinstance(group, list) for group in (monitored_companies, editorial_companies, private_companies)):
        raise ValueError("Invalid company watchlist")
    extra_listed = monitored_companies + editorial_companies
    seen_company_slugs = {s.lower() for c in registry_members for s in c["symbols"]}
    for company in extra_listed + private_companies:
        slug = company.get("slug", "")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError("Invalid watchlist slug")
        if slug in seen_company_slugs:
            raise ValueError(f"Duplicate company slug: {slug}")
        seen_company_slugs.add(slug)
        if not company.get("name"):
            raise ValueError(f"Missing company name: {slug}")
    for c in extra_listed:
        if not all(c.get(x) for x in ("ticker","exchange","sector","market","summary","source","tv_symbol")) or not c["source"].startswith("https://"):
            raise ValueError(f"Invalid listed company: {c['slug']}")
    for c in private_companies:
        if not all(c.get(x) for x in ("sector","summary","website")) or not c["website"].startswith("https://"):
            raise ValueError(f"Invalid private company: {c['slug']}")
    def watchlist_stories(c, private=False):
        tags = {("company-" if private else "stock-") + c["slug"]}
        if not private and c["ticker"].lower() not in earnings_profile_by_ticker:
            tags.add(c["ticker"].lower())
        # Pre-IPO reporting keeps its original company-anthropic tag after listing.
        if not private and c.get("historical_private_slug"):
            tags.add("company-" + c["historical_private_slug"])
        return sorted((a for a in articles if "automated-earnings" not in a.tags and any(t in a.tags for t in tags)),
                      key=lambda a: (a.date, a.slug), reverse=True)
    # Source-checked 10-Q/10-K reports for eligible additional US issuers link
    # to their existing /stocks/<slug>/ profiles, not duplicate directories.
    extra_reports = {
        c["slug"]: sorted(
            [a for a in earnings_articles
             if c["ticker"].lower() in a.tags or "stock-" + c["slug"] in a.tags],
            key=lambda a: (a.date, a.slug), reverse=True)
        for c in extra_listed
    }
    extra_dashboards = {
        c["slug"]: load_company_report(settings.content_dir, c["ticker"], legacy_earnings_articles)
        for c in extra_listed
    }
    releases_path = settings.content_dir / "earnings-releases.json"
    published_releases = json.loads(releases_path.read_text()) if releases_path.exists() else {}
    releases = dict(published_releases)
    for company in registry_members + extra_listed:
        if "cik" in company:
            slug = company["symbol"].lower()
            dashboard = company_dashboards[str(company["cik"])]
        else:
            slug = company["slug"]
            dashboard = extra_dashboards[slug]
        if slug in releases and dashboard and dashboard["latest_end"] >= releases[slug]["ended"]:
            del releases[slug]

    listed_stories = {c["slug"]: watchlist_stories(c) for c in extra_listed}
    private_stories = {c["slug"]: watchlist_stories(c, private=True) for c in private_companies}
    for c in extra_listed:
        profile = (f'/stocks/{c["slug"]}/', c["name"], c["tv_symbol"])
        earnings_profile_by_ticker["stock-" + c["slug"]] = profile
        earnings_profile_by_ticker.setdefault(c["ticker"].lower(), profile)
        if c.get("historical_private_slug"):
            earnings_profile_by_ticker["company-" + c["historical_private_slug"]] = profile
    for c in private_companies:
        earnings_profile_by_ticker["company-" + c["slug"]] = (f'/companies/{c["slug"]}/', c["name"], "")
    # Preserve existing quarter URLs with noindex + canonical redirects.
    for old in legacy_earnings_articles:
        match = next((earnings_profile_by_ticker[tag] for tag in old.tags
                      if tag in earnings_profile_by_ticker), None)
        # Unknown/delisted legacy tickers must not become broken links.
        # Unmatched reports consolidate to the archive instead.
        canonical = match[0] if match else "/wealth/earnings/"
        _write(out / old.url.strip("/") / "index.html",
               _redirect_html(canonical, settings.site_base_url))
    def archived_report_view(report):
        if not report.get("source_is_sec", report["latest_source"].startswith("https://www.sec.gov/Archives/")):
            return {**report, "latest_filed": report.get("latest_published") or report.get("latest_filed") or ""}
        return report

    archive_companies = [
        {"name": c["name"], "symbol": c["symbol"],
         "url": f'/stocks/{c["symbol"].lower()}/',
         "report": archived_report_view(company_dashboards[str(c["cik"])]),
         "from_release": not company_dashboards[str(c["cik"])]["latest_source"].startswith("https://www.sec.gov/Archives/")}
        for c in active_earnings_companies
        if company_dashboards[str(c["cik"])]
    ] + [
        {"name": c["name"], "symbol": c["ticker"],
         "url": f'/stocks/{c["slug"]}/',
         "report": archived_report_view(extra_dashboards[c["slug"]]),
         "from_release": not extra_dashboards[c["slug"]]["latest_source"].startswith("https://www.sec.gov/Archives/")}
        for c in extra_listed if extra_dashboards[c["slug"]]
    ]
    def archive_result(entry):
        slug = entry["url"].strip("/").split("/")[-1]
        release = releases.get(slug)
        if release:
            return {**entry, "report": {"latest_display": release["period"],
                    "latest_end": release["ended"], "latest_filed": release["published"],
                    "summary": release["summary"]}, "from_release": True}
        return entry

    archive_entries = {entry["url"]: archive_result(entry) for entry in archive_companies}
    for c in active_earnings_companies + extra_listed:
        symbol = c.get("symbol") or c["ticker"]
        slug = c.get("slug") or symbol.lower()
        url = f"/stocks/{slug}/"
        if slug in releases and url not in archive_entries:
            archive_entries[url] = archive_result({"name": c["name"], "symbol": symbol, "url": url})
    recent_earnings, report_search_index = prepare_recent_earnings(list(archive_entries.values()), limit=10)
    # Curated internal links lead crawlers to substantive source-verified reports.
    archive_by_ticker = {c["symbol"].upper(): c for c in archive_companies}
    priority_earnings = [
        {**archive_by_ticker[t], "display_name": EARNINGS_SEO_PRIORITY[t][0],
         "period_display": (
             fiscal_period_display(archive_by_ticker[t]["report"])["display"]
             + fiscal_period_display(archive_by_ticker[t]["report"])["title_calendar"]
         ),
         "period_end_readable": fiscal_period_display(archive_by_ticker[t]["report"])["readable_end"]}
        for t in EARNINGS_SEO_ORDER if t in archive_by_ticker
    ]
    sector_names = sorted({c["sector"] for c in active_earnings_companies})
    _write(out / "wealth" / "earnings" / "index.html", env.get_template("earnings_hub.html").render(
        title="Company Earnings and Financial Results", pillar="wealth",
        report_cards=recent_earnings, report_total=len(report_search_index),
        report_search_index=report_search_index, priority_earnings=priority_earnings,
        ads_allowed=True, registry=earnings_registry, releases=releases,
        companies=active_earnings_companies, sectors=sector_names, report_counts=report_counts))
    # One directory of all public companies; do not visually segregate companies
    # based on which source register they came from.
    stock_directory_companies = sorted(
        [
            {**company, "slug": company["symbol"].lower(),
             "report_count": int(bool(report_counts.get(str(company["cik"]), 0) or company["symbol"].lower() in releases))}
            for company in active_earnings_companies
        ] + [
            {**company, "symbols": [company["ticker"]],
             "report_count": int(bool(extra_dashboards[company["slug"]] or company["slug"] in releases))}
            for company in extra_listed
        ],
        key=lambda company: (company["name"].casefold(), company["slug"]),
    )
    stock_sectors = sorted({company["sector"] for company in stock_directory_companies})
    # Editorial company research on issuers without a Compound profile page
    # would otherwise be reachable only via the sitemap once it drops off the
    # Wealth hub's latest feed. List it on /stocks/ so every piece keeps an
    # indexable inbound link.
    profiled_research = {
        a.slug
        for stories in (*company_stories.values(), *listed_stories.values(), *private_stories.values())
        for a in stories
    }
    unprofiled_research = sorted(
        (a for a in articles
         if a.pillar == "wealth" and a.publication_status == "published"
         and "company-research" in a.tags and "automated-earnings" not in a.tags
         and "ceo-profile" not in a.tags  # listed on /stocks/profile/
         and a.slug not in profiled_research),
        key=lambda a: (a.date, a.slug), reverse=True,
    )
    _write(out / "stocks" / "index.html", env.get_template("stocks_hub.html").render(
        title="Stocks Directory and Company Research", pillar="wealth",
        registry=earnings_registry, companies=stock_directory_companies,
        checked=watchlist.get("checked") or earnings_registry.get("checked"),
        sectors=stock_sectors, has_ceo_profiles=bool(ceo_profiles),
        unprofiled_research=unprofiled_research))
    if ceo_profiles:
        _write(out / "stocks" / "profile" / "index.html", env.get_template("ceo_profiles.html").render(
            title="CEO Profiles", pillar="wealth",
            profiles=sorted(ceo_profiles, key=lambda a: a.title.casefold()), ads_allowed=True))
    from compound.site.tradingview import render_tradingview_panel
    for company in registry_members:
        company_symbol = company["symbol"].lower()
        cik = str(company["cik"])
        stories = company_stories[cik]
        is_covered = stock_coverage(company) or company_symbol in releases
        analysis_path = settings.content_dir / "stock-research" / f"{company_symbol}.md"
        earnings_analysis = render_markdown(analysis_path.read_text(encoding="utf-8")) if analysis_path.is_file() else ""
        _write(
            out / "stocks" / company_symbol / "index.html",
            env.get_template("earnings_company.html").render(
                title=f'{company["name"]} ({company["symbol"]}) Stock',
                pillar="wealth", company=company, report=company_dashboards[cik], reports=company_reports[cik],
                release=releases.get(company_symbol),
                seo=None if company_symbol in releases else build_earnings_seo(company, company_dashboards[cik]),
                earnings_analysis=earnings_analysis,
                news=[a for a in stories if is_news_article(a)],
                research=[a for a in stories if not is_news_article(a)],
                has_coverage=is_covered,
                ads_allowed=is_covered,
                tradingview_panel=render_tradingview_panel(company["symbol"], company["name"], "advanced")),
        )
        # GitHub Pages cannot emit true 301s; a noindex canonical + instant
        # redirect preserves old bookmarks without maintaining duplicate pages.
        _write(out / "wealth" / "earnings" / "company" / company_symbol / "index.html",
               _redirect_html(f"/stocks/{company_symbol}/", settings.site_base_url))
        # Multiple share classes have one CIK/company research destination.
        for alias in company["symbols"]:
            alias = alias.lower()
            if alias != company_symbol:
                _write(out / "stocks" / alias / "index.html",
                       _redirect_html(f"/stocks/{company_symbol}/", settings.site_base_url))


    # Watchlist public stock hubs and private research hubs.
    for c in extra_listed:
        stories = listed_stories[c["slug"]]
        _write(out / "stocks" / c["slug"] / "index.html",
               env.get_template("watchlist_stock.html").render(
                   title=f'{c["name"]} ({c["ticker"]}) Stock Research', pillar="wealth",
                   company=c, release=releases.get(c["slug"]), news=[a for a in stories if is_news_article(a)],
                   research=[a for a in stories if not is_news_article(a)],
                   report=extra_dashboards[c["slug"]], reports=extra_reports[c["slug"]],
                   has_coverage=bool(stories or extra_dashboards[c["slug"]] or c["slug"] in releases),
                   ads_allowed=bool(stories or extra_dashboards[c["slug"]] or c["slug"] in releases),
                   tradingview_panel=render_tradingview_panel(c["tv_symbol"], c["name"], "advanced")))
    _write(out / "companies" / "index.html", env.get_template("companies_hub.html").render(
        title="Private Company Research Directory", pillar="wealth",
        companies=private_companies, checked=watchlist.get("checked", "not yet"), ads_allowed=False))
    for c in private_companies:
        stories = private_stories[c["slug"]]
        _write(out / "companies" / c["slug"] / "index.html",
               env.get_template("private_company.html").render(
                   title=f'{c["name"]} Private Company Research', pillar="wealth",
                   company=c, news=[a for a in stories if is_news_article(a)],
                   research=[a for a in stories if not is_news_article(a)],
                   checked=watchlist.get("checked", "not yet"),
                   has_coverage=bool(stories), ads_allowed=bool(stories)))

    # Keep historical private-company bookmarks working when an issuer lists.
    # The generated redirect has a canonical stock destination and noindex tag.
    for c in extra_listed:
        if c.get("historical_private_slug"):
            _write(out / "companies" / c["historical_private_slug"] / "index.html",
                   _redirect_html(f"/stocks/{c['slug']}/", settings.site_base_url))

    medicine_guides = sorted(
        (a for a in by_pillar["health"] if a.url.startswith(MEDICINES_HUB_URL)),
        key=lambda a: a.slug,
    )
    medicines_hub_url = MEDICINES_HUB_URL if medicine_guides else ""
    medicines_by_condition: dict[str, list[Article]] = {}
    for guide in medicine_guides:
        for slug in guide.medicine_conditions:
            medicines_by_condition.setdefault(f"{CONDITIONS_URL}{slug}/", []).append(guide)
    if medicine_guides:
        from compound.site.medicine_trends import hub_panels, load_rows, load_trends
        trends = load_trends(settings.content_dir)
        trend_rows = load_rows(settings.content_dir.parent / "data") if trends else []
        _write(out / MEDICINES_HUB_URL.strip("/") / "index.html",
               env.get_template("medicines.html").render(
                   trends=trends, trend_panels=hub_panels(trends, trend_rows) if trends else {},
                   title="Common Medicines in Ireland", pillar="health",
                   medicines_hub_url=medicines_hub_url, guides=medicine_guides,
                   az_guides=sorted((guide for guide in medicine_guides if guide.medicine_index_name),
                                    key=lambda guide: guide.medicine_index_name.casefold()),
                   oral_glp_guide=next((a for a in by_pillar["health"]
                                       if a.slug == "oral-glp-1-medicines-ireland"), None)))

    if conditions:
        _write(out / CONDITIONS_URL.strip("/") / "index.html",
               env.get_template("health_conditions.html").render(
                   title="Health Conditions A–Z in Ireland", pillar="health",
                   directory=conditions, conditions_url=conditions_url))
        for entry in conditions["featured"]:
            _write(out / entry["url"].strip("/") / "index.html",
                   env.get_template("health_condition.html").render(
                       title=f'{entry["name"]} in Ireland', pillar="health",
                       entry=entry, directory=conditions, conditions_url=conditions_url,
                       related_medicines=medicines_by_condition.get(entry["url"], [])))

    sport_articles = select_sport_articles(articles)
    sport_news = [a for a in sport_articles if a in news_articles]
    sport_guides = [a for a in sport_articles if a not in news_articles]
    sport_sections = []
    # Directory tiles prefer evergreen guide photos and never repeat the hub's lead photo.
    sport_lead = next((a for a in sport_news + sport_guides if a.image), None)
    used_covers = {sport_lead.image} if sport_lead else set()
    for category in SPORT_CATEGORIES:
        stories = [a for a in sport_articles if a.sport_section == category["slug"]]
        with_cover = [a for a in stories if a.image]
        tile = next((a for a in sorted(with_cover, key=lambda a: a in news_articles)
                     if a.image not in used_covers), with_cover[0] if with_cover else None)
        if tile:
            used_covers.add(tile.image)
        section = dict(category, url=f'/sport/{category["slug"]}/', count=len(stories),
                       news=[a for a in stories if a in news_articles],
                       guides=[a for a in stories if a not in news_articles],
                       lead=with_cover[0] if with_cover else None,
                       cover=tile.image if tile else "",
                       updated=stories[0].date if stories else None)
        sport_sections.append(section)
    for section in sport_sections:
        _write(out / "sport" / section["slug"] / "index.html",
               env.get_template("sport_category.html").render(
                   title=section["title"], pillar="sport", sport_page=True,
                   section=section, sport_sections=sport_sections))
    if prize_money:
        _write(out / "sport" / "prize-money" / "index.html", env.get_template("prize_money_hub.html").render(
            title="Sport prize money database", pillar="sport", sport_page=True, hub=prize_money))
        for sport in prize_money["sports"]:
            _write(out / "sport" / "prize-money" / sport["slug"] / "index.html",
                   env.get_template("prize_money_sport.html").render(
                       title=f'{sport["label"]} prize money', pillar="sport", sport_page=True,
                       hub=prize_money, sport=sport))
            for ev in sport["events"]:
                faqs = event_faqs(ev)
                _write(out / "sport" / "prize-money" / sport["slug"] / ev["slug"] / "index.html",
                       env.get_template("prize_money_event.html").render(
                           title=ev["title"], pillar="sport", sport_page=True, hub=prize_money, event=ev,
                           faqs=faqs, more=([o for o in sport["events"] if o is not ev] + [o for o in prize_money["events"] if o["sport"] != ev["sport"]])[:3],
                           faq_entities=[{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                                         for q, a in faqs]))
    if peptides:
        _write(out / "peptides" / "index.html", env.get_template("peptides_hub.html").render(
            title="Peptides in Ireland", pillar="health", hub=peptides,
            schema=peptides_schema(peptides, settings.site_base_url)))
    if people:
        _write(out / "people" / "index.html", env.get_template("people_hub.html").render(
            title="CEO pay", pillar="wealth", hub=people,
            schema=people_schema(people, settings.site_base_url, PEOPLE_URL, "CEO pay: highest-paid chief executives", people["faqs"])))
        if people["pvp"]["count"]:
            _write(out / "people" / "pay-vs-performance" / "index.html", env.get_template("people_pvp.html").render(
                title="CEO pay vs performance", pillar="wealth", hub=people,
                schema=people_schema(people, settings.site_base_url, PEOPLE_PVP_URL, "CEO pay vs performance", people["pvp"]["faqs"])))
        for person in people["people"]:
            _write(out / "people" / person["slug"] / "index.html", env.get_template("people_person.html").render(
                title=person["title"], pillar="wealth", hub=people, person=person,
                schema=people_schema(people, settings.site_base_url, person["url"], person["title"], person["faqs"], person)))
    if funding:
        for url, template, title in ((FUNDING_URL, "funding_hub.html", "Irish research funding tracker"),
                                     (FUNDING_EU_URL, "funding_eu.html", "EU research funding to Irish organisations"),
                                     (FUNDING_RI_URL, "funding_ri.html", "Research Ireland awards since 2024")):
            _write(out / url.strip("/") / "index.html", env.get_template(template).render(
                title=title, pillar="wealth", hub=funding,
                funding_articles=sorted((a for a in articles if "research-funding" in a.tags and a.publication_status == "published"), key=lambda a: a.slug),
                schema=funding_schema(funding, settings.site_base_url, url, title, funding["faqs"] if url == FUNDING_URL else None)))
        for inst in funding["institution_pages"]:
            _write(out / inst["url"].strip("/") / "index.html", env.get_template("funding_institution.html").render(
                title=f'{inst["name"]} research funding', pillar="wealth", hub=funding, inst=inst,
                answer=institution_answer(inst), description=institution_answer(inst, short=True),
                schema=funding_schema(funding, settings.site_base_url, inst["url"], f'{inst["name"]} research funding', inst["faqs"])))
        for kind, tpl, answer in (("eu_projects", "funding_project_eu.html", eu_project_answer), ("ri_awards", "funding_project_ri.html", ri_award_answer)):
            for proj in funding[kind].values():
                _write(out / proj["url"].strip("/") / "index.html", env.get_template(tpl).render(
                    title=proj["title"], pillar="wealth", hub=funding, proj=proj,
                    answer=answer(proj), description=answer(proj, short=True),
                    schema=funding_schema(funding, settings.site_base_url, proj["url"], proj["title"], proj["faqs"], dataset=False)))
    for p in PILLARS:
        if p == "sport":
            _write(out / "sport" / "index.html", env.get_template("sport_hub.html").render(
                title="Sport Finance", pillar="sport", sport_page=True,
                sport_news=sport_news, sport_guides=sport_guides, sport_sections=sport_sections,
                sport_lead=sport_lead,
                sport_count=len(sport_articles)))
            continue
        if p == "happiness":
            # Public branding moved from /happiness/ to /life/. GitHub Pages
            # cannot emit per-path HTTP 301 responses, so keep the legacy route
            # as noindex + canonical + instant client redirect. The absolute
            # canonical makes the consolidation signal unambiguous to crawlers.
            _write(
                out / "happiness" / "index.html",
                _redirect_html("/life/", settings.site_base_url),
            )
            continue
        _write(out / PILLAR_PUBLIC_SLUGS[p] / "index.html", env.get_template("pillar.html").render(
            pillar=p, articles=by_pillar[p], title=PILLAR_LABELS[p],
            medicines_hub_url=medicines_hub_url, conditions_url=conditions_url))

    # PIA Centre: retain the existing pillar article and tool URLs as canonicals.
    # Static provider facts live in a dated primary-source tracker, not code.
    pia_tracker = load_pia_tracker(settings.content_dir / "pia-providers.yml")
    pia_launch = load_pia_launch_tracker(settings.content_dir / "pia-launch-tracker.yml")
    pia_providers = pia_tracker["providers"]
    pia_updated = pia_tracker["updated"]
    pia_referrals_active = any(p["referral"].get("active") for p in pia_providers)
    _write(out / "pia" / "index.html", env.get_template("pia_centre.html").render(
        title="Personal Investment Account Ireland", pillar="wealth", pia_page=True,
        providers=pia_providers, pia_updated=pia_updated,
        pia_referrals_active=pia_referrals_active, pia_launch=pia_launch))
    _write(out / "pia" / "providers" / "index.html", env.get_template("pia_providers.html").render(
        title="PIA Providers Ireland", pillar="wealth", pia_page=True,
        providers=pia_providers, pia_updated=pia_updated,
        pia_sponsorships=pia_tracker["sponsorships"],
        complete_fee_count=pia_tracker["complete_fee_count"]))

    from compound.site.tradingview import (
        insert_mid_article, render_tradingview_panel, tradingview_affiliate_url,
    )
    tag_map: dict[str, list[Article]] = {}
    for a in articles:
        is_automated_earnings = "automated-earnings" in a.tags
        # A broad investment-fee calculator does not belong in the middle of
        # a company's earnings figures. Enforce this even for older articles
        # that still nominate related_tools in YAML front matter.
        linked_tools = ([] if is_automated_earnings else
                        [tools_by_slug[s] for s in a.related_tools if s in tools_by_slug])
        profile = next(
            (earnings_profile_by_ticker[tag] for tag in a.tags
             if tag in earnings_profile_by_ticker), None
        )
        recommendations = related(a, articles)
        article_path = out / a.url.strip("/") / "index.html"
        # Series articles depend on their complete publication order; render those
        # fresh rather than caching an incomplete dependency graph.
        fingerprint = render_key(
            base=article_cache.base, article=a, recommendations=recommendations,
            tools=linked_tools, profile=profile,
        )
        if a.series_id or not article_cache.reuse(a.url, fingerprint, article_path):
            context = article_context(
                env, settings, a, False,
                earnings_ticker=profile[2] if profile else "",
                earnings_company_name=profile[1] if profile else "",
            )
            context["stock_company_url"] = profile[0] if profile else ""
            context["stock_company_name"] = profile[1] if profile else ""
            context["stock_is_private"] = bool(profile and profile[0].startswith("/companies/"))
            context["stock_tv_url"] = (
                tradingview_affiliate_url(profile[2])
                if profile and not context["stock_is_private"] and not is_automated_earnings else ""
            )
            if is_automated_earnings:
                context["earnings_company_url"] = profile[0] if profile else ""
                context["earnings_company_name"] = profile[1] if profile else ""
            if linked_tools:
                context["article_body"] = insert_article_tool_cta(
                    context["article_body"], linked_tools[0], env, a.pillar
                )
            if a.tradingview_chart and not context["stock_tv_url"]:
                # Editorial chart nominated in front matter (e.g. the euro area interest rate),
                # same disclosed-affiliate panel as company articles.
                tv = a.tradingview_chart
                chart = render_tradingview_panel(
                    str(tv.get("symbol", "")), str(tv.get("title", "")), "compact", "article",
                    title=str(tv.get("title", "")), time_range=str(tv.get("range", "12m")),
                )
                body_with_chart = insert_mid_article(context["article_body"], chart)
                if body_with_chart != context["article_body"]:
                    context["article_body"] = body_with_chart
                    context["tv_chart_mid"] = True
            if context["stock_tv_url"]:
                # Public-company articles get the live price chart mid-article, with the
                # disclosed affiliate button under it (the widget's own links stay organic).
                chart = render_tradingview_panel(profile[2], profile[1], "compact", "article")
                body_with_chart = insert_mid_article(context["article_body"], chart)
                if body_with_chart != context["article_body"]:
                    context["article_body"] = body_with_chart
                    context["tv_chart_mid"] = True
            _write(article_path, env.get_template(article_template(a)).render(
                **context, related=recommendations, linked_tools=linked_tools))
            if not a.series_id:
                article_cache.store(a.url, fingerprint, article_path)
        if a.pillar == "happiness":
            legacy_url = f"/happiness/{a.slug}/"
            if a.url != legacy_url:
                _write(
                    out / legacy_url.strip("/") / "index.html",
                    _redirect_html(a.url, settings.site_base_url),
                )
        # The Live to 100 opener has always had the root canonical route. Preserve
        # the intuitive pillar-prefixed URL as a redirect so stale hub links,
        # bookmarks and external links cannot produce a 404.
        if a.slug == "live-to-100" and a.url == "/live-to-100/":
            _write(out / "health" / "live-to-100" / "index.html", _redirect_html(a.url))
        for t in a.tags:
            tag_map.setdefault(t, []).append(a)
    for t, arts in tag_map.items():
        _write(out / "tag" / t / "index.html", env.get_template("tag.html").render(tag=t, articles=arts, title=f"#{t}", ads_allowed=False))

    for pg in pages:
        _write(out / pg.url.strip("/") / "index.html", env.get_template("page.html").render(
            page=pg, title=pg.title,
            ads_allowed=(pg.slug not in {"solar-for-installers", "solar-get-quotes", "solar-installer-portal"}),  # No ads on sponsor registration or homeowner contact-entry form.
            ads_configured=bool(env.globals["adsense"]["client"]) if pg.slug == "solar" or pg.slug.startswith("solar-") else False))

    if tools:
        hub_tools = list(tools)
        hub_tools.insert(0, {
            "slug": "wheres-my-money",
            "title": "Where's My Money? — Irish Tax Receipt",
            "url": "/wheres-my-money/",
            "category": "Tax & Take-Home Pay",
            "summary": "Calculate what you pay, explore 2026 public spending and compare budget choices.",
        })
        if (settings.content_dir / "compound-calculator-guide.md").is_file():
            hub_tools.append({
                "slug": "compound-interest-calculator",
                "title": "Compound Interest Calculator Ireland",
                "url": "/compound-interest-calculator/",
                "category": "Pensions & Investing",
                "summary": "Model contributions, growth, inflation, fees and long-term savings scenarios.",
            })
        if (settings.content_dir / "bmi-guide.md").is_file():
            hub_tools.append({
                "slug": "bmi-calculator",
                "title": "BMI Calculator Ireland",
                "url": "/bmi-calculator/",
                "category": "Health",
                "summary": "Calculate adult BMI, explore waist-to-height ratio and put the result in context.",
            })

        grouped_tools = {}
        for category in TOOL_SPONSORSHIP_CATEGORY_ORDER:
            grouped_tools[category] = [tool for tool in hub_tools if tool.get("category") == category]
        for tool in hub_tools:
            category = str(tool.get("category") or "Other")
            if category not in grouped_tools:
                grouped_tools.setdefault(category, []).append(tool)

        _write(out / "tools" / "index.html", env.get_template("tools.html").render(
            title="Free Calculators & Tools for Ireland", grouped_tools=grouped_tools, tools=hub_tools,
            category_blurbs=TOOL_SPONSORSHIP_CATEGORY_BLURBS,
            pillar="wealth", tools_page=True))
        for tool in tools:
            guide_links = re.findall(r"\]\(/([a-z0-9]+(?:-[a-z0-9]+)*)/\)", str(tool.get("guide") or ""))
            related_tools = []
            for slug in guide_links:
                candidate = tools_by_slug.get(slug)
                if candidate and candidate.get("slug") != tool["slug"] and candidate not in related_tools:
                    related_tools.append(candidate)
                if len(related_tools) >= 3:
                    break
            if len(related_tools) < 3:
                same_category = [
                    t for t in tools_by_slug.values()
                    if t.get("slug") != tool["slug"]
                    and t.get("category") == tool.get("category")
                    and t not in related_tools
                ]
                related_tools += same_category[:3-len(related_tools)]
            if len(related_tools) < 3:
                related_tools += [
                    t for t in tools_by_slug.values()
                    if t.get("slug") != tool["slug"] and t not in related_tools
                ][:3-len(related_tools)]
            app_category = (
                "HealthApplication" if tool.get("category") == "Health" or tool.get("slug") == "pregnancy-due-date-calculator"
                else "UtilitiesApplication" if tool.get("category") in {"Home Energy", "EV & Motoring"}
                else "LifestyleApplication" if tool.get("category") == "Family & Life Planning"
                else "FinanceApplication"
            )
            app_data = {
                "@type": "WebApplication",
                "name": tool["title"], "url": settings.site_base_url + tool["url"],
                "description": tool.get("meta_description") or tool.get("summary") or "",
                "applicationCategory": app_category, "operatingSystem": "Any",
                "browserRequirements": "Requires JavaScript", "inLanguage": "en-IE",
                "isAccessibleForFree": True,
                "dateModified": str(tool.get("updated") or ""),
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
                "publisher": {"@id": f"{settings.site_base_url.rstrip('/')}/#organization"},
                "citation": [source.get("url") for source in tool.get("sources", []) if source.get("url")],
            }
            graph = [
                app_data,
                {
                    "@type": "BreadcrumbList",
                    "itemListElement": [
                        {"@type": "ListItem", "position": 1, "name": "Home", "item": settings.site_base_url + "/"},
                        {"@type": "ListItem", "position": 2, "name": "Tools", "item": settings.site_base_url + "/tools/"},
                        {"@type": "ListItem", "position": 3, "name": tool["title"], "item": settings.site_base_url + tool["url"]},
                    ],
                },
            ]
            tool_jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
            tool_template = "debt_repayment.html" if tool["slug"] == "debt-repayment-calculator" else "tool.html"
            _write(out / tool["slug"] / "index.html", env.get_template(tool_template).render(
                title=tool["title"], tool=tool, related_tools=related_tools,
                related_articles=linked_articles(tool["slug"], articles),
                tool_jsonld=tool_jsonld, pillar="wealth", tools_page=True))

    calculator_path = "/compound-interest-calculator/"
    has_calculator = (settings.content_dir / "compound-calculator-guide.md").is_file()
    if has_calculator:
        calculator_guide = render_markdown((settings.content_dir / "compound-calculator-guide.md").read_text(encoding="utf-8"))
        _write(out / "compound-interest-calculator" / "index.html", env.get_template("calculator.html").render(
            title="Compound Interest Calculator Ireland", pillar="wealth", tools_page=True,
            related_articles=linked_articles("compound-interest-calculator", articles),
            calculator_guide=calculator_guide.replace("<table>", '<div class="guide-table-scroll" tabindex="0" role="region" aria-label="Scrollable table"><table>').replace("</table>", "</table></div>")))

    bmi_path = "/bmi-calculator/"
    has_bmi = (settings.content_dir / "bmi-guide.md").is_file()
    if has_bmi:
        bmi_guide = render_markdown((settings.content_dir / "bmi-guide.md").read_text(encoding="utf-8"))
        _write(out / "bmi-calculator" / "index.html", env.get_template("bmi.html").render(
            title="BMI Calculator Ireland", pillar="health", tools_page=True,
            related_articles=linked_articles("bmi-calculator", articles),
            bmi_guide=bmi_guide.replace("<table>", '<div class="bmi-table"><table>').replace("</table>", "</table></div>")))

    index = [
        {"title": a.title, "url": a.url, "pillar": ("News" if "news" in a.tags else a.pillar_label), "date": a.date.isoformat(),
         "summary": a.summary, "tags": a.tags, "description": a.description,
         "image": a.image, "reading_minutes": a.reading_minutes, "date_label": long_date(a.date)}
        for a in articles
    ]
    index.insert(0, {
        "title": "Sport Finance — The Business of Sport",
        "url": "/sport/", "pillar": "Sport",
        "date": max((a.date.isoformat() for a in sport_articles), default=""),
        "summary": PILLAR_BLURBS["sport"],
        "tags": ["sport", "sports finance", "football finance", "GAA", "rugby", "sponsorship", "athlete earnings"],
        "description": PILLAR_BLURBS["sport"],
        "image": "", "reading_minutes": 2, "date_label": "Sport finance hub",
    })
    for section in sport_sections:
        index.append({"title": section["title"], "url": section["url"], "pillar": "Sport",
                      "date": "", "summary": section["description"],
                      "tags": ["sport", "finance", *section["aliases"]],
                      "description": section["description"], "image": "",
                      "reading_minutes": 3, "date_label": "Sport finance category"})
    for pg in pages:
        if pg.slug == "solar" or pg.slug.startswith("solar-"):
            index.insert(0, {
                "title": pg.title, "url": pg.url, "pillar": "Wealth",
                "date": "2026-10-11", "summary": pg.meta_description,
                "tags": ["solar", "solar panels", "solar pv", "solar ireland", "home energy"],
                "description": pg.meta_description, "image": "", "reading_minutes": 5,
                "date_label": "Solar hub",
            })
        if pg.is_claims_page:
            index.append({
                "title": pg.title, "url": pg.url, "pillar": "Wealth",
                "date": pg.sources_checked.isoformat() if pg.sources_checked else "",
                "summary": pg.meta_description, "description": pg.meta_description,
                "tags": ["supports", "entitlements", "grants", "tax relief"],
                "image": pg.hero_image_url, "reading_minutes": 4, "date_label": "",
            })
    if any(pg.slug == "insurance" for pg in pages):
        index.insert(0, {
            "title": "Insurance Tools & Guides Ireland — Life, Mortgage, Income & Health",
            "url": "/insurance/", "pillar": "Wealth", "date": date.today().isoformat(),
            "summary": "Independent Irish insurance guide hub with life cover needs, mortgage protection savings and income interruption calculators.",
            "tags": ["insurance", "insurance calculator", "life insurance", "income protection", "health insurance", "mortgage protection", "wealth"],
            "description": "Free Irish insurance tools and independent life, mortgage protection, income and health insurance guides.",
            "image": "", "reading_minutes": 5, "date_label": "Insurance hub",
        })
    index.insert(0, {
        "title": "Stocks Directory — Public Companies and Research",
        "url": "/stocks/", "pillar": "Wealth",
        "date": date.today().isoformat(),
        "summary": "Browse S&P 500 and global listed companies, price charts and original research.",
        "tags": ["stocks", "companies", "stock market", "investing", "company research"],
        "description": "Public company stock charts and primary-source earnings profiles.",
        "image": "", "reading_minutes": 3, "date_label": "Stocks",
    })
    index.insert(0, {
        "title": "Company Earnings Reports and Financial Results",
        "url": "/wealth/earnings/", "pillar": "Wealth",
        "date": date.today().isoformat(),
        "summary": "SEC-verified annual and quarterly company results, revenue, net income, EPS and historical comparisons.",
        "tags": ["earnings", "stocks", "company results", "wealth"],
        "description": "Source-verified financial results and earnings history.",
        "image": "", "reading_minutes": 3, "date_label": "Company earnings",
    })
    if has_calculator:
        index.insert(0, {"title": "Compound Interest Calculator Ireland", "url": calculator_path,
                        "pillar": "Wealth", "date": "2026-09-15", "summary": "Explore growth, compare plans, set goals and model inflation, fees and supported Irish tax.",
                        "tags": ["saving", "investing", "calculator"], "description": "Free interactive compound interest calculator for Ireland.",
                        "image": "", "reading_minutes": 10, "date_label": "15 September 2026"})
    if has_bmi:
        index.insert(0, {"title": "BMI Calculator Ireland", "url": bmi_path,
                         "pillar": "Health", "date": "2026-09-15", "summary": "Calculate adult BMI in kg or stones, explore waist-to-height ratio and read sourced Irish guidance.",
                         "tags": ["BMI", "health", "calculator", "weight"], "description": "Free BMI calculator with HSE guidance for Ireland.",
                         "image": "", "reading_minutes": 7, "date_label": "15 September 2026"})
    for tool in reversed(tools):
        guide_words = len(str(tool.get("guide") or "").split())
        updated = tool.get("updated") or date(2026, 9, 22)
        index.insert(0, {"title": tool["title"], "url": tool["url"], "pillar": "Tools",
                         "date": str(updated), "summary": str(tool.get("summary") or ""),
                         "tags": ["calculator", str(tool.get("category") or "").lower().replace(" ", "-")],
                         "description": str(tool.get("meta_description") or tool.get("summary") or ""),
                         "image": "", "reading_minutes": max(2, math.ceil(guide_words / 220)),
                         "date_label": long_date(updated) if isinstance(updated, date) else str(updated)})
    index.insert(0, {
        "title": "PIA Providers Ireland — Compare Announcements and Fees",
        "url": "/pia/providers/", "pillar": "Wealth", "date": pia_updated,
        "summary": "Compare official Personal Investment Account provider announcements, status and unpublished fees.",
        "tags": ["pia", "personal investment account", "providers", "investing"],
        "description": "Independent PIA provider tracker with source links and verified availability.",
        "image": "", "reading_minutes": 5, "date_label": pia_updated,
    })
    index.insert(0, {
        "title": "Personal Investment Account Ireland — PIA Centre",
        "url": "/pia/", "pillar": "Wealth", "date": pia_updated,
        "summary": "Personal Investment Account guide, provider comparison and PIA calculator for Ireland.",
        "tags": ["pia", "personal investment account", "investment account", "investing"],
        "description": "Ireland's new investment account: official rules, providers and calculator.",
        "image": "", "reading_minutes": 5, "date_label": pia_updated,
    })
    # Standalone Insurance calculators are authored as rich source-backed pages,
    # but they must appear in search alongside the original calculator catalogue.
    insurance_calculator_search = [
        ("health-insurance-cost-comparison-calculator", "Health Insurance Cost Comparison Calculator Ireland", "Compare two plan scenarios using premiums, inpatient costs and outpatient reimbursements."),
        ("home-insurance-rebuild-cost-calculator", "Home Insurance Rebuild Cost Calculator Ireland", "Estimate rebuilding value and potential buildings underinsurance using an entered rate."),
        ("critical-illness-cover-calculator", "Critical Illness Cover Calculator Ireland", "Estimate an illness-related financial contingency using household needs and savings."),
        ("death-in-service-life-insurance-calculator", "Death-in-Service vs Life Insurance Calculator Ireland", "Compare employer life-cover multiples with family income and debt needs."),
        ("insurance-premium-savings-calculator", "Insurance Premium Savings Calculator Ireland", "Explore premium savings across home, car, health and life policies."),
    ]
    available_page_slugs = {pg.slug for pg in pages}
    for slug, tool_title, description in reversed(insurance_calculator_search):
        if slug in available_page_slugs:
            index.insert(0, {
                "title": tool_title, "url": f"/{slug}/", "pillar": "Tools",
                "date": date.today().isoformat(), "summary": description,
                "tags": ["insurance", "calculator", "insurance tools", slug.replace("-", " ")],
                "description": description, "image": "",
                "reading_minutes": 5, "date_label": "Insurance calculator",
            })
    # Internal site search highlights profiles with associated coverage.
    # All canonical stock profiles remain eligible for external search indexing.
    for company in registry_members:
        if not stock_coverage(company):
            continue
        coverage = company_reports[str(company["cik"])] + company_stories[str(company["cik"])]
        dashboard_report = company_dashboards.get(str(company["cik"]))
        coverage_dates = [a.date for a in coverage]
        if dashboard_report:
            coverage_dates.append(date.fromisoformat(dashboard_report["latest_end"]))
        index.append({
            "title": f'{company["name"]} ({company["symbol"]}) Stock, Earnings & News',
            "url": f'/stocks/{company["symbol"].lower()}/',
            "pillar": "Wealth", "date": max(coverage_dates).isoformat(),
            "summary": f'Share-price chart, financial filings and Compound coverage for {company["name"]}.',
            "tags": ["stocks", "earnings", company["symbol"].lower()],
            "description": f'Stock price context and company-specific research for {company["name"]}.',
            "image": "", "reading_minutes": 3, "date_label": "Company profile",
        })

    index.insert(0, {
        "title": "Private Companies — Research Directory",
        "url": "/companies/", "pillar": "Wealth",
        "date": date.today().isoformat(),
        "summary": "Profiles for notable privately held businesses including OpenAI, Stripe and Revolut.",
        "tags": ["private companies", "company research", "wealth"],
        "description": "Private company news and research hub.",
        "image": "", "reading_minutes": 3, "date_label": "Company directory",
    })
    for c in extra_listed:
        stories = listed_stories[c["slug"]]
        dashboard_report = extra_dashboards[c["slug"]]
        if stories or dashboard_report:
            dates = [a.date for a in stories]
            if dashboard_report:
                dates.append(date.fromisoformat(dashboard_report["latest_end"]))
            index.append({
                "title": f'{c["name"]} ({c["ticker"]}) Stock Research',
                "url": f'/stocks/{c["slug"]}/', "pillar": "Wealth",
                "date": max(dates).isoformat(),
                "summary": c["summary"], "tags": ["stocks", c["ticker"].lower()],
                "description": c["summary"], "image": "", "reading_minutes": 3,
                "date_label": "Stock profile",
            })
    for c in private_companies:
        stories = private_stories[c["slug"]]
        if stories:
            index.append({
                "title": f'{c["name"]} Company Research',
                "url": f'/companies/{c["slug"]}/', "pillar": "Wealth",
                "date": max(a.date for a in stories).isoformat(),
                "summary": c["summary"], "tags": ["private companies", c["slug"]],
                "description": c["summary"], "image": "", "reading_minutes": 3,
                "date_label": "Company profile",
            })
    if ceo_profiles:
        index.append({
            "title": "CEO Profiles", "url": CEO_PROFILES_URL, "pillar": "Wealth",
            "date": max(a.date for a in ceo_profiles).isoformat(),
            "summary": "The careers and companies behind major public and private businesses.",
            "tags": ["stocks", "ceo profile", "founders"], "image": "",
            "reading_minutes": 1, "date_label": "Research directory",
        })
    if conditions:
        index[0:0] = condition_search_entries(conditions)
    _write(out / "search.json", json.dumps(index, ensure_ascii=False))
    _write(out / "search" / "index.html", env.get_template("search.html").render(title="Search", search_index=index, ads_allowed=False))
    _write(out / "feed.xml", env.get_template("feed.xml").render(articles=articles[:30]))

    today = date.today()
    recent_news = [a for a in news_articles if today - timedelta(days=2) <= a.date <= today]
    news_rows = []
    for a in recent_news[:1000]:
        title = html_escape(a.title, quote=False)
        loc = html_escape(settings.site_base_url.rstrip("/") + a.url, quote=False)
        news_rows.append(
            "  <url><loc>" + loc + "</loc><news:news>"
            "<news:publication><news:name>Compound</news:name><news:language>en</news:language></news:publication>"
            f"<news:publication_date>{a.date.isoformat()}</news:publication_date>"
            f"<news:title>{title}</news:title>"
            "</news:news></url>\n"
        )
    _write(
        out / "news-sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">\n'
        + "".join(news_rows)
        + "</urlset>\n",
    )
    _write(
        out / "robots.txt",
        f"# Public pages are available to search and AI crawlers.\n"
        f"# Optional discovery catalogue: {settings.site_base_url}/llms.txt\n"
        f"User-agent: *\nDisallow: /preview/\n"
        f"Sitemap: {settings.site_base_url}/sitemap.xml\n"
        f"Sitemap: {settings.site_base_url}/news-sitemap.xml\n",
    )
    host = urlparse(settings.site_base_url).hostname or ""
    if host and host not in {"localhost", "127.0.0.1"}:
        _write(out / "CNAME", host + "\n")  # custom domain for GitHub Pages; harmless elsewhere
    _write(out / ".nojekyll", "")  # tell GitHub Pages to serve files as-is
    client = load_site_config(settings.content_dir)["adsense"]["client"]
    if client.startswith("ca-pub-"):
        # AdSense checks this file to confirm the site is allowed to show your ads.
        _write(out / "ads.txt", f"google.com, {client.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
    sitemap_entries: list[tuple[str, str | None]] = [
        (settings.site_base_url + "/", None),
        (settings.site_base_url + "/finance/", None),
        (settings.site_base_url + "/wheres-my-money/", spending["updated"]),
        (settings.site_base_url + "/wheres-my-money/spending/", spending["updated"]),
        (settings.site_base_url + "/wheres-my-money/spending/programmes/", spending["programme_updated"]),
        (settings.site_base_url + "/wheres-my-money/spending/votes/", spending["vote_date"]),
        (settings.site_base_url + spending["vote30_account"]["url"], spending["vote30_account"]["updated"]),
        (settings.site_base_url + "/news/", None),
        (settings.site_base_url + "/wealth/earnings/", None),
        (settings.site_base_url + "/stocks/", None),
        (settings.site_base_url + "/companies/", None),
    ]
    sitemap_entries.extend(
        (settings.site_base_url + category["url"], spending["updated"])
        for category in spending["categories"]
    )
    sitemap_entries.extend(
        (settings.site_base_url + programme["url"], spending["programme_updated"])
        for programme in spending["programmes"]
    )
    sitemap_entries.extend(
        (settings.site_base_url + vote["url"], spending["vote_date"])
        for vote in spending["vote_details"]
    )
    sitemap_entries.extend(
        (settings.site_base_url + item["url"], spending["vote30_account"]["updated"])
        for item in spending["vote30_account"]["subheads"]
    )
    sitemap_entries.extend([
        (settings.site_base_url + "/pia/", pia_updated),
        (settings.site_base_url + "/pia/providers/", pia_updated),
    ])
    if ceo_profiles:
        sitemap_entries.append((settings.site_base_url + CEO_PROFILES_URL,
                                max(a.date for a in ceo_profiles).isoformat()))
    if tools:
        sitemap_entries.append((settings.site_base_url + "/tools/", max(str(t.get("updated") or "") for t in tools)))
        sitemap_entries.extend(
            (settings.site_base_url + tool["url"], str(tool.get("updated") or "") or None)
            for tool in tools
        )
    if has_bmi:
        sitemap_entries.append((settings.site_base_url + bmi_path, "2026-09-22"))
    if has_calculator:
        sitemap_entries.append((settings.site_base_url + calculator_path, "2026-09-22"))
    sitemap_entries.extend(
        (settings.site_base_url + f"/{PILLAR_PUBLIC_SLUGS[p]}/", None)
        for p in PILLARS
    )
    # Category hubs are browsable immediately; index only once they have coverage.
    sitemap_entries.extend((settings.site_base_url + section["url"], None)
                           for section in sport_sections if section["count"])
    if prize_money:
        sitemap_entries.append((settings.site_base_url + PRIZE_MONEY_URL, prize_money["checked"]))
        sitemap_entries.extend((settings.site_base_url + s["url"], prize_money["checked"]) for s in prize_money["sports"])
        sitemap_entries.extend((settings.site_base_url + e["url"], e["checked"]) for e in prize_money["events"])
    if peptides:
        sitemap_entries.append((settings.site_base_url + PEPTIDES_URL, peptides["checked"]))
    if people:
        sitemap_entries.extend((settings.site_base_url + u, people["checked"]) for u in (PEOPLE_URL, *([PEOPLE_PVP_URL] if people["pvp"]["count"] else []), *(x["url"] for x in people["people"])))
    if funding:
        sitemap_entries.extend((settings.site_base_url + url, funding["checked"]) for url in (FUNDING_URL, FUNDING_EU_URL, FUNDING_RI_URL, *(i["url"] for i in funding["institution_pages"]), *(x["url"] for x in funding["eu_projects"].values()), *(x["url"] for x in funding["ri_awards"].values())))
    if conditions:
        sitemap_entries.append((settings.site_base_url + CONDITIONS_URL, conditions["checked"]))
        sitemap_entries.extend(
            (settings.site_base_url + entry["url"], conditions["checked"])
            for entry in conditions["featured"]
        )
    if medicine_guides:
        latest_medicine_update = max(a.research_checked or a.reviewed or a.date for a in medicine_guides)
        sitemap_entries.append((settings.site_base_url + medicines_hub_url, latest_medicine_update.isoformat()))
    sitemap_entries.extend(
        (settings.site_base_url + a.url, (a.research_checked or a.reviewed or a.date).isoformat())
        for a in articles
    )
    sitemap_entries.extend(
        (settings.site_base_url + pg.url,
         pg.sources_checked.isoformat() if pg.sources_checked else
         "2026-10-11" if pg.slug == "solar" or pg.slug.startswith("solar-") else None)
        for pg in pages if pg.slug != "solar-installer-portal"
    )

    # Canonical stock hub URLs only; old earnings-company aliases are noindex.
    sitemap_entries.extend(
        (
            settings.site_base_url + f'/stocks/{company["symbol"].lower()}/',
            max([a.research_checked or a.reviewed or a.date for a in company_stories[str(company["cik"])]] +
                ([date.fromisoformat(company_dashboards[str(company["cik"])]["latest_filed"])]
                 if company_dashboards[str(company["cik"])] and company_dashboards[str(company["cik"])]["latest_filed"] else []) +
                [a.research_checked or a.reviewed or a.date for a in company_reports[str(company["cik"])]] +
                ([date(2026, 10, 16)] if company["symbol"] in EARNINGS_SEO_PRIORITY else [])
                ).isoformat(),
        )
        for company in registry_members
        if stock_coverage(company)
    )


    sitemap_entries.extend(
        (settings.site_base_url + f'/stocks/{c["slug"]}/',
         max([a.research_checked or a.reviewed or a.date for a in listed_stories[c["slug"]]] +
             ([date.fromisoformat(extra_dashboards[c["slug"]]["latest_filed"])]
              if extra_dashboards[c["slug"]] and extra_dashboards[c["slug"]]["latest_filed"] else [])).isoformat())
        for c in extra_listed if listed_stories[c["slug"]] or extra_dashboards[c["slug"]]
    )
    # Public stock profiles are indexable even before editorial coverage exists.
    # Without dated coverage, omit lastmod rather than inventing an update date.
    sitemap_entries.extend(
        (settings.site_base_url + f'/stocks/{company["symbol"].lower()}/', None)
        for company in registry_members if not stock_coverage(company)
    )
    sitemap_entries.extend(
        (settings.site_base_url + f'/stocks/{c["slug"]}/', None)
        for c in extra_listed
        if not (listed_stories[c["slug"]] or extra_dashboards[c["slug"]])
    )
    sitemap_entries.extend(
        (settings.site_base_url + f'/companies/{c["slug"]}/',
         max((a.research_checked or a.reviewed or a.date) for a in private_stories[c["slug"]]).isoformat())
        for c in private_companies if private_stories[c["slug"]]
    )
    sitemap_by_url: dict[str, str | None] = {}
    for url, lastmod in sitemap_entries:
        existing = sitemap_by_url.get(url)
        if url not in sitemap_by_url or (lastmod and (not existing or lastmod > existing)):
            sitemap_by_url[url] = lastmod

    # Select source-backed profiles; the complete stock register stays in the sitemap.
    discovery_stocks = []
    for company in registry_members:
        report = company_dashboards.get(str(company["cik"]))
        if company["symbol"] not in EARNINGS_SEO_PRIORITY or not report:
            continue
        discovery_stocks.append({
            "title": f'{company["name"]} ({company["symbol"]})',
            "url": f'/stocks/{company["symbol"].lower()}/',
            "description": "Company profile with reported financial results, filings and related analysis.",
            "ticker": company["symbol"], "fiscal_period": report["latest_label"],
            "period_end": report["latest_end"], "filed": report["latest_filed"],
            "sources": source_links([{"url": report["latest_source"], "title":
                ("Original SEC filing" if report["latest_source"].startswith("https://www.sec.gov/Archives/")
                 else "Official issuer earnings release")}]),
        })
    finance = catalogue(settings.site_base_url, articles, tools, discovery_stocks, has_calculator)
    write_discovery(settings.site_base_url, out, env, finance, sitemap_by_url,
                    medicines_hub_url=medicines_hub_url)

    sitemap_rows = []
    for url, lastmod in sitemap_by_url.items():
        row = f"  <url><loc>{url}</loc>"
        if lastmod:
            row += f"<lastmod>{lastmod}</lastmod>"
        row += "</url>\n"
        sitemap_rows.append(row)
    _write(out / "sitemap.xml", "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">\n"
           + "".join(sitemap_rows) + "</urlset>\n")
    return {"articles": len(articles), "tags": len(tag_map), "pages": len(pages),
            "tools": len(tools), "article_cache_hits": article_cache.hits,
            "article_cache_misses": article_cache.misses}


def render_preview(settings: Settings, token: str, article: Article) -> Path:
    """Render one draft to /preview/<token>/index.html. Not linked from anywhere, noindex."""
    env = _env(settings)
    out = settings.public_dir / "preview" / token / "index.html"
    if not (settings.public_dir / "static").exists():
        shutil.copytree(HERE / "static", settings.public_dir / "static", dirs_exist_ok=True)
    catalogue = tool_catalogue(settings.content_dir, load_tools(settings.content_dir))
    linked_tools = [catalogue[s] for s in article.related_tools if s in catalogue]
    context = article_context(env, settings, article, True)
    if linked_tools:
        context["article_body"] = insert_article_tool_cta(
            context["article_body"], linked_tools[0], env, article.pillar
        )
    _write(out, env.get_template(article_template(article)).render(
        **context, related=[], linked_tools=linked_tools))
    return out


def render_file_preview(settings: Settings, source: Path, destination: Path) -> Path:
    """Build a review tree outside deployment output; never calls the publishing pipeline."""
    from dataclasses import replace

    destination = destination.resolve()
    protected = (settings.content_dir.resolve(), HERE.resolve(), Path(__file__).resolve())
    if any(destination == p or destination in p.parents for p in protected):
        raise ValueError("Review output must not contain project source files")
    if destination == settings.public_dir.resolve() or settings.public_dir.resolve() in destination.parents:
        raise ValueError("Review output must be outside the production build directory")
    marker = destination / ".compound-review"
    if destination.exists() and any(destination.iterdir()) and not marker.is_file():
        raise ValueError("Review output must be empty or a previously generated review tree")
    article = article_from_file(source, include_drafts=True)
    if not article or article.publication_status != "draft":
        raise ValueError("preview-file requires a draft article")
    preview_settings = replace(settings, public_dir=destination, deploy_command="")
    build_site(preview_settings)
    marker.write_text("Local review output; not for deployment.\n", encoding="utf-8")
    return render_preview(preview_settings, article.slug, article)


def remove_preview(settings: Settings, token: str) -> None:
    d = settings.public_dir / "preview" / token
    if d.exists():
        shutil.rmtree(d)
