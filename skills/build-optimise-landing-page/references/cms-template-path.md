# CMS template path

The setup: developers build a few empty page templates in the company's CMS, with the structure, form and tracking events already inside; an agent writes copy and picks assets per ICP and persona, and sends them into the templates through the CMS API. The marketer brings words and images, the developers own the page. Result: one story from ad to page to onboarding.

Use this path when the client file `wiki/cms-templates.md` lists a template for the page type. No file: the normal build mode (one HTML file).

## What changes against build mode

| Step | Build mode | CMS template path |
|---|---|---|
| 1 Read | Client files | Same, plus `wiki/cms-templates.md` (the template's fields, limits, form, tracking, how pages get in) |
| 2-3 Look, objections | Same | Same |
| 4 Form | Design the form | The form is the developers'. Run the handoff check on it; a field to add or cut becomes a request to the developers, not a change |
| 5 Copy | `page-copy.md` | One fields file per persona, `fields-<persona>.json`, inside each field's limit |
| 6 Wireframe | Magdoub wireframe with the copy, two options | Slot map: each template field with its copy, next to the Harry Dry part it carries, plus which fields change per persona. STOP for his OK |
| 7 Build | One HTML file | No HTML. `check_fields.py` checks every file against the template: required fields filled, limits kept, no `[fill]` left |
| 8 Launch check | On the Artifact | On the CMS draft preview: phone first, message match per persona against that persona's ad, one test submission fires the template's event once and lands in the CRM with that persona's utm_content |
| 9 Publish | Private Artifact | Sent into the CMS as a draft through its API, or handed over as the fields files when there is no API access. Never published by the agent |

## Persona versions
- **One page per persona, only when the ads differ per persona.** Message match is the reason: a COO ad lands on the COO page. One ad for everyone gets one page.
- **Personas come from `wiki/brand/icp.md`**, never invented here. When the ICP is a hypothesis, say so on the slot map.
- **What changes per persona:** the first screen (who line, headline, subtitle), proof and the objections block. Form, order and look stay the same, so the page tests the words, not the layout.
- **At most three personas per page type.** More than three splits the traffic until no version gets enough leads to judge.
- **Tracking per persona:** utm_content carries the persona, so the CRM shows qualified leads per version. The CRM is the judge.

## The client file: `wiki/cms-templates.md`
One section per template, filled with the client's developers:
- **Template:** name and page type (demo, trial, webinar, download).
- **URL pattern:** for example `/lp/<slug>`.
- **How pages get in:** the CMS (Webflow, Contentful, Sanity, HubSpot or other), whether pages go in through the API or by hand, who publishes. The API token lives in the client's own setup, never in the vault. Read the CMS's API docs at first use.
- **Form and tracking:** form fields with the CRM property each fills, the conversion event and where it fires. Fixed by the developers.
- **Fields table:** `| field | shows | Harry Dry part | type | max chars | required |`, one row per field. `check_fields.py` reads this table.

## Check script
`python -I scripts/check_fields.py <client folder> <template> <fields file> [<fields file> ...]` - stdlib only. Prints one line per field (pass, too long, missing, `[fill]` left) with the character count, and exits non-zero on any fail.
