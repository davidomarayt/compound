"""Shared editorial taxonomy for sport landing pages, URLs and inventory."""
from __future__ import annotations

# Qualitative explainers and explicitly hypothetical examples, not current statistics.
import json

SPORT_CATEGORIES = json.loads(r'''[
  {
    "slug": "football",
    "label": "Football",
    "title": "Football finance",
    "headline": "How clubs, leagues and players make and spend money.",
    "description": "Club revenues, wages, transfer accounting and broadcasting rights in Ireland and across international football.",
    "aliases": [
      "football",
      "football-finance",
      "soccer",
      "premier-league",
      "league-of-ireland",
      "champions-league",
      "manchester-united",
      "manchester-city",
      "fifa",
      "uefa"
    ],
    "metrics": [
      {
        "label": "Club income",
        "body": "Separate broadcast distributions, matchday receipts and commercial sponsorship. Promotion, relegation and qualification for continental competitions can change recurring income."
      },
      {
        "label": "Transfers and wages",
        "body": "A transfer fee and its cash-payment schedule are different from annual amortisation. Player wages, bonuses and agent fees also affect the cost of a squad."
      },
      {
        "label": "Financial sustainability",
        "body": "Compare operating results, cash flow, debt and applicable competition rules. A high transfer budget is not proof of a healthy balance sheet."
      }
    ],
    "example": "A hypothetical €50m transfer on a five-year contract produces €10m of annual straight-line amortisation before wages or fees. Actual accounting depends on the club's policy and contract.",
    "sources": "Club financial statements; league financial regulations; audited accounts of national associations."
  },
  {
    "slug": "gaa",
    "label": "GAA",
    "title": "GAA finance",
    "headline": "Follow the money through Gaelic games.",
    "description": "County accounts, club funding, ticket revenue, commercial sponsorship and participation costs across Gaelic games.",
    "aliases": [
      "gaa",
      "gaa-finance",
      "gaelic-football",
      "hurling",
      "camogie",
      "lgfa"
    ],
    "metrics": [
      {
        "label": "Where the money comes from",
        "body": "Separate central association income, county income and club fundraising. Gate receipts, sponsorship, media agreements, membership and grants support different levels of the game."
      },
      {
        "label": "County and club spending",
        "body": "Coaching, facilities, travel, team preparation and insurance are distinct costs. Compare like-for-like reporting periods and distinguish volunteers from paid staff."
      },
      {
        "label": "Capital projects and grants",
        "body": "A grant for a pitch or clubhouse is not recurring operating income. Consider the local contribution, maintenance costs and any loan repayments after a project opens."
      }
    ],
    "example": "If a hypothetical club receives €80,000 towards a €200,000 development, it must still find €120,000 before financing costs and any cost overruns.",
    "sources": "GAA annual reports; county convention accounts; club financial statements; published Irish sports capital funding allocations."
  },
  {
    "slug": "rugby",
    "label": "Rugby",
    "title": "Rugby finance",
    "headline": "The economics of Irish and international rugby.",
    "description": "IRFU and provincial finances, matchday receipts, broadcasting, player contracts, sponsorship and the costs of playing rugby.",
    "aliases": [
      "rugby",
      "rugby-finance",
      "irfu",
      "six-nations",
      "urc",
      "leinsterrugby",
      "leinster-rugby",
      "munster-rugby",
      "connacht-rugby",
      "ulster-rugby"
    ],
    "metrics": [
      {
        "label": "Union and provincial finances",
        "body": "Separate union-level international match income from provincial commercial and competition revenue. Internal funding transfers should not be double counted."
      },
      {
        "label": "Player contracts",
        "body": "Distinguish contracted salary, match fees, bonuses and sponsorship. Individual terms may be private, so reported estimates should not be presented as confirmed pay."
      },
      {
        "label": "Matchday economics",
        "body": "A sold-out stadium does not automatically produce a profit. Ticket yield, hospitality, venue costs, event staffing and competition distributions all matter."
      }
    ],
    "example": "For a hypothetical match with 40,000 paid admissions at an average net yield of €45, ticket revenue is €1.8m before venue, staffing and other costs.",
    "sources": "IRFU annual reports; provincial accounts where available; competition organisers' official financial disclosures."
  },
  {
    "slug": "golf",
    "label": "Golf",
    "title": "Golf finance",
    "headline": "Prize money, sponsorship and the cost of the game.",
    "description": "Professional tournament economics, golfer earnings, commercial rights, Irish golf club finances and the real cost of membership.",
    "aliases": [
      "golf",
      "golf-finance",
      "pga-tour",
      "dp-world-tour",
      "liv-golf",
      "masters",
      "ryder-cup"
    ],
    "metrics": [
      {
        "label": "Prize funds and earnings",
        "body": "The total purse is split among eligible finishers. Separate a tournament's headline prize fund from the winner's share, season earnings and endorsement income."
      },
      {
        "label": "Commercial economics",
        "body": "Sponsorship, broadcasting, hospitality and ticketing fund tournaments. The event's revenue is distinct from the organiser's surplus and payouts to players."
      },
      {
        "label": "Club membership and costs",
        "body": "Compare annual dues, joining fees, equipment, green fees and transport. Consider whether a flexible pay-per-round approach is cheaper at your expected playing frequency."
      }
    ],
    "example": "A hypothetical €900 annual membership versus €45 per round breaks even at 20 rounds before additional charges and member benefits.",
    "sources": "Official tournament payout schedules; tour annual reports and announcements; published Irish club membership terms."
  },
  {
    "slug": "formula-1",
    "label": "F1",
    "title": "Formula 1 finance",
    "headline": "The business behind the fastest teams.",
    "description": "Formula 1 team finances, commercial distributions, sponsorship, constructor economics and financial regulations.",
    "aliases": [
      "formula-1",
      "f1",
      "formula-one",
      "f1-finance",
      "motorsport",
      "liberty-media"
    ],
    "metrics": [
      {
        "label": "Team revenues",
        "body": "Distinguish commercial sponsorship, championship distributions, owner funding and other income. Team financial statements and series-owner accounts cover different businesses."
      },
      {
        "label": "Financial regulations",
        "body": "Cost-cap calculations can exclude certain spending under applicable rules. Do not equate reported total expenditure with expenditure counted under a regulated cap."
      },
      {
        "label": "Valuation and profitability",
        "body": "A team valuation is an estimate or transaction price, not annual profit. Consider cash flows, facilities, owner investment and the contractual basis of future revenue."
      }
    ],
    "example": "A hypothetical team's €250m income minus €235m of total expenses leaves €15m before any omitted taxes or financing items; that says nothing by itself about cost-cap compliance.",
    "sources": "FIA financial regulations; Formula 1 commercial-rights owner filings; published team statutory accounts."
  },
  {
    "slug": "tennis",
    "label": "Tennis",
    "title": "Tennis finance",
    "headline": "Understand the money behind the tour.",
    "description": "ATP and WTA tournament economics, Grand Slam prize money, sponsorship, athlete costs and tennis participation.",
    "aliases": [
      "tennis",
      "tennis-finance",
      "atp",
      "wta",
      "grand-slam",
      "wimbledon"
    ],
    "metrics": [
      {
        "label": "Prize money",
        "body": "Compare payouts by round and event rather than total tournament prize funds alone. Currency, tax residence and the year of the payout matter."
      },
      {
        "label": "The cost of touring",
        "body": "Travel, hotels, coaches, physiotherapy and equipment can materially reduce an independent player's gross earnings. Sponsorship and support arrangements differ."
      },
      {
        "label": "Tournament and club economics",
        "body": "Separate media rights, ticket income, hospitality and sponsorship from event costs. For local players, compare court fees, membership and coaching."
      }
    ],
    "example": "If a hypothetical player earns €120,000 in prize money and spends €70,000 on tour expenses, €50,000 remains before taxes and other income or expenses.",
    "sources": "Official ATP, WTA and Grand Slam prize-money schedules; tournament financial disclosures; club fee schedules."
  },
  {
    "slug": "boxing",
    "label": "Boxing",
    "title": "Boxing finance",
    "headline": "Fight purses, promotion and pay-per-view economics.",
    "description": "Boxer compensation, event promotion, sponsorship, media rights and the finances of major fights.",
    "aliases": [
      "boxing",
      "boxing-finance",
      "fight-purse",
      "pay-per-view-boxing"
    ],
    "metrics": [
      {
        "label": "Purses and guarantees",
        "body": "Distinguish guaranteed compensation from a share of event income, win bonuses and endorsements. Reported purse estimates are not equivalent to disclosed contracts."
      },
      {
        "label": "Promotion and distribution",
        "body": "Ticket receipts, media fees, sponsorship and pay-per-view proceeds can flow through different entities. Platform fees and promotional costs affect the promoter's share."
      },
      {
        "label": "Net fighter earnings",
        "body": "Training camps, management fees, travel and taxes can materially reduce headline compensation. Avoid treating gross event revenue as a fighter's personal income."
      }
    ],
    "example": "If a hypothetical fighter earns a guaranteed €500,000 and has €100,000 in disclosed camp and management costs, €400,000 remains before tax and any other items.",
    "sources": "Published athletic-commission disclosures where available; official promoter and broadcaster statements; audited public-company filings."
  },
  {
    "slug": "mma",
    "label": "MMA",
    "title": "MMA finance",
    "headline": "The economics of mixed martial arts.",
    "description": "UFC and promotion finances, fighter compensation, events, sponsorship and combat-sports media rights.",
    "aliases": [
      "mma",
      "mma-finance",
      "ufc",
      "mixed-martial-arts",
      "tko"
    ],
    "metrics": [
      {
        "label": "Promotion economics",
        "body": "Distinguish media-rights revenue, event receipts, sponsorship and consumer products from the financial results of a parent company with multiple businesses."
      },
      {
        "label": "Fighter compensation",
        "body": "Separate guaranteed fight pay, any win or performance bonuses, discretionary payments and sponsorship. Full individual compensation is often not publicly disclosed."
      },
      {
        "label": "Event and contract economics",
        "body": "Venue costs, production, distribution arrangements and athlete expenses affect profitability. Distinguish contracted rights from reported estimates."
      }
    ],
    "example": "A hypothetical €50,000 guarantee plus a €25,000 contractual bonus gives €75,000 gross before camp costs, management fees and taxes.",
    "sources": "Promotion and parent-company filings; official event announcements; regulator disclosures where public."
  },
  {
    "slug": "basketball",
    "label": "Basketball",
    "title": "Basketball finance",
    "headline": "Franchise economics and player compensation.",
    "description": "NBA and international basketball finances, salary rules, franchise ownership, broadcasting and the economics of Irish basketball.",
    "aliases": [
      "basketball",
      "basketball-finance",
      "nba",
      "wnba",
      "euroleague",
      "basketball-ireland"
    ],
    "metrics": [
      {
        "label": "League and franchise revenues",
        "body": "Media rights, sponsorship, ticket sales and local commercial deals support teams. League-wide totals are not the same as an individual franchise's receipts."
      },
      {
        "label": "Salary rules",
        "body": "Read the applicable collective bargaining agreement when assessing payroll limits, exceptions and tax mechanisms. Salary cap and actual team spending are distinct measures."
      },
      {
        "label": "Franchise values",
        "body": "A headline franchise valuation differs from a completed sale, owner equity or annual profit. Arena ownership, debt and associated property can change what is included."
      }
    ],
    "example": "For a hypothetical team, €160m of revenue less €110m of player compensation and €40m of other costs leaves €10m before unlisted items and taxes.",
    "sources": "Official NBA and WNBA collective bargaining materials; league releases; documented franchise transactions; Basketball Ireland disclosures."
  },
  {
    "slug": "american-football",
    "label": "NFL",
    "title": "American football finance",
    "headline": "The economics of the NFL and American football.",
    "description": "NFL media rights, franchise revenues, salary caps, contracts, stadium funding and the business of American football.",
    "aliases": [
      "american-football",
      "american-football-finance",
      "nfl",
      "nfl-finance",
      "super-bowl"
    ],
    "metrics": [
      {
        "label": "League and team income",
        "body": "National media distributions and local stadium, sponsorship and merchandise receipts have different economics. Separate shared revenue from local income."
      },
      {
        "label": "Player contracts and salary caps",
        "body": "A headline contract value is not necessarily guaranteed. Signing bonuses, cash payments, cap charges and incentives can follow different schedules."
      },
      {
        "label": "Stadium finance",
        "body": "Separate construction cost from ongoing operating costs, funding contributions, debt service and the economic benefits claimed by project sponsors."
      }
    ],
    "example": "A hypothetical four-year, €40m-equivalent contract with €15m guaranteed should not be described as €40m of certain player income. Contract terms determine what is payable.",
    "sources": "Official NFL and NFLPA bargaining documents; published team financial statements where available; stadium financing records."
  },
  {
    "slug": "business",
    "label": "Business",
    "title": "Sports business and investing",
    "headline": "The companies, owners and capital behind sport.",
    "description": "Sports media, equipment companies, sponsorship, venue investment, club ownership and cross-sport financial analysis.",
    "aliases": [
      "sport-business",
      "sports-business",
      "sports-investing",
      "sport-investing",
      "sports-industry",
      "sports-media",
      "sports-equipment"
    ],
    "metrics": [
      {
        "label": "Listed sports companies",
        "body": "Assess the company's actual reporting segments, margins, cash flow and debt rather than assuming that a popular sport guarantees strong shareholder returns."
      },
      {
        "label": "Ownership and transactions",
        "body": "Distinguish enterprise value from equity value, a minority investment from a full acquisition, and headline valuation from the cash actually paid."
      },
      {
        "label": "Participation and infrastructure",
        "body": "Equipment, facilities, media, technology and events have different business models. Recurring revenue, customer retention and capital intensity affect their economics."
      }
    ],
    "example": "If a hypothetical sports business has an enterprise value of €120m and €30m of net debt, implied equity value is €90m, before transaction-specific adjustments.",
    "sources": "Audited annual reports; exchange and securities filings; official transaction announcements; published sports funding records."
  }
,{
  "slug": "darts",
  "label": "Darts",
  "title": "Darts finance",
  "headline": "The money behind the oche.",
  "description": "World Darts Championship prize money, player earnings, professional rankings, sponsorship and the economics of the PDC tour.",
  "aliases": [
    "darts",
    "darts-finance",
    "pdc",
    "world-darts-championship",
    "order-of-merit"
  ],
  "metrics": [
    {
      "label": "Tournament prizes",
      "body": "Compare the entire tournament purse with the individual prize at each finishing position. A player's gross prize money is not the same as income after expenses."
    },
    {
      "label": "Money-based rankings",
      "body": "Eligible prize money can determine ranking positions. Check which events count and the rolling period in the current PDC ranking rules."
    },
    {
      "label": "Professional expenses",
      "body": "Travel, hotels, entry fees where applicable, equipment, coaching, management and tax may reduce the income available to a touring player."
    }
  ],
  "example": "If a hypothetical player wins £80,000 of gross prize money and spends £25,000 on touring and other professional costs, £55,000 remains before taxes and other income or expenses.",
  "sources": "Official PDC prize fund schedules, ranking rules, tournament results and player profiles."
}
]''')
SPORT_CATEGORY_BY_SLUG = {category["slug"]: category for category in SPORT_CATEGORIES}
SPORT_FINANCE_TAGS = frozenset({"sport-finance", "sports-finance", "football-finance",
                                "sport-business", "sports-business", "sport-economics",
                                "sports-economics", "gaa-finance", "rugby-finance",
                                "golf-finance", "f1-finance", "tennis-finance",
                                "boxing-finance", "mma-finance", "basketball-finance",
                                "american-football-finance", "nfl-finance", "darts-finance"})


def sport_category_for(pillar, tags, explicit=""):
    """Match only finance coverage; explicit category takes precedence."""
    if explicit:
        if explicit not in SPORT_CATEGORY_BY_SLUG:
            raise ValueError(f"Unknown sport_category: {explicit}")
        return explicit
    tags = {str(tag).lower().strip() for tag in tags}
    if pillar != "sport" and not SPORT_FINANCE_TAGS.intersection(tags):
        return ""
    # Specific sports precede the general cross-sport Business category.
    for category in SPORT_CATEGORIES:
        if set(category["aliases"]).intersection(tags):
            return category["slug"]
    return "business"


def sport_article_url(pillar, slug, canonical_path="", sport_category=""):
    """Explicit category on new sport files creates nested URLs; retain legacy URLs."""
    if sport_category and sport_category not in SPORT_CATEGORY_BY_SLUG:
        raise ValueError(f"Unknown sport_category: {sport_category}")
    if canonical_path:
        return canonical_path
    if pillar == "sport" and sport_category:
        return f"/sport/{sport_category}/{slug}/"
    public_pillar = "life" if pillar == "happiness" else pillar
    return f"/{public_pillar}/{slug}/"
