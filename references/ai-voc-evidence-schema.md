# AI VOC Evidence Schema

Use one CSV row per independently traceable source item or comment. Keep source text faithful; put interpretation in separate fields. Extra project-specific columns are allowed, but the core columns below are required.

## Core columns

| Field | Requirement |
|---|---|
| `evidence_id` | Unique stable ID within the study |
| `subject` | Target AI product or scoped comparison category |
| `ai_product_type` | Enum below |
| `platform` | Source platform or repository/community name |
| `source_type` | Enum below |
| `canonical_url` | Direct source URL or authorized `file://` / `internal://` locator |
| `parent_url` | Parent video, thread, issue, document, or record when applicable |
| `author` | Displayed author; leave blank when unavailable |
| `author_role` | Enum below; use `unknown` rather than guessing |
| `published_at` | ISO 8601 date/time when known; blank when unavailable |
| `captured_at` | Required ISO 8601 capture date/time |
| `language` | Source language, preferably a BCP 47 tag |
| `user_segment` | Decision-relevant segment; blank if genuinely unknown |
| `original_excerpt` | Faithful, minimal source excerpt; do not rewrite |
| `normalized_signal` | Concise neutral paraphrase of the signal |
| `usage_context` | Task, workflow, prompt, comparison, constraint, or behavior described |
| `claim_type` | Enum below |
| `ai_experience_dimension` | Enum below |
| `theme` | Normalized cross-platform theme label |
| `sentiment` | `positive`, `mixed`, `negative`, or `neutral` |
| `suggestion_mode` | Enum below |
| `relevance_pass` | Lowercase `true` or `false` |
| `specificity_pass` | Lowercase `true` or `false` |
| `actionability_pass` | Lowercase `true` or `false` |
| `evidence_strength` | `T1`, `T2`, or `T3` |
| `growth_stage` | Enum below |
| `decision_area` | Concrete product or growth decision space |
| `capture_status` | `captured`, `inaccessible`, `private`, or `missing` |
| `engagement_json` | JSON object with non-negative numeric metrics or `null`; use `{}` when absent |
| `exclusion_reason` | Blank for qualified evidence; explicit reason for every excluded candidate |

Use blank values for unknown facts. Do not write “likely,” guessed roles, inferred dates, or fabricated metrics into factual fields.

## Enumerations

### `ai_product_type`

`consumer-app`, `creator-tool`, `developer-api`, `agent`, `model-platform`, `enterprise-ai`

### `source_type`

`video`, `transcript`, `comment`, `post`, `thread`, `issue`, `discussion`, `review`, `benchmark`, `interview`, `survey`, `support-record`, `document`, `other`

### `author_role`

`end-user`, `developer`, `creator`, `buyer`, `independent-evaluator`, `official`, `platform`, `unknown`

### `claim_type`

`lived-experience`, `comparative-test`, `benchmark`, `request`, `complaint`, `recommendation`, `official-claim`, `event`

### `ai_experience_dimension`

`output-quality`, `reliability`, `latency`, `cost`, `usage-limits`, `context-memory`, `tool-integration`, `privacy-security`, `safety-control`, `onboarding`, `collaboration`, `deployment`, `support`

### `growth_stage`

`acquisition`, `activation`, `retention`, `revenue`, `referral`, `cross-funnel`

### `suggestion_mode`

- `explicit`: the user directly requests or recommends a change.
- `implicit`: an action is inferred from a concrete task, behavior, or friction. Never phrase it as the user's own request.
- `attitude-only`: stance or emotion without enough decision-useful detail.
- `event-baseline`: official announcement, release event, platform status, or other context rather than user opinion.

## Quality gates

A row is qualified only when all are true:

1. `relevance_pass=true`: it directly concerns the scoped AI product or an explicitly included comparable decision.
2. `specificity_pass=true`: it contains a concrete task, experience, comparison, behavior, number, failure, output, or request.
3. `actionability_pass=true`: it maps to a product or growth decision in scope.
4. `evidence_strength` is `T1` or `T2`.
5. `suggestion_mode` is `explicit` or `implicit`.
6. `claim_type` is neither `official-claim` nor `event`.
7. `author_role` is neither `official` nor `platform`.
8. `capture_status=captured` and the locator is traceable.
9. It is not a duplicate or repost of evidence already counted.
10. `exclusion_reason` is blank.

Rows that fail must remain excluded even if they have high engagement.

## Evidence strength

- `T1`: first-hand and reproducible or directly inspectable evidence, such as a task plus prompt/output, code/repository, complete comparison setup, or a documented workflow.
- `T2`: concrete first-hand use, problem, comparison, or request, but not enough detail for independent reproduction.
- `T3`: attitude, vague or second-hand claim, incomplete context, or evidence too weak for a core conclusion.

Evidence strength is not author popularity and not sentiment. An official benchmark may be well documented but still cannot count as user VOC because the author-role gate fails.

## Duplicate handling

Normalize direct URLs by removing tracking queries, fragments, and trailing slashes. Treat repeated canonical URLs as duplicates. Also compare normalized excerpts to catch reposts or copied text. Keep the best-traceable row and mark other candidate rows with `exclusion_reason=duplicate`; never count multiple comments merely because they repeat the same quoted source.

## Channel-specific interpretation

- A video, its transcript, and its audience comments are different evidence units. The creator's statement is not an audience comment.
- A repository issue, maintainer reply, and developer reply are different units with different roles.
- An app-store review is user evidence; a release note is event context.
- An inaccessible or deleted source cannot be qualified. Preserve it as an excluded row if it affects coverage or a draft conclusion.
