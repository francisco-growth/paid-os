# Signals playbook - which event the ads learn from

**In short:** bid on the event closest to revenue that has enough volume and happens within about 7 days of the click. Give every event a value. When volume is low, fix the structure first, then move to one earlier event. Send the CRM stages back, tracked but not bid on.

Opened by set-up-tracking (which events to build, with which values) and write-campaign-brief (which event the campaign bids on). How to build an event and get it to the platform is in set-up-tracking, not here.

Each rule ends with its source. **[Judgement]** means our own call, with no source behind it. Links checked Dec 22 2026.

Two words used all through:
- **Primary**: Google bids on it.
- **Secondary**: Google tracks it, the campaign does not bid on it.

## 1. Which event to bid on

Pick the event furthest down the funnel that passes all three tests:
1. **Volume**: on Google, 30 a month to move to a later event, and 15 to stay on the one you have. On Meta, about 50 a week per ad set. **[Judgement, built on section 3]**
2. **Speed**: it happens soon after the click, ideally within 7 days. [Google, high-quality leads](https://support.google.com/google-ads/answer/13489421)
3. **Truth**: when it goes up, customers go up. If the event gets cheaper and pipeline does not move, change the event, not the ads. (advise-ads, `b2b-paid-playbook.md`, Leading vs. lagging signals)

For most B2B SaaS that is demo booked or signup completed. **[Judgement]**

One campaign bids on one stage of the funnel. Google says to avoid goals from multiple stages (same page as test 2). Build each stage as its own event all the same. [Google, offline import FAQs](https://support.google.com/google-ads/answer/10029210)

## 2. What each event is worth

**Formula:** average deal size x (customers won / people who reached that step). Use 12 months of CRM data. [Hellyeah, a vendor blog: use the formula only](https://www.hellyeahai.com/blog/value-based-bidding-b2b-leads)

Work it out once per company size, because deal size and win rate both change with it. Split where the client's own deals split, not at a standard number. **[Judgement]**

Example with invented numbers: average deal EUR 3,000 for small companies and EUR 15,000 for large ones, with the same win rates to keep it simple.

| Event | Become customers | Value, small | Value, large |
|---|---|---|---|
| Demo booked | 10% | 300 | 1,500 |
| Qualified lead | 20% | 600 | 3,000 |
| Opportunity | 40% | 1,200 | 6,000 |
| Closed won | - | Deal value | Deal value |

- **Before the form** (demo click, pricing visit) the company size is unknown, so each event gets one value for everyone. Same formula, so it comes out low. These clicks are tracked as secondary, because a click is intent, not an outcome. (set-up-tracking, Step 2) The one exception is the last resort in section 4.
- **Few deals**: under about 20 customers won in a size, use one win rate for all sizes and change only the deal size. **[Judgement, from the small counts rule in the README]**
- **No deal data yet**: leave the value blank and bid on the number of conversions. Never invent a value for a client. (README, Rules that hold everywhere)
- Values need to differ: Google asks for 2 or more different values above zero. [Google, value-based bidding](https://support.google.com/google-ads/answer/14792795)
- Recalculate twice a year, or when pricing changes. **[Judgement]**

### Can the value be dynamic?
Yes, but it depends on where the event comes from:
- **On the website**: yes. When the form asks for company size, the tag sends the value for that size with the event. The simplest place to start. **[Judgement]**
- **From HubSpot's own Google sync**: no. Each stage sends one fixed value, and the option to use the deal amount is gone. [HubSpot](https://knowledge.hubspot.com/ads/create-and-sync-ad-conversion-events-with-your-google-ads-account)
- **From HubSpot with a custom setup**: yes. A developer sends the value per lead or per deal through a workflow (same page). Since June 15 2026, new offline imports to Google go through its Data Manager API. (Fiera, `tracking-y-gclid.md`)

### Expert level: progressive value signals
One event whose value rises the further a person gets in the demo form. Someone who answers the qualifying questions but never books still tells the platform more than a blank.

Part of what the industry calls signal engineering: shaping the data the ad platforms learn from. Values built on deal size and the chance of closing, and adjusted by company size, are common practice. [Hightouch, a vendor blog](https://hightouch.com/blog/signal-engineering-new-frontier-ad-performance) Putting the steps into one event is our own judgement; we found no public source for it. **[Judgement]**

Same formula and deal sizes as above, invented numbers, with 3 small companies for every large one:

| Furthest step reached | Become customers | Value, small | Value, large |
|---|---|---|---|
| Email left (size unknown, average deal EUR 6,000) | 2% | 120 | 120 |
| Qualifying questions answered | 4% | 120 | 600 |
| Demo booked | 10% | 300 | 1,500 |

How we use it (all **[Judgement]**):
- **When**: the form has several steps, few people finish, and company size says a lot about revenue. Get the simple values above working first.
- **Sending**: once per person, with the value of the furthest step, when the form is finished or abandoned. The client's developer sets the timing.
- **Reading**: the value shows which campaigns bring people who get further and fit better. This works without bidding on it: keep the event secondary.
- **Bidding, optional**: bid on its value, never on the count, because the count includes unfinished forms. Then it is the only primary event for that form. It mixes steps, so it goes beyond Google's advice to bid on one stage (section 1).
- **Results**: keep booked demos as their own event, and report and judge on that one.

## 3. Volume numbers

**A minimum and a recommendation are different things.** On Google, 15 lets you use a return target, and 30 is where specialists say automated bidding works well.

| Platform | Number | What it is |
|---|---|---|
| Google, Target ROAS (value bidding with a return target), Search | 15 in 30 days, on the conversion being bid on | **Requirement** to use it. [Google](https://support.google.com/google-ads/answer/6268637) |
| Google, value bidding in general | 15 a month across the account | **Recommendation** before switching to it. [Google](https://support.google.com/google-ads/answer/14792795) |
| Google, Maximize conversion value with no target, Search | None stated | You can turn it on below 15. [Google](https://support.google.com/google-ads/answer/7684216) |
| Google, Target CPA (a target cost per conversion) | No minimum | Can start with no history. [Google](https://support.google.com/google-ads/answer/6268632) |
| Google, any automated bidding | 30 a month good, 50 ideal | **Specialists' recommendation**. [Vallaeys, Optmyzr, and Walker, in Search Engine Journal](https://www.searchenginejournal.com/hard-truths-about-ppc-insights-from-last-years-best-debates/563955/) |
| Google, judging results | 30 (50 for Target ROAS) | **Recommendation** for the period you judge. [Google](https://support.google.com/google-ads/answer/7065882) |
| Meta, leaving the learning phase | About 50 results in a week, per ad set | What usually happens, in Meta's words. [Meta](https://www.facebook.com/business/help/112167992830700) |
| Meta, value bidding on website events | 100 events with 5 different values in 14 days | **Recommended** by Meta. [Meta](https://www.facebook.com/business/help/571188993373447) |
| Meta, bidding on a CRM stage | 200 leads a month, stage reached within 28 days by 1-40% of leads | **Fit checklist**, Instant Forms only. [Meta](https://developers.facebook.com/docs/marketing-api/conversions-api/conversion-leads-integration) |

LinkedIn has its own bar, 10 results a week per ad set (Falco), in write-campaign-brief.

## 4. Low volume on Google

Count the campaign's conversions over the last 30 days on the event it bids on. Campaigns that bid on the same event can pool what they learn, so also look at them together before changing the event. (Vallaeys, section 3)

| Conversions a month | What to do | Bidding with no values | Bidding with values |
|---|---|---|---|
| **30 or more, stable** | Keep the event. Set a target near the last 30 days' actual result. | Target CPA | Target ROAS |
| **15 to 30** | Keep the event, no target. | Maximize conversions | Maximize conversion value |
| **Under 15** | Fix it in this order: 1. combine ad groups, or campaigns of the same theme (never brand with non-brand), 2. add budget, 3. switch to one earlier lead action, such as demo form sent instead of demo booked. | Maximize conversions | Maximize conversion value |

Bands and the "no values" column are Corey Haines' (advise-ads, `google-search-playbook.md`). "No target under 30" and the order are write-campaign-brief's. The "values" column under 30 is ours, because Google states no minimum there. **[Judgement]**

- **Last resort: demo clicks.** Only when steps 1 to 3 are done and no lead action reaches 15 a month, bid on demo clicks. Pricing visits stay secondary. Name it in the brief as a last resort, add the click to `lead_actions` in the client's google.md with that note, judge the campaign on CRM leads, and go back to a lead action as soon as one reaches 15 a month. **[Judgement]**
- **Judge a target on 30 conversions**, even if that takes longer than a month. (Google, section 3) Weekly kill and scale rules follow the brief (`min_conversions`).
- **Switch, don't add.** The earlier event replaces the current one as primary, and the current one becomes secondary. Two stages together can count one person twice, and the cheap one can steer the bidding. **[Judgement, in line with Google's advice in section 1]**
- **Switch back** from one lead action to a later one when the later one has had 30 conversions in 30 days. **[Judgement]**
- **After any switch**, allow 1 to 2 conversion cycles (the usual time from click to conversion) before judging. [Google](https://support.google.com/google-ads/answer/11461796)
- **Vallaeys goes further.** He says that for small accounts, earlier events are the only way to get enough data, softer ones included (section 3). We use a click only as the last resort above. **[Judgement]**

### Search Journey Awareness: why the secondary events matter
Google's Search bidding now also learns from the events you do not bid on. A campaign with few demos still learns from demo clicks and qualified leads, without bidding on them. Everything here is from [Google's page](https://support.google.com/google-ads/answer/18867814).

- **On by itself**: there is no switch and nothing to opt in to.
- **Where**: Search campaigns, and the Search part of Performance Max, with automated bidding.
- **No minimum volume** for the secondary events.
- **What to do**: track every step, early and late. Make the deepest goal primary, keep the early ones secondary, and do not remove events.
- **Goal category**: put each event in the right one. The "Default" category is not supported.
- **Speed**: events within 7 days of the click work best.

"Deepest goal" still has to pass the three tests in section 1. **[Judgement]**

### Low volume on Meta
An ad set bids on one event. Under about 50 results a week, in this order: fewer ad sets, more budget, one earlier event. (write-campaign-brief, Signal per ad set)

## 5. Which CRM stages to send back

| Stage | Send it? | On Google |
|---|---|---|
| Qualified lead | Yes, with a value | Secondary. Make it primary once it passes the three tests in section 1 (30 a month) |
| Opportunity | Yes, with a value | Secondary |
| Closed won | Yes, with the deal value | Secondary |
| Lost or disqualified | No | Not an event. Use it as an exclusion list |

The secondary settings are our starting point. **[Judgement]** So is excluding lost leads: platforms have no negative conversion.

**Google**
- Upload daily if possible. The click ID lasts 90 days, or 63 with enhanced conversions for leads (matching on email or phone), so deals that close later are not matched. [Google](https://support.google.com/google-ads/answer/10029210)

**Meta**
- Meta's goal for CRM stages (conversion leads) is for Instant Forms only (section 3). For website leads, a stage counts only if it happens within 7 days of the click, and it still needs about 50 a week per ad set, which is rare in B2B. (set-up-tracking, `server-side.md`)
- HubSpot's own sync of lifecycle stages covers lead generation campaigns only, so stages of leads from website campaigns are not sent. [HubSpot](https://knowledge.hubspot.com/ads/create-and-sync-ad-conversion-events-with-your-meta-ads-accounts-using-metas-conversion-api)
- Send each stage change within 7 days of it happening. One older event makes Meta reject the whole batch. [Meta](https://developers.facebook.com/docs/marketing-api/conversions-api/parameters/server-event)
- One event per stage, with email, phone and click ID. (Falco, `meta-capi-and-events.md`)

## 6. Google setup traps

From Fiera's `google-ads-bidding-measurement` skill ([Fiera](https://fiera.digital), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), translated and shortened). Each was seen in only a few accounts, so check yours first:
- **One event behind a goal.** If a goal has a single primary event and that event breaks, the campaign bids on nothing. Check its weekly count.
- **The same action counted twice.** An old event and a GA4 import can run side by side. Compare monthly counts by conversion action ID.
- **A target with a limited budget.** Since Aug 17 2026 Google bids up to the target even when the budget is limited. A loose target now gets fewer conversions for the same budget: set it near the recent actual result, or remove the target.

From Google:
- **Primary and secondary apply to the account goal**, so a change reaches every campaign that uses it. To change one campaign only, use a custom goal: anything inside it is bid on, secondary events included. Google calls custom goals advanced and does not recommend them in most cases. [Google](https://support.google.com/google-ads/answer/10995103)

## What to write down for each event
For set-up-tracking's plan and the client's channel file: event name, source (website or CRM), value per company size, primary or secondary on Google, bid on or not on Meta, conversions a month.
