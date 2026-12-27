# Translation list - update-client-context

Original term (source) -> paid-os term. Sources: Nick Christensen's paid-ads-context (MIT) and Corey Haines' product-marketing skill (MIT). Licenses in `original-nick/` and `original-corey/`.

## Files and sections
- Paid Ads Context / context file (Nick) -> `wiki/context.md` (what every channel shares) plus one channel file per channel
- Ad accounts & access (Nick, section 2) -> channel file section 1, Accounts and access; shared systems (CRM, GA4) stay in context.md section 2
- Target metrics & guardrails (Nick, section 3) -> business goals in context.md section 3; channel budget and cost per SQL targets in channel file section 4, Targets for the channel
- Attribution & data (Nick, section 4) -> shared rules in context.md section 4; each channel's events, window and CRM feedback in channel file section 3, Conversion events and tracking
- Approval & redaction policies (Nick, section 6) -> context.md section 6, Constraints; channel-only rules in channel file section 6, Rules
- Calendar & cadence (Nick, section 7) -> context.md section 7, Cadence
- product-marketing-context (Corey) -> context.md sections 1, 8, 9, 10 (business, objections, switching reasons, customer language)

## Naming
- Naming is read as parts split on "_", in the order `campaign_naming` gives.
- Theme on Google is one part: brand, nonbrand or competitor. Read it from free text only when a client has no convention.
- Match type is a part only when the client splits campaigns by match type. Otherwise it comes from the keyword export.
- Platform is the first part: google, meta or linkedin.

## Words we do not use
- "Guardrails" for channel numbers: say targets for the channel.
- "Account config" (Nick's google-ads-manager): say the channel file.
