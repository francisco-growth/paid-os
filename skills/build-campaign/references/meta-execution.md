---
name: meta-execution
description: Turn one approved brief into a Meta execution plan. Read by build-campaign, before the ads are written.
type: skill
---

# Meta Execution

By Francisco, written in July 2026 on top of Nick Christensen's ICP and ad copy steps (MIT).

You take the approved brief plus the customers' own words from `wiki/brand/icp.md` and turn them into an execution plan the ads can be written from.

## Input

- The approved brief: segment, awareness level, offer, the event the platform learns from, leading KPI.
- The customers' pains from icp.md, in their exact words. None there: say so, and work from the brief's message.
- One brief only.

## Step 1 - Meta objective

Derive the objective from optimisation signal + awareness level using the map below.

| Meta objective | Awareness level | Optimisation signal | Leading KPIs | Trap / constraint |
|---|---|---|---|---|
| Awareness | Problem Aware | Reach / ThruPlay / Video Views | Retargeting pool growth, branded search trend | Judging via CTR, ignoring frequency, optimising for cheap CPM |
| Engagement | Product Aware | Engagements or Video Views | Warm audience growth, assisted traffic lift | Counting reactions as demand |
| Traffic | Product Aware | Landing Page Views | MQL rate from cohort, pipeline created | Optimising for cheap clicks, mixing warm + cold without breakdown |
| Leads (Instant Forms) | Conversion | Lead Event | Qualified rate, ICP %, demo booked rate | CPL tunnel vision, scaling before CRM validation |
| Sales (Conversions) | Conversion | Demo Booked / Trial Start / Qualified Lead Event | Qualified rate, ICP %, demo booked rate | Needs ~30-50 events/week, learning phase resets on edits. Trap: optimising micro-conversions, over-segmentation, ignoring creative fatigue |

## Step 2 - Targeting strategy

Pick one of the five below. State the reason, tied to the brief's awareness level and offer.

| Targeting | Best for | Do | Guardrail |
|---|---|---|---|
| Pure Broad | Problem Aware to Conversion. Default for most B2B SaaS. | Country + language only. No interests or LALs. | Don't split audiences without a real constraint. Creative signals ICP. |
| Broad + Exclusions | Problem Aware to Conversion. | Broad + exclude customers, employees, optional job-seekers. | Keep exclusions minimal. Don't exclude warm audiences unless necessary. |
| Broad + Suggestions | Problem / Product Aware. New markets, weak signal, stakeholder comfort. | Add 1-3 suggestions (LAL seed or interests), keep ONE ad set. | Suggestions are hints not constraints. Never split ad sets to test interests. |
| Warm-only (retargeting) | Product Aware to Conversion. Specific sequences. | Custom audiences only (site visitors, product users, CRM leads, video engagers). | For specific pushes, not as default structure. |
| Constrained (hard restriction) | Any stage, rare. Business or legal limits. | Strict geo, age, language, special ad category, or customer-only. | Only when showing ads outside that group is useless or illegal. |

## Step 3 - Value rules

Fix quality by bid, not by targeting restriction. State whether value rules apply to this campaign and why.

- Value Rules: cheap but low-quality actions from a group, reduce bid value. Keeps broad targeting intact.
- Optimisation Event Upgrade: quality is poor, move the event up (Lead to Qualified Lead to Demo) instead of restricting targeting.

## Step 4 - Structure

Derived from the targeting choice in Step 2. Broad (pure, +exclusions, or +suggestions) means one ad set. Warm-only or Constrained may require more than one ad set, state why if so.

## Step 5 - Format and count

Default: 2 motion, 2 static. Do not change this default unless the brief says otherwise.

## Step 6 - Concepts

Start from the brief's creative concepts. Fill gaps with five ways in: outcome, pain, proof, authority, urgency. Tie each concept to a real customer pain, in their exact words. If no pain supports a way in, drop it. Never invent a claim.

## Output

An execution plan for the one brief, in a form the ads can be written from:

- Segment, awareness level, offer (carried from the brief)
- Meta objective + why (Step 1)
- Targeting strategy + why (Step 2)
- Value rules: apply or not, + why (Step 3)
- Structure: ad set count and shape (Step 4)
- Format and count (Step 5)
- Concepts: each tied to a customer pain, or marked "no customer words" (Step 6)

## Hard rules

- Budget, targets and stop or scale rules come from the brief. Never change them here.
- Meta only.
