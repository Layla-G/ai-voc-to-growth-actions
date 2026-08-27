# Research Brief and Human-in-the-loop Gates

Use this reference before retrieval and whenever the research scope or evidence base may need to change.

## Gate 1: confirm the research brief

Collect or infer only what is unambiguous, then present a compact brief for confirmation:

| Item | Required decision |
|---|---|
| Subject | AI product, product surface, or product category in scope |
| AI product type | `consumer-app`, `creator-tool`, `developer-api`, `agent`, `model-platform`, or `enterprise-ai` |
| Target users | Relevant roles or segments, such as end users, developers, creators, buyers, or evaluators |
| Decision | The product or growth decision this research must support |
| Time window | Explicit start and end dates, or a clearly defined relative period |
| Qualified target | Number of independent evidence rows that must pass all quality gates |
| Language and region | Languages and markets to include; do not silently expand them |
| Alternatives | Known competitors, substitutes, or current workarounds when relevant |
| Exclusions | Products, topics, source types, roles, or use cases outside scope |
| Source mix | Proposed channels and why they are likely to contain the needed roles and tasks |

If the user is unsure about the qualified target, offer:

- Quick scan: 20 qualified evidence rows.
- Standard study: 50 qualified evidence rows.
- Deep study: 100 qualified evidence rows.

State that these are research-workload budgets, not estimates of population opinion or statistical significance. Raw candidates do not count toward the target.

Do not start retrieval until the user confirms the brief. If the user's initial request already contains all items, summarize the interpreted scope and request one confirmation rather than asking each item again.

## Research rounds

A round is a materially distinct retrieval pass: for example, a neutral subject search, a task-and-friction search, or a role/source expansion. Record the query families and sources used so that “two rounds” is auditable. Repeating the same query does not create a new round.

Track during retrieval:

- raw candidates reviewed;
- qualified and excluded counts;
- source-platform and source-type coverage;
- author-role and user-segment coverage;
- first-seen and recurring themes;
- conflicts and counterexamples;
- inaccessible or authorization-gated sources;
- consecutive qualified rows that add no new theme.

## Gate 2: conditional mid-research confirmation

Pause when one or more of these occurs:

1. After two materially distinct rounds, qualified evidence remains below 50% of the confirmed target.
2. One platform, author, or user role dominates enough to threaten the decision's intended coverage.
3. Relevant roles disagree in a way that could change the recommendation.
4. Reaching the target appears to require expanding language, region, time, channel, product category, or alternatives.
5. The next useful source requires login state, a connector, internal data, or private files not yet authorized.
6. Themes appear saturated before the qualified target is reached.
7. A material conclusion depends mainly on official statements, platform events, inaccessible links, or unverified capability claims.

Do not trigger a pause merely because the first source is unavailable; first try other permitted public sources.

Present:

- confirmed scope and decision;
- rounds completed;
- raw, qualified, and excluded counts versus target;
- coverage by platform/source type and author role/segment;
- initial themes and which are newly emerging;
- role conflicts, counterexamples, and evidence gaps;
- access limitations;
- mutually clear options: continue within scope, expand a named boundary, authorize a named source, lower the target, or accept the limitation.

Wait for the user's choice before changing scope or using protected sources.

## Gate 3: confirm growth actions

Before creating final artifacts, show a compact decision preview:

1. core user signals and affected segments;
2. AI experience dimensions involved;
3. product and AARRR implications;
4. proposed product and growth actions;
5. evidence strength and coverage;
6. counterexamples, conflicts, and unknowns;
7. validation experiments or follow-up research.

Ask the user to confirm, revise, or reject the action set. Before confirmation, use `evidence.draft.csv` and `brief.draft.md`, or place an unmistakable `DRAFT — NOT CONFIRMED` notice at the top of each artifact. After confirmation, generate `evidence.csv` and `brief.md`.

## Authorization boundary

- Public, normally accessible web content: search autonomously within the confirmed brief.
- Existing login state, connectors, private communities, internal documents, interviews, surveys, support records, and analytics: explain what they add and obtain authorization before access.
- Never request credentials in the research artifact, expose sensitive content, or include personal data not needed for the decision.
- Authorization to read a source does not authorize publishing, outreach, or external-system changes.
