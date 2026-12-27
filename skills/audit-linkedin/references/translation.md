# audit-linkedin - translation list

Each source's own term, then the paid-os term LinkedIn tools use (audit-linkedin, report-linkedin, write-campaign-brief, build-campaign, decide-weekly-changes). Falco's original stays unchanged in `original-falco/`.

## LinkedIn's own renaming (Campaign Manager, 2025)
- campaign group -> campaign
- campaign -> ad set
- creative -> ad
- Campaign Manager -> the ad account (exports from Campaign Manager)
- objective (set on the old campaign) -> objective, set on the ad set; the campaign name carries it too
- Lead Gen Form -> Lead Gen Form (the form); its result -> leads
- Website conversions (objective) -> Website conversions, judged on CRM SQLs

## Ivan Falco (linkedin-ads, in original-falco/)
- campaign group -> campaign; campaign -> ad set; creative -> ad (old names throughout)
- Essential / Preferred / Optional -> the same three priorities; result per check pass, warn, fail or unknown (audit-google's format)
- 35-point audit -> the LinkedIn checks (only the ones exports or linkedin.md can settle; the rest read unknown)
- audience penetration -> penetration = reach / audience size, over 30 and 60 days
- "increase budget" (30-day under 25% or 60-day under 40%) -> raise budget (a draft, never applied)
- weekly demographic audit -> who you paid for (the demographics section of the weekly read and the audit)
- negative filtering of titles -> title exclusions (a draft list the user applies by hand; LinkedIn has no upload file)
- results / key results -> results, on the ad set's own objective; the CRM is the judge
- CPL -> cost per lead (LinkedIn's count) and cost per CRM lead (the CRM's count), always both
- TOF / MOF / BOF, 5-Stage Demand Engine -> funnel stage as in context.md (awareness levels), named in the campaign name
- prospecting -> cold; retargeting -> warm (website visitors, engagers, form openers)
- ad fatigue -> fatigue, read per ad set and per ad: the last 2 weeks 20%+ under the 4 weeks before them, each week on its own (2 bad weeks in a row) AND a change 20+ points worse than the rest of the account over the same weeks; if the rest of the account also fell 20%+ and the line is not clear of it = account-wide drop (season or market), not fatigue; otherwise one or both signals = watch; under 6 weeks of data = too young; per ad, under 30 clicks a week in the 4 weeks before the last 2, the drop and gap still print, marked "direction only, too few clicks to call": it can be named, never a FIX call on its own. Frequency only supports the read. Falco says "declining CTR over 2+ weeks"; the comparison with the 4 weeks before is ours.
- ads launched more than 3 months ago -> ad age, flagged at 3+ months
- TLAs (Thought Leader Ads) -> thought leader ads (knowledge in advise-ads, not built)
- campaign plan, media plan -> brief (write-campaign-brief)
- 8-part launch checklist -> launch check (build-campaign)

## Our own LinkedIn terms
- LinkedIn's facet names in the exports (Job function, Job seniority) -> job function, seniority
- Include in LinkedIn / Leave out in LinkedIn -> the audience table in linkedin.md, one per ad set
- people who don't know us -> cold; people who already know us -> warm
