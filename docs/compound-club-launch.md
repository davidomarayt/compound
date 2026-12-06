# Compound Club launch and attribution

## Website signup
All website placements use the same publication, affirmative consent checkbox and Beehiiv API. The backend sets single opt-in (`double_opt_override: "off"`) and requests the welcome email. Existing unsubscribes are not silently reactivated. The server returns only the subscription status, never the email address or subscriber ID. Its rate limiter is best-effort per function instance, not distributed.

PIA readers receive a tailored invitation covering verified launch milestones, provider announcements, fees and weekly financial news. Keep the PIA update section in the weekly newsletter; only announce confirmed changes with links to the PIA centre and provider tracker. This is the same free newsletter, not a second mailing list.

## Beehiiv welcome email
Dashboard > Settings > Emails > Preset Emails > Configure Welcome Email. Use this copy and save, then enable the welcome email toggle. Retain the Beehiiv unsubscribe footer and do not add a separate duplicate welcome automation.

Subject: Welcome to The Compound Club
Preview: Your weekly guide to smarter money decisions in Ireland.

Welcome to The Compound Club.

You’re now part of a community of readers looking to make better financial decisions in Ireland.

Every week, we’ll share:
- The Irish financial news that matters.
- Investing insights and practical guides on tax, pensions and property.
- Updates on Personal Investment Accounts, including the launch, providers and published fees.
- Selected financial offers and exclusive content, with any sponsorship clearly labelled.

While you wait for our first regular issue, planned for January 2027, explore:
- [Personal Investment Account centre](https://compound.ie/pia/)
- [PIA calculator](https://compound.ie/pia-calculator/)
- [Compound interest calculator](https://compound.ie/compound-interest-calculator/)
- [Where's My Money?](https://compound.ie/wheres-my-money/)
- [All free calculators](https://compound.ie/tools/)

Good things build on each other.

David
Editor, Compound.ie

General information, not personalised financial advice. You can unsubscribe at any time.

## Attribution
Beehiiv native UTM fields:
- source: compound.ie
- medium: website
- campaign: compound_club_general, compound_club_pia, compound_club_mortgages, compound_club_pensions, compound_club_tax, compound_club_investing
- content: home, article, tool, popup, club, inline

Filter for active subscriptions in Beehiiv; accepted requests and existing subscribers are not necessarily new active subscribers. No raw path, health category or email address goes into GA4 event parameters.

GA4 Admin > Data display > Custom definitions > Create custom dimension:
- Club placement | Event | club_placement
- Club topic | Event | club_topic
- Club subscription status | Event | club_subscription_status
- Club popup trigger | Event | club_trigger

Track club_signup_accepted, club_popup_view, club_popup_dismiss. The accepted event is not a unique-subscriber count. Use Beehiiv active subscriber counts for the primary KPI, and GA4 consented events to compare placements.
