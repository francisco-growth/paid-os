---
name: scan-competitor-ads
description: Competitor ad teardown for a B2B SaaS company from public ad libraries (Meta Ad Library first, LinkedIn Ad Library, Google Ads Transparency). Finds messaging patterns, offers, formats and the gaps nobody is using. Use for week-one competitive intel, campaign planning, creative inspiration, or as a prospecting asset.
---

# scan-competitor-ads

Adapted from thatrebeccarae/claude-marketing `competitor-ads-analyst` (MIT, Rebecca Rae Barton), with awareness stages and hook types from my own playbooks plus a B2B lens.

## Before starting
Read `clients/<company>/wiki/context.md` (run update-client-context first if it does not exist). Need: ICP, competitors, offers.

## Input
Ads collected from the ad libraries for 3-5 competitors, last 60-90 days. No client account access needed.

| Platform | URL | Access |
|----------|-----|--------|
| Meta (Facebook/Instagram) | facebook.com/ads/library | Free, public |
| LinkedIn | linkedin.com/ad-library | Rebecca's skill says an account is required, verify on first use |
| Google Ads | adstransparency.google.com | Free, public |

How to get the ads, depending on what is needed:
- **Volume (text and images): Firecrawl.** `firecrawl scrape "<ad library page URL>"` returns the ad text, headline, CTA, landing page, start date and Library ID for every ad on the page. Add `--screenshot --wait-for 6000` to also see the creatives and formats (about 5 ads per screenshot). Best for text and static images. Needs `firecrawl login`.
- **Video: Firecrawl only shows the first frame**, so the first-3-seconds hook cannot be judged. For the ads that matter, watch them in the Ad Library, or use an ad-saving tool (Magic Library, Foreplay, Atria; not evaluated), and add notes or files to `projects/audits/competitor-ads/`.
- **Manual:** paste copy and screenshots into `clients/<company>/projects/audits/competitor-ads/`.
- Before scraping for a client, check Meta's terms on the Ad Library.

## Steps
1. **Scope**: competitors (3-5 companies), timeframe (last 30, 60 or 90 days), platforms (which ad libraries), focus (messaging, creative format, audience targeting, or all).
2. **Extract**: per ad - headline, primary text, CTA, format, landing page, active date range (if visible), platform and placement.
3. **Categorise** each ad:
   - Awareness stage: problem aware / product aware / conversion
   - Hook type, by stage:
     - Problem aware: symptom, cost of inaction, job to be done, benchmark/myth/enemy
     - Product aware: mechanism, feature-to-outcome, objection handling, comparison, case study, ROI, demo preview
     - Conversion: offer, risk reversal, proof-first, process clarity, urgency, incentive
   - Format: static image; video (short <15s, medium 15-60s, long >60s); carousel; UGC-style; before/after; screenshot/product demo; testimonial quote card; data/stat visualization
4. **B2B lens** (the part generic skills miss), per ad:
   - Offer: educational (report, benchmark, guide, webinar), evaluation (demo video, case study, comparison, ROI calculator), action (demo, trial, pricing, audit), or none.
   - Stage fit: flag mismatches between stage and CTA. A problem-aware ad pushing a demo, or a conversion ad with a vague CTA, is a finding.
   - ICP signal: does the ad name a role, company size or industry, or is it generic?
   - Proof: named customer, number, logo, analyst quote, none.
   - Lead quality signal: does the ad filter (price, company size, "for teams of...") or invite everyone?
5. **Analyze patterns**:
   - Pain point frequency: which problems appear most across competitors?
   - Message clustering: are competitors saying the same things?
   - Format preferences: which creative types are most used?
   - Offer mix: which offer types (educational, evaluation, action) each competitor uses.
   - Positioning map: where does each competitor sit on key dimensions?
   - Gaps: what messages or angles are no competitors using?
6. **Output**: choose one per run, default is the competitive report. Save to `clients/<company>/projects/audits/competitor-ads-<YYYY-MM-DD>.md`.
   - Competitive report: 3 headline findings, a profile per competitor (primary message, pains, offers, formats, ad count), pattern tables, gaps and opportunities, 3 recommendations each tied to a finding and kept separate from observation.
   - Swipe file: the ads saved and tagged by stage, hook type and format.
   - Messaging matrix: a table of hook types against competitors showing who uses which (primary, secondary, not used).
   - Creative brief: recommended angles to test, one per gap.

## Principles
1. Analyse patterns, not individual ads.
2. The valuable finding is what competitors are NOT saying.
3. Observation first, recommendation separately.
4. Date everything.
5. Never copy, adapt.
6. Ad libraries show what runs, not what works. A long-running ad is a weak proxy for performance. Never say an ad "works".
7. Say how many ads were reviewed. Under ~15 total means low confidence - state it.
