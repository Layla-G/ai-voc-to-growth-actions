# Source Strategies

Read the sections for channels in the confirmed source mix. The goal is not exhaustive social listening; it is enough diverse, traceable evidence to support the stated AI product or growth decision.

## Query construction

Start with neutral discovery before problem-specific queries. Combine:

- subject names, aliases, feature names, and product category;
- user tasks and workflow verbs;
- friction, failure, request, comparison, switching, pricing, trust, and cancellation language;
- target roles and segments;
- confirmed alternatives and workarounds;
- confirmed languages, regions, and date boundaries.

Run materially different rounds and log query families. Expand terms based on vocabulary users actually employ. Do not let an initial hypothesis define every query.

When a high-information item appears, inspect its permitted context: parent thread, replies, quoted material, linked issue, referenced artifact, or follow-up. Save the direct locator for the evidence row and the parent locator separately.

## Tool routing and access

1. Prefer a purpose-built connector or API that preserves stable identifiers and context.
2. Use Web for public discovery and page retrieval when a connector is unavailable.
3. Use Browser when the source needs interactive navigation or an already authorized login state.
4. Explain the expected evidence gain and obtain authorization before using login state, connectors, private files, or internal systems.
5. Never build or use a crawler intended to evade rate limits, robots rules, paywalls, authentication, or platform controls.

If one channel is blocked, continue with other permitted channels and record what population or evidence type may be missing.

## YouTube and video platforms

- Treat the video, creator description, transcript, and each audience comment as distinct source types.
- Record who made each claim. A creator's test is not audience consensus.
- For transcript evidence, preserve timestamp or segment in the locator or context.
- For comments, save a direct comment link or stable comment ID when available, plus the parent video URL.
- Separate product demonstration, sponsorship/official partnership, creator opinion, and audience lived experience.

## Social media

- Use the permalink for the specific post or comment, not an author profile or search-result page.
- Preserve enough parent-thread context to interpret replies and quotes.
- Distinguish original experience from reposts, screenshots of others, and second-hand claims.
- Treat biography-derived roles as unknown unless the role is explicit and relevant; never infer expertise from follower count.
- Engagement is optional context, captured at a point in time, and never substitutes for evidence quality.

## Reddit, forums, and communities

- Preserve thread URL, comment permalink, and comment depth or parent context.
- Distinguish original poster, respondent, moderator, vendor representative, and unknown roles.
- Look for task details, workarounds, switching behavior, longitudinal updates, and disagreement.
- Avoid counting copied cross-posts as independent evidence.

## GitHub and developer communities

- Classify Issue, Discussion, and Comment separately.
- Distinguish maintainer/official, contributor, developer user, and unknown roles from visible evidence.
- Capture reproduction steps, environment, versions, code, logs, expected behavior, workarounds, and resolution status when present.
- A maintainer reply can verify context but is not user VOC. Keep it as excluded context if it materially changes interpretation.

## App stores and software marketplaces

- Record app version, storefront/region, review date, rating, and review text when available.
- Separate review content from developer responses, release notes, and store/editorial features.
- Check whether a complaint is version-specific or repeated after an update.
- Ratings help describe the row; they do not make vague reviews qualified evidence.

## Reviews, comparisons, and benchmarks

- Separate independent tests, official benchmarks, and lived experience.
- For a qualified comparative test, capture the task, alternatives, settings, result, and reproducibility limits.
- Do not fill missing benchmark conditions or treat a leaderboard position as user opinion.
- Mark sponsorships, affiliations, or unclear independence when visible; do not speculate.

## Interviews, surveys, support records, and files

- Use only user-authorized material and the minimum necessary personal data.
- Record a traceable `file://` or `internal://` locator, document/record ID, question, paragraph, page, or timestamp.
- Keep interviewer prompts separate from participant words.
- Do not publish sensitive excerpts. Redact identifiers when they are not needed for the decision.
- Note recruitment method and segment limitations in the brief.

## Capture checks

Before accepting a row:

- open the canonical source or mark it inaccessible;
- verify subject, author display, date, excerpt, and context against the source;
- confirm the row is not an official/platform event masquerading as user feedback;
- search for duplicate canonical URLs and copied excerpts;
- record capture time and any material missing metadata.
