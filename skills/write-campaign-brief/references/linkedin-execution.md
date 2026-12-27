# LinkedIn: objective, audience, bidding, budget

**In short:** pick the objective by what the person should do next, give LinkedIn a clean audience it can learn on, start on automatic bidding, and fund fewer ad sets properly.

Names are LinkedIn's current ones: campaign > ad set > ad. Falco uses the old names, so his "campaign" is an ad set here.

Each rule ends with where it comes from:
- **[Falco]**: Ivan Falco's LinkedIn files (MIT + Commons Clause), whole in `${CLAUDE_PLUGIN_ROOT}/skills/audit-linkedin/references/original-falco/linkedin-ads/knowledge-base/`.
- **[LinkedIn, number]**: LinkedIn's own pages, listed at the bottom, read on Dec 26 2026.
- **[ours]**: our judgement. Change it when a client's data says otherwise.

## 1. Objective
Ask one question: where does the person say yes?

| They say yes... | Objective | LinkedIn works towards | Check it against |
|---|---|---|---|
| In a form inside LinkedIn | Lead generation | Leads, or qualified leads when the CRM sends them back [LinkedIn 8, 9] | Leads that reached the CRM, then SQLs |
| On our site (demo, trial) | Website conversions | The conversion we attach; it can't run on that goal without one [LinkedIn 10] | The same requests in the CRM, then SQLs |
| Nowhere yet, they only need to read | Website visits | Landing page clicks [LinkedIn 8] | What those visitors do on the site |

- One objective per campaign, so its result means one thing. [ours]
- The goal matches the result we want. Don't pay for clicks when the job is demos. [Falco]
- Form or site? Use the form for warm people, or when leaving LinkedIn is what stops them. Use the site when leads come in weak or need more questions. [Falco]
- We put no number on how much weaker form leads are. Compare both in the client's own CRM. [ours]
- A form has 3 to 5 fields and at most one question of our own. [Falco]
- The conversion fires when the request is complete, not when the button is clicked. [Falco]
- **Qualified leads:** once the CRM sends them back through the Conversions API, LinkedIn can work towards these instead of all leads. It needs two weeks to learn, and suggests five or more qualified leads in that time. Each must arrive within 30 days. [LinkedIn 9, 11]

## 2. Audience
Write one table per ad set, and copy it to `wiki/linkedin.md`:

| Who we want, in plain words | Include in LinkedIn | Leave out in LinkedIn | Size LinkedIn shows |
|---|---|---|---|

### People who don't know us
- Start from job function plus seniority, then company size. LinkedIn recommends the function and seniority pair for reaching decision-makers. [LinkedIn 2]
- Use job titles instead when we know the exact titles and they give enough people. Titles cost more and miss buyers with unusual titles. [Falco]
- Choose one route per ad set. A person has to match every field we add, so titles on top of functions shrink the audience. [LinkedIn 1, ours]
- Two or three targeting fields are enough. [LinkedIn 5]
- Industries: two or three broad groups, not one ad set per industry. [Falco]
- Size: under 15,000 is too small [Falco]. Under 50,000 is a warning, because LinkedIn suggests at least that many. [LinkedIn 1]

### People who already know us
| Group | Look back | Good for |
|---|---|---|
| Pricing or demo page visitors | 30 to 90 days | The demo ask |
| Opened a form, did not send it | 90 days | The demo ask |
| Watched 97% of a video | 30 days | The demo ask |
| Watched half of a video | 30 to 90 days | Proof: cases, product |
| Clicked or reacted to an ad | 90 days | Proof: cases, product |
| All site visitors | 30, 90 or 180 days | Proof, then a reminder |

Groups and look-back times are Falco's; what each is good for is our short version of his funnel.

- Create these groups before the first launch. They only start filling once they exist. [Falco]
- LinkedIn needs 300 people in a group before it can run. [LinkedIn 4]
- If a group is too small to spend, join it with the next one down the table. [ours]
- Company lists: 300 rows is the least LinkedIn accepts, 1,000 or more is what it recommends. Add the website and the LinkedIn page to match more companies. [LinkedIn 12]

### Who to leave out
- Everywhere: people who already converted. [Falco]
- For people who don't know us: customers, competitors and site visitors. [Falco] Our client's own employees too. [ours]
- Unpaid, Training and Entry seniority, when the ad set doesn't use job titles. Falco notes that titles and seniority can't be used together. [Falco]
- Every week, read who saw the ads and leave out the titles and companies that don't fit. [Falco]

### Settings
- Audience Expansion off, Audience Network off. [Falco]
- No age, gender or language targeting. [Falco] LinkedIn estimates age and infers gender from the profile. [LinkedIn 3]

## 3. Bidding
| When | Bid | Why |
|---|---|---|
| Week 1 | Maximum delivery (automatic) | LinkedIn learns who responds; leave it alone [Falco]. LinkedIn also says to start here [LinkedIn 7] |
| From week 2 | Manual, 20% under week 1's average cost per click | Cheaper clicks [Falco] |
| Small or warm audience | Stay on automatic | A manual bid can stop it spending [Falco] |
| Lead generation with a known target | Cost cap at the target cost per lead | Holds the cost while it runs [Falco] |

- Website conversions has no cost cap: automatic or manual only. [LinkedIn 6]
- The qualified leads goal runs on automatic only, so skip the week 2 switch there. [LinkedIn 9]
- A new objective starts again at week 1. [Falco]
- Not spending the budget? The audience is too small or the bid too low. Check those before adding money. [Falco]

## 4. Budget
- Each ad set needs about 10 results a week, ideally 30. [Falco]
- Daily budget = expected cost per result x 10 / 7. At EUR 70 a lead that is EUR 100 a day. [Falco's formula, our example]
- LinkedIn's pages give no weekly number of leads or conversions, so 10 is Falco's working rule, not LinkedIn's. [ours]
- Can't reach 10? In this order: fewer ad sets, more budget in one, then an objective that brings more results. [ours]
- Move a budget by 20% at most at a time. [Falco]

## Sources
LinkedIn's pages change, so check them again before relying on a setting.

- 1: Audience size, https://www.linkedin.com/help/lms/answer/a423690
- 2: Targeting, https://www.linkedin.com/help/lms/answer/a417950
- 3: Targeting options, https://www.linkedin.com/help/linkedin/answer/a424655
- 4: Retargeting, https://www.linkedin.com/help/lms/answer/a427551
- 5: Targeting tips, https://business.linkedin.com/advertise/ads/targeting/ad-targeting-best-practices
- 6: Bidding, https://www.linkedin.com/help/linkedin/answer/a421112
- 7: Bidding tips, https://business.linkedin.com/advertise/ads/best-practices/ad-bidding-tips
- 8: Goals per objective, https://www.linkedin.com/help/lms/answer/a427513
- 9: Lead generation, https://www.linkedin.com/help/linkedin/answer/a422440
- 10: Objectives in the API, https://learn.microsoft.com/en-us/linkedin/marketing/integrations/ads/account-structure/campaign-objectives
- 11: Conversions API, https://learn.microsoft.com/en-us/linkedin/marketing/conversions/conversions-usecase
- 12: Company lists, https://www.linkedin.com/help/lms/answer/a423102

Learned from: Canberk Beker's free LinkedIn Ads course, https://www.adconversion.com/course/linkedin-ads-103. This page does not reproduce it.
