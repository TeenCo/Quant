---
schema_version: "1"
record_id: "concept-e99b8161-8bcb-41f6-ae5d-fe10ca7b751c"
record_type: "concept"
revision_id: "sha256:4dfa1aef0ec22f5080f10ab6a34e1f39377a35c47309f81403e7d8caf0dc1779"
title: "Difference-in-differences for market events"
status: "draft"
created_at: "2026-10-26T00:00:00Z"
updated_at: "2026-10-26T00:00:00Z"
curator: "Research vault curation"
origin: "record_synthesis"
access: "shareable"
rights_basis: "Original synthesis from the linked vault note; no third-party text reproduced."
scope: "Two-group, two-period comparisons of an outcome for a treated unit group and a comparison group before and after one intervention."
limitations: ["This is an identification framework, not an empirical estimate or confirmation of a market-event effect.","The simple design does not by itself solve anticipation, differential concurrent shocks, spillovers, changing composition, or invalid controls.","Conventional two-way fixed-effects estimates can be misleading with staggered treatment and heterogeneous effects; such settings are outside this two-group/two-period concept and require a design suited to their timing and estimand."]
unknowns: []
relations: []
definition: "For treated group T and comparison group C observed before and after treatment, the two-group/two-period difference-in-differences estimand is (E[Y|T,post]-E[Y|T,pre])-(E[Y|C,post]-E[Y|C,pre]). It subtracts common time movement and fixed group differences under the design; its causal interpretation is the treated group's average effect only when the comparison identifies its untreated post-treatment counterfactual, notably under parallel untreated outcome trends and no anticipation or interference relevant to the contrast."
assumptions: ["In the absence of treatment, the treated and comparison groups would have followed parallel mean outcome changes over the chosen periods; observed flat pre-trends cannot prove this counterfactual condition.","The comparison group is untreated and not contaminated by treatment spillovers, and there is no anticipation in the designated pre-period.","No differential concurrent intervention or shock changes the treated group's outcome relative to the comparison group in the event window.","Treatment assignment, group composition, outcome definition, sampling calendar, and event-time alignment remain interpretable across periods.","Inference reflects the level at which treatment is assigned and shared shocks occur; many intraday observations do not create many independent treated units."]
exclusions: ["A DiD contrast, pre-trend diagnostic, or placebo result alone does not establish causal identification.","Staggered adoption with heterogeneous effects is not covered by the simple two-group/two-period estimand and must not be interpreted by default through conventional two-way fixed effects.","No market intervention has been analyzed here; no causal confirmation, forecast, or trading edge is claimed."]
---
# Difference-in-differences for market events

## Two-group, two-period estimand and identification

Let T denote the treated group, C a comparison group, and pre/post periods defined around one intervention. The difference in average outcome changes is

\[\hat\tau=(\bar Y_{T,post}-\bar Y_{T,pre})-(\bar Y_{C,post}-\bar Y_{C,pre}).\]

This contrast removes fixed differences between groups and common time movement. A causal interpretation additionally needs the comparison group's change to represent the treated group's untreated counterfactual change. Parallel trends is about untreated potential outcomes: a visually flat pre-event differential trend is a diagnostic, not proof. Anticipation, spillovers, a treated-only concurrent change, changing instrument composition, or event-time misalignment can break the interpretation.

In markets, eligibility must be fixed from the actual intervention rule, and event time must reflect when the policy became available to participants, not merely its formal effective date. Common news, venue hours, contract maturity, liquidity, and cross-asset spillovers can make apparent controls unsuitable. Inference must respect assigned treatment units and shared shocks; treating every intraday bar as independent overstates information.

Staggered adoption and heterogeneous effects are a scope limitation. Conventional two-way fixed effects can combine comparisons that do not identify the desired cohort/time effect. Use a method and estimand appropriate to staggered timing if that setting is in scope; do not transfer the simple design's interpretation or claim causal confirmation from it.

No data, estimate, identified effect, or trading result is supplied.

## Claim-scoped source notes

- Mostly Harmless Econometrics companion site, https://www.mostlyharmlesseconometrics.com/ — the source overview reports a Grade 2/10 assessment for general DiD identification (recency recorded there as a 2009 textbook/method current; novelty low). The landing page was checked; the specific chapter was not reviewed. This is general methods context, not market-event identification evidence.
- Callaway and Sant'Anna, https://doi.org/10.1016/j.jeconom.2020.12.001 — the source overview reports Grade 2/10 for the 2021 peer-reviewed staggered-treatment/heterogeneous-effects paper (novelty high/practical). Bibliographic/abstract page checked; full text not reviewed. It is not finance-specific guidance on anticipation or interference.

The grades and review-depth statements above are preserved from the overview's source assessment, not independently reassessed here; citation is not proof of the assumptions in any application.

Original overview: [[Econometrics/Difference-in-differences for market events]]
