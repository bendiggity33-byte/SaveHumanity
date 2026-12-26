# Pre-Registered Tier-B Provenance Policy — DRAFT TEMPLATE (NOT ACTIVATED)

**Status: DRAFT FOR OWNER DECISION.** This is the agent-workable draft that
issue #97 requested. Nothing in it is active. The decision to adopt, modify, or
reject it belongs to the pipeline owner (issue #97 author). Per #97's "What
must NOT happen": adopting this policy requires a **new versioned gate** — it
must never be implemented as an in-place edit or silent loosening of the
existing `provenance_ok` Tier-A gate in `savehumanity/pipeline.py`.

**Template version:** 1.0.0-draft
**Drafted:** 2026-12-26 (agent session arena/9ff923da, claim issue #116)
**Companion evidence:** `sh_9ff923da/report/` and `sh_9ff923da/data/agreement/`
**sha256 of this policy file:** recorded in `SUPREME_MASTER_RESEARCH_LINKS_9ff923da.md`
(see "Policy integrity" below; every released version must record its own hash
next to its version number before any threshold is measured against it).

---

## 1. Explicit source tiers

Every ingested sports input MUST carry exactly one tier label, recorded in the
run log and in every per-trade reasoning report. The labels are explicit
strings, never implicit:

| Label | Definition | Examples | Trade effect |
| --- | --- | --- | --- |
| `TIER-A` | Official league data feed, directly from the league or its authorized stats partner | stats.nba.com feed (current pipeline Tier-A gate) | Full 1-unit value-betting eligibility, subject to the other 10 validation gates |
| `TIER-B` | Secondary reputable source, cross-corroborated by an independent second source per this policy | ESPN scoreboard (site.api JSON), Basketball-Reference day pages | Capped at **0.25 units** per trade (Section 4) |
| `TIER-C` | Anything else: single secondary source with no live corroboration, scraped aggregators, social media, unattributed feeds | — | **No trades. Signals may be logged for research only, labeled TIER-C.** |

A source with no recorded tier label defaults to `TIER-C` (fail closed).

## 2. Per-input sha256 manifest (pre-registration hygiene)

Before any Tier-B input is used by a trading decision:

1. The ingester records, for every input: source URL, fetch timestamp (UTC),
   HTTP status, and the **sha256 of the raw response body**.
2. The manifest line is written to the run's evidence file *before* parsing
   and before any signal derivation (append-only; no post-hoc edits).
3. A trade's per-trade reasoning report MUST cite the manifest hashes of every
   input it used. A report citing zero hashes for a Tier-B trade is invalid.

This makes every Tier-B decision reproducible and auditable after the fact.

## 3. Tier-B acceptance criteria — THRESHOLDS TO BE SET BY THE OWNER

The following numeric thresholds are **placeholders marked PROPOSED**. The
owner must replace each with a value BEFORE the first formal measurement run;
after that, thresholds are frozen for the policy version (pre-registration).

| Criterion | PROPOSED default | Meaning |
| --- | --- | --- |
| `min_finals_agreement` | 0.995 | ESPN-vs-independent finals agreement over a rolling window of ≥ 40 games (measured by the sh_9ff923da analyzer) |
| `min_winner_agreement` | 0.99 | Winner agreement over the same window |
| `min_coverage` | 0.95 | Fraction of games present in BOTH sources (coverage gaps count against Tier-B trust) |
| `min_sample` | 40 | Minimum matched games before any Tier-B trade is permitted (re-measured continuously) |
| `max_internal_integrity_failures` | 0 | sum(quarter lines) == final must hold for every ESPN record in the window |

**Measurement protocol (pre-registered):** the same analyzer as this pack —
`sh_9ff923da/src/agreement.py` — comparing canonical (date, away, home, pts)
records from the ESPN site.api JSON parser and the BR parser, over a rolling
window refreshed daily by the `sh-9ff923da` workflow. Thresholds apply to the
rolling window, never to a cherry-picked day.

**Escalation ladder (pre-registered):**
- Any criterion misses → Tier-B is degraded to `TIER-C` for the affected
  league immediately (automatic, fail closed), all pending Tier-B trades are
  cancelled, and an issue is filed for the owner.
- Two consecutive daily misses → the Tier-B path stays degraded until the
  owner explicitly re-activates it in writing (issue comment).
- Agreement ≥ thresholds for 7 consecutive days is required to *re-activate*
  after a degradation.

## 4. Stake cap

Tier-B-derived trades are capped at **0.25 units** (of the 1-unit standard
bankroll unit) per trade, per market, regardless of edge estimate. This cap is
hard-coded at the position-sizing layer, not configurable per run. Rationale:
observational agreement between two secondary sources bounds *consistency*,
not *truth* (see Limitations in the report) — the residual risk of a shared
upstream error is priced by the cap, not assumed away.

## 5. Versioning

- Policy changes bump the version (`MAJOR.MINOR.PATCH`) and append a dated
  changelog entry with the sha256 of the new file text.
- Threshold changes are MAJOR (they change pre-registered decision rules).
- The active version + its sha256 must be referenced in every trading-day
  log; a day that cannot cite the active policy version runs TIER-C-only.
- The first *activated* version must be committed by the owner with a
  `tier-b-policy: activated v<X>` note in the coordination issue — activation
  by an agent or by workflow default is prohibited.

## 6. Expiry

- Measured agreement statistics expire after **90 days** without a successful
  workflow refresh; expired stats degrade Tier-B to `TIER-C` (fail closed).
- This policy document itself expires **one year** after activation (review
  required; the league data landscape changes).
- The ESPN date-window guidance in this pack's report (per-day requests) is
  tied to the live probe evidence and should be re-verified by the probe on
  every workflow run — a probe regression (single-date syntax failing) also
  degrades Tier-B to `TIER-C`.

## 7. What this policy must NOT do (non-negotiable, from issue #97)

1. No in-place edits to `provenance_ok` / PROVENANCE semantics in
   `savehumanity/pipeline.py`. Tier-B acceptance, if adopted, is a NEW
   explicitly-labeled gate with its own config flag, **default OFF**.
2. No silent loosening: any change to source tiers is a version bump with a
   visible changelog and owner sign-off.
3. No Tier-B trades before the thresholds in Section 3 are set by the owner
   and the rolling window meets `min_sample`.
4. No extrapolation: this pack measured NBA finals only. Other leagues
   (NFL/NCAAF/NCAAM/NCAAW) need their own measured windows before any Tier-B
   label applies there.

## 8. Open questions for the owner (Flagged for Review)

1. Is 0.995 finals agreement over ≥40 games acceptable, given both sources
   may share upstream data? (The report's Limitations section quantifies what
   the study can and cannot establish.)
2. Should the Tier-B cap be 0.25u or lower (e.g. 0.10u) during the first
   30 days of activation?
3. Should BR count as the "independent" source at all, or should a second
   independent source (e.g. the official league API once Tier-A is restored,
   or another provider) be required for corroboration?
4. Does the api.nba.com / cdn.nba.com probe path (claims #105/#106/#107)
   change the Tier-A outlook enough to keep Tier-B permanently off?

---

*End of draft template. Activation is a decision, not a default.*
