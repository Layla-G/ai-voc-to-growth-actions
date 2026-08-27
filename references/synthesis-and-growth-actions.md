# Synthesis and Growth Actions

Use this reference after evidence qualification and before the final Human-in-the-loop gate.

## Analysis frame

Cluster qualified evidence by:

> user task × AI experience dimension × growth stage

Platform is a coverage attribute, not the organizing logic. Start from what the user is trying to accomplish, identify the AI-specific experience mechanism, then map the consequence to acquisition, activation, retention, revenue, referral, or cross-funnel behavior.

Useful AI experience dimensions include output quality, reliability, latency, cost, usage limits, context/memory, tool integration, privacy/security, safety/control, onboarding, collaboration, deployment, and support.

## Core conclusion structure

Each core conclusion must state:

1. the user task and concrete situation;
2. affected role or segment;
3. representative source evidence and excerpts;
4. supporting rows, counterexamples, and role conflicts;
5. what is known, inferred, and unknown;
6. the AI product-experience consequence;
7. the growth-stage consequence;
8. the proposed action and whether users stated it explicitly or it was inferred;
9. the next validation method.

Do not imply prevalence beyond the purposive sample. Use phrases such as “recurred in this evidence set” and report the supporting count when helpful.

## From signal to action

Possible action spaces include:

- model or feature experience;
- reliability, latency, and serving cost;
- usage limits and pricing;
- onboarding and time to first value;
- prompts, templates, and workflow design;
- tool integration and context continuity;
- trust, privacy, security, and user control;
- positioning, content, and channel strategy;
- retention and reactivation;
- paid conversion and packaging;
- sharing, collaboration, and referral loops.

Use the evidence to select actions; do not force every study to cover every space.

For each action, display these dimensions separately:

| Dimension | What to show |
|---|---|
| Evidence strength | T1/T2 mix, supporting rows, and counterexamples |
| User impact | Task blocked, degraded, delayed, costlier, or made more trustworthy |
| Growth stage | AARRR stage or `cross-funnel` |
| Implementation cost | Directional low/medium/high with the main cost driver, if assessable |
| Risk | Product, trust, safety, economics, or measurement risk |
| Unknowns | Assumptions that still need evidence |

Never sum these into a composite score. If ordering actions, explain the product judgment in prose and keep uncertainty visible.

## Recommendation discipline

- `explicit`: quote or paraphrase the user's requested change and link it to evidence.
- `implicit`: state “inferred action” and show the observed friction from which it follows.
- Do not convert an attitude-only row, official announcement, or unverified capability claim into an action rationale.
- When roles conflict, preserve segment-specific recommendations rather than averaging away the difference.
- Prefer the smallest action or experiment that tests the causal assumption before recommending a broad roadmap commitment.

## `brief.md` structure

Write in the user's language and use these nine sections:

1. Decision summary
2. Research scope and sample coverage
3. User segments and core jobs
4. Core VOC themes
5. AI experience-to-growth-funnel map
6. Product and growth actions
7. Conflicts, counterexamples, and unknowns
8. Experiments and validation
9. Method and limitations

Place this machine-readable marker anywhere in section 2 so the coverage script can verify count consistency:

```html
<!-- ai-voc-counts {"candidate_count": 0, "qualified_count": 0, "excluded_count": 0, "theme_count": 0} -->
```

Replace every zero with the actual count. The surrounding prose may use any language.

## Coverage section requirements

Report:

- raw candidates, qualified evidence, exclusions, and unique qualified themes;
- requested target and whether it was reached;
- time, language, region, source, source-type, role, and segment coverage;
- dominant-source or dominant-role limitations;
- inaccessible/private sources not used;
- saturation signal and the rule used, if any;
- purposive-sampling limitation and why results cannot represent all users.

## Final confirmation preview

Before writing final artifacts, show:

- 3–8 core signals appropriate to the evidence volume;
- the experience and funnel mapping;
- action candidates with separate decision dimensions;
- counterexamples and known conflicts;
- open questions and proposed validation.

If the user does not confirm, keep the files marked draft. Confirmation approves the local research deliverables only; it does not authorize publishing, outreach, experiments, or external changes.
