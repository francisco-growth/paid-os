# <Company> - <Channel>

One file per channel that runs: `wiki/meta.md`, `wiki/google.md`, `wiki/linkedin.md`. Same six sections in every channel file, in this order. What every channel shares (business, ICP, business goals, lifecycle stages, CRM columns) stays in `wiki/context.md`. Unknown = "unknown", never invented. Guesses marked "(guess)".

## 1. Accounts and access
Ad account (name, currency, time zone), who runs it, our access level, which exports are available and where they land in `raw/performance/<channel>/`.

## 2. Structure and naming
The campaigns that run and what each is for (theme, funnel stage, motion), budget level (campaign or ad set / ad group), bid strategy. Naming convention per level as parts split on "_", with `x` for a part that is not used.

LinkedIn only: one audience table per ad set, so the audit can judge settings the exports cannot show. Rows: Company size, Company list, Job function, Seniority, Job titles, Region / market, Language, Industry, Retargeting, Exclusions, Other targeting. Columns: Include in LinkedIn, Leave out in LinkedIn. Under the table: audience size (LinkedIn's forecast), Audience Expansion on or off, Audience Network on or off, format, bidding, the Lead Gen Form and how it syncs to the CRM.

## 3. Conversion events and tracking
Each conversion event or action on this channel: its name in the export, what fires it, whether it counts as a conversion and which motion it serves. Attribution window. UTMs on this channel (utm_source, utm_medium, utm_campaign = the join key to the CRM, utm_content). CRM feedback to the platform (live and matching, or not).

## 4. Targets for the channel
Monthly budget, target cost per SQL from this channel, target cost per result per event, baselines from the channel's own history. The CRM is the judge: platform conversions are directional.

## 5. Report settings
The settings this channel's report script reads, as `- key: value` lines so the script can parse them. Copy this channel's block from `report-settings.md`, names unchanged. Shared keys (currency, time zone, trend windows, CRM columns) stay in context.md section 11.

## 6. Rules
Client-specific rules for this channel: what must or must not happen, who approves, structure rules decided after a closed campaign.
