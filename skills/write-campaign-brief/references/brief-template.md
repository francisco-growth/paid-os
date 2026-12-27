# Brief template

One line per field. Write "open" when the answer is missing. Mark a reasonable guess (inferred).

```markdown
---
type: campaign-brief
campaign: <name>
channels: [<channel>]
status: draft
owner:
approved_by:
approved_on:
dates: { start: "", end: "" }
---

# <Campaign in plain words>

**Target [audience] with [offer] in [channel].**

## Snapshot
| Field | Decision |
|---|---|
| Business goal | |
| Business result (KPI) | <one, and where it is counted> |
| Today | <number, source> |
| Target | <number, by date> |
| Total budget | |
| Timeline | |
| Why this campaign now | <what the last result, audit or strategy says> |

## Audience
| Field | Decision |
|---|---|
| Segment | <company size, market, person> |
| Awareness level | Problem Aware / Product Aware / Conversion |
| Leave out | <customers, employees, people already in a sales conversation, others> |
| Size | <number, source, or open> |

## Offer and message
| Field | Decision |
|---|---|
| Offer | <what they get> |
| Why they would take it | <in their terms> |
| Main message | <one sentence> |
| Creative concepts | <the ideas to test, one line each> |
| Proof | <number, customer or quote, with source, or "none yet"> |

## Journey
| What they see | Where they land | Button | Next step | What sales does with the lead |
|---|---|---|---|---|
| | | | | <who, how fast, what action> |

## Setup
<The channel's table, from its reference file. Then any launch-day task, with an owner.>

## How we judge it
| Level | What | Target | Where we read it |
|---|---|---|---|
| Event the platform learns from | | | |
| Leading KPI, read every week | | | |
| Business result | | | |

Expected results: <budget / expected cost per result = results a week or month, against what the platform needs>

| Rule | If | Read | Then we recommend |
|---|---|---|---|
| Stop or fix | <over the last 7 days, or the spend so far on one ad> | every day from <day 2 of the campaign> | |
| Scale | <SQLs in the CRM and their cost, since launch> | every day from <day 2 of the campaign> | |

## Notes
- **Assumptions:**
- **Dependencies:**
- **Risks:**

## Check
| # | Question | Yes or no | Why |
|---|---|---|---|

## Sources
- <file, date, what it supports>
```
