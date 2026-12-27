# Paid strategy one-pager

One page per company per quarter, all paid channels together. It says where we are going and which campaigns run. Fixes to running campaigns go in the change list, and the detail of one campaign goes in its brief.

Save it as `clients/<company>/projects/strategy/strategy-one-pager-<quarter>.md`, for example `strategy-one-pager-2027-q1.md`. write-campaign-brief reads the newest one.

How to fill it:
- One line per cell. Write "open" when the answer is missing, never an invented number.
- One row per awareness level and segment you target. The same two columns start sections 2 to 7, so a row can be followed from audience to campaign.
- Fill the "when we act" table with "When to act", at the end of this page. Its lines are recommendations, not automatic rules.

## Blank

# [Company] paid strategy, [quarter]

### 1. Business goals
| Business goal | Business outcome KPI | Today | Target | By when | Leading KPI |
|---|---|---|---|---|---|
| | | | | | |

### 2. Audience
| Awareness level | Segment | Company (size, market) | Person |
|---|---|---|---|
| Problem Aware / Product Aware / Conversion | | | |

### 3. Offer
| Awareness level | Segment | Offer | Where it leads (page, form, or none) |
|---|---|---|---|
| | | | |

### 4. Creative
| Awareness level | Segment | Concepts to test |
|---|---|---|
| | | |

### 5. Measurement
| Awareness level | Segment | Optimisation signal | Leading KPI | Today | Target | Where we read it |
|---|---|---|---|---|---|---|
| | | | | | | |

When we act, agreed before we spend and read daily from day 2:

| Campaign | Good looks like | We step in when | We add money when |
|---|---|---|---|
| | | | |

### 6. Channels and budget
| Awareness level | Segment | Channel | % Budget | Why |
|---|---|---|---|---|
| | | | | |

### 7. Campaigns
| Awareness level | Segment | Channel | Campaign | Budget a month | Status |
|---|---|---|---|---|---|
| | | | | | keep / change / launch / stop |

---

## When to act
**In short:** read every campaign daily from day 2, and act the day something is clearly wrong. The numbers below are starting points for a recommendation, not rules that wait or fire by themselves.

1. **Read daily from day 2.** The first days show if it works at all: is it spending, are the ads approved, do clicks reach the page, does a test conversion arrive. Fix any of these the same day. [ours]
2. **One bad week is enough to act.** Find the cause the same day: tracking, spend, clicks, the page, one ad, lead quality. Then recommend the smallest fix that solves it. Never wait for a second bad week to look. [ours]
3. **Say how sure we are.** Every recommendation gives the number, the count behind it, the likely cause, and sure, likely or a guess. With few results (under `min_conversions` in the channel file), show the count next to the cost and check whether late conversions are still to come. A low count changes how big the move is, not whether we look. [ours; late conversions and small samples: Corey Haines, audit guardrails]
4. **Match the move to the evidence.** Broken or spending on nothing: stop it today. Worse, with a clear cause: fix the cause. Worse, with no clear cause and few results: make a small change you can undo, and look again tomorrow. [ours]
5. **Add money** when the CRM shows SQLs at a cost we like, never on the ad platform's numbers alone. [ours] Good signs to look for:
   - Google: the campaign loses visibility to budget. [ours]
   - LinkedIn: the ads reached under 25% of the audience in 30 days. [Ivan Falco, scaling strategy]
   - Steps of about 20% are a safe start. [Corey, Meta decision system] Go faster when the evidence is strong, and take it back when cost per SQL jumps. [ours]

A person approves every change. No target yet? Write "open", and judge on the trend and the lead quality.

## Where each part comes from
- **Francisco's own strategy, measurement and campaign plan pages**: the sections and their order, awareness levels and segments, one row per campaign, and the three levels of measurement. The platform trains on the optimisation signal, the leading KPI guides people, the business outcome proves impact.
- **Corey Haines**, [marketingskills](https://github.com/coreyhaines31/marketingskills) (MIT): targets written as from X to Y, so Today sits next to Target (marketing-plan, `measurement-framework.md`). The parts of "When to act" marked with his name (ads, `meta-decision-system.md` and `audit-guardrails.md`).
- **Ivan Falco**, [ads-skills](https://github.com/ivangfalco/ads-skills) (MIT + Commons Clause): the LinkedIn reach condition, from `scaling-strategy.md`.
- **MarketerHire**, [Paid Acquisition Strategy](https://marketerhire.com/blog/paid-acquisition-strategy) (June 2026): a check that the page covers the usual parts of a strategy.
- **Ours, no outside source**: "Where it leads", "Where we read it", the keep / change / launch / stop labels, and everything marked [ours].
