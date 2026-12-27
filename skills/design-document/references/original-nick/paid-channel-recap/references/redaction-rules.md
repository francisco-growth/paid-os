# Stakeholder-Safe Redaction Rules

The recap is designed to be forwarded directly to a client, partner, or other external stakeholder. Everything that goes in must pass the "would this leak our internal economics or strategy?" check.

If the recap is for an internal audience only, the user can flip the skill to internal mode and skip redaction.

## ALWAYS redact (default external mode)

| Item | Why | What to show instead |
|---|---|---|
| Absolute paid spend ($ amounts) | Reveals internal budget posture | Show ratios (CAC, ROAS, share %) without the dollar denominator |
| Margin %, gross profit $, COGS | Not the stakeholder's business | Omit entirely |
| Cash refund dollars | Competitive signal | Show refund rate % only |
| Internal campaign names | Reveals your ad-strategy taxonomy | Rename to human role: "Branded Search — Featured Slot", "Cross-Sell Retargeting", "Brand Defense" |
| Account-level impression share, search lost IS | Reveals budget posture | Omit |
| Other clients' / products' names in search-term data | Leaks other accounts' data | Filter out any search term that doesn't mention this subject's slug or the named category |
| MCC / customer_id / ad-account numbers | Internal infrastructure | Omit |
| Internal Slack channel names | Internal process | Omit |
| Audience segment internal labels (e.g., "Tier 1", "Tier 3") | Reveals segmentation strategy | Say "1st-party customer segments" or "lookalike of buyers" |
| Specific email subject lines from owned-channel boosts | Trade secret | OK to say "email drove X sessions / Y% CVR"; omit specific subjects |

## ALWAYS keep

- Gross revenue and order/invoice count (stakeholder earned this, they should see it)
- Refund rate %
- Paid-channel purchase counts (by channel)
- CAC per channel (derived from spend, but stakeholders reasonably ask for it)
- ROAS per channel
- CTR, CVR, Click→Purchase ratios
- Geographic CVR breakdowns
- Creative media URLs — videos and images (already public on Meta Ad Library)
- Search terms with clicks, conversions, revenue
- Scaling recommendations

## Gray-area decisions

**Exposing internal ad-name identifiers** (e.g., `ad_45291`) — OK to expose. These are internal but mean nothing to anyone outside the account. They're useful as unique identifiers when the stakeholder wants to ask about specific creatives.

**Exposing specific ad sets** — OK for context (showing whether you used lookalikes, broad targeting, retargeting), BUT rename any internal tier or segment language to generic terms.

**Exposing organic search performance** — OK. It's an outcome, not a trade secret.

**Exposing exact Google Ads campaign names** — REDACT. Rename to role labels like "Branded Search — Category Slot", "Competitor Conquest", "Cross-Sell Retargeting".

## Tone guidance

Write as if you're a sophisticated account manager explaining findings honestly without revealing internal mechanics. Use phrases like:

- "1st-party customer audience" (not the internal tier name)
- "Featured deal search slot" (not the campaign name)
- "Branded retargeting" (not the Demand Gen campaign with the long internal name)

## When in doubt

Err on the side of redacting. The stakeholder asked for insights, not a full open-book accounting. If they want more, they can ask — and you can answer ad-hoc instead of putting it in a shareable artifact.

## Switching to internal mode

If the user says "this is internal, include spend" at the start, the skill should:
1. Keep absolute spend columns in tables
2. Show margin if the user provides it
3. Keep internal campaign names
4. Still rename audience segments to readable labels (because readability is good regardless)
