# Google account architecture: which campaigns should exist

Francisco's own rules. Read with Corey Haines' intent ladder and bidding table (`${CLAUDE_PLUGIN_ROOT}/skills/advise-ads/references/google-search-playbook.md`).

## Which campaigns should exist
| Situation | Campaign to add | Why |
|---|---|---|
| Prospects search for the problem or the category | Non-brand Search (the capture layer) | Search holds the clearest intent signal in B2B |
| Buyers compare against competitors | Competitor Search, with a real comparison page | Catches evaluation-stage demand; only works when the offer and page can win the comparison |
| Brand demand exists, or competitors bid on the brand | Brand Search | Protects branded traffic; low incremental lift, reads better than it is |
| Meaningful site traffic exists | Remarketing on Search (RLSA) | Converts returning high-intent visitors; small audiences in B2B |
| Search demand limits growth | Demand creation (YouTube, Demand Gen) | Reaches buyers before they search; attribution is late |
| Strong conversion signals and creative assets exist | Automation (Performance Max) | Reach across Google's inventory; less control, easy to misuse on weak B2B signal |

## Structure
- Separate campaigns where intent differs: brand from non-brand, competitor from category, cold from remarketing. Not by keyword list.
- Do not over-segment: consolidate when conversion volume is low, intent is similar, or bidding needs more data. In B2B SaaS, signal density beats control.
- Grow in order: Search capture first, then remarketing, then demand creation, then automation. A layer is added only when real data supports it.

## Signal
- Google optimises best on the latest event in the funnel that still has enough volume and arrives fast enough.
- Rule of thumb: about 30-50 conversions per campaign a month (10-15 a week). In B2B that is often out of reach, so aim for at least about 15-30 a month per campaign, or optimise on an earlier event.
- A campaign under 15 lead conversions a month is flagged in the brief, with the fix in order: fewer campaigns or ad groups, more budget, an earlier lead action.
