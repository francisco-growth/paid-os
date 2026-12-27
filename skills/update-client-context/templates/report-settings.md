# Report settings, ready to copy

The report scripts read these lines, so copy the names exactly and never add a new one. Fill what is known, write "unknown" for the rest, and drop the text in <brackets>.

The CRM names are HubSpot's defaults. Keep them for a client on HubSpot, and change them for another CRM.

## Every channel: `wiki/context.md`, section 11

```
- timezone: unknown
- currency: EUR
- trend_weeks: 8
- trend_months: 3
- crm_created: Create Date
- crm_source: Original Traffic Source
- crm_source_detail: Original Traffic Source Drill-Down 1
- crm_mql_date: Became a Marketing Qualified Lead Date
- crm_sql_date: Became a Sales Qualified Lead Date
- crm_first_conversion: First Conversion
- crm_campaign: utm_campaign
- crm_content: utm_content
- crm_employees: Number of Employees
- crm_deal_amount: Amount
- icp_employees: <e.g. 50-500; blank hides the company-size share>
```

## Meta: `wiki/meta.md`, section 5

```
- kpis: <the conversion columns to report, as named in the export, e.g. Demo requested, Sign up started>
- kpi_label: <what the conversions are>
- kpi_targets: <target cost per result per column, e.g. Demo requested=150, or unknown>
- min_conversions: 10
- campaign_naming: <parts split on "_", x for unused, e.g. platform_x_market_type_x_objective>
- adset_naming: <e.g. market_type_objective_audience_x>
- ad_naming: id_format_style_concept_iteration_hook
- crm_demo_form: <the demo form's name in the first conversion column; blank hides the company-size share>
- crm_demo_event: <the platform conversion that form fires, e.g. Demo requested>
- crm_meta: Paid Social / Facebook, Paid Social / Instagram
- target_cost_per_sql: unknown
```

## Google Search: `wiki/google.md`, section 5

```
- campaign_naming: <parts split on "_", with a theme part: brand, nonbrand or competitor>
- campaign_themes: <only campaigns whose name does not say the theme: name = brand; name = competitor>
- adgroup_naming: unknown
- crm_google: Paid Search / Google
- target_cost_per_sql: unknown
- target_cpa: unknown
- lead_actions: <the conversion actions that are leads, as named in Google>
- min_conversions: 10
- target_market: <e.g. Europe>
```

## LinkedIn: `wiki/linkedin.md`, section 5

```
- campaign_naming: platform_market_motion_offer_objective
- adset_naming: market_motion_offer_audience
- ad_naming: id_format_style_concept_iteration_hook
- crm_linkedin: Paid Social / LinkedIn
- lead_forms: <LinkedIn form> -> <CRM First Conversion label>; ...
- target_cost_per_sql: unknown
- target_cpl: unknown
- min_results_week: 10
- min_conversions: 10
- target_market: <e.g. Europe>
- audience_sizes: <ad set> <size>; <ad set> <size>
```
