# Adversarial audit

> **Status 2026-12-04:** the public repo is now published at
> https://github.com/roosiq/relate-anti-slop with the `relate` topic, and the
> docs are served at https://anti-slop.ryancook.name. The Devpost submission is
> still open. Findings below are kept as the historical audit record. — full submission and the v0.5 extension

Date: 2026-12-03 · Scope: `/orig-host/relate-anti-slop` as shipped, plus the
v0.5 "graph as system of record" extension.

**Snapshot audited** (unchanged by this audit — the bundle hash was taken again
after all probes and matched):

| Item | Value |
|---|---|
| Bundle (post-remediation) | `anti-slop.rl` — 73,728 bytes, sha256 `a8fc8d6de0be3998412b19d358e3673e6ec3338dd96f3c8eba22a50b1e74f71f` |
| Graph (post-remediation) | `anti-slop-method-graph-v0.5` — 511 nodes / 535 relationships |
| Queries / assertions | 26 / 45 (0 failed) |
| Repeatability | {'graph': 10, 'info': 10, 'parquet': 10, 'results': 10} |
| Relate | Relate v1.5.0 |

The as-found snapshot (73,728-byte bundle, 562,670-byte zip, 503/535 graph) is
the tree the findings below were raised against; it is preserved as the record.

---

## Verdict

**As found (below): a strong, honest local prototype that was not submittable.**
The three gating findings — C1 (zip cannot rebuild), I1 (numeric abstention in
the graph), I2 (headline capability mostly did not fire) — have since been
**remediated and independently verified**. See "Remediation" below.

The engineering was real even before the fix: a fail-closed runtime, zero stale
document hashes, and a connected path from an executed finding to its evidence.
The public copy is unusually disciplined about what it refuses to claim. Post-
remediation the bundle is also self-contained, abstentions carry `null` rather
than a number, and bare-figure detection has a disclosed, measured coverage set.

**Still open:** publishing (public repo, `relate` topic tag, Devpost submission),
citation [5]/[8], and the product name. Those are owner decisions, not defects
fixed in this pass.

---

## Findings register

Tags: **[VERIFIED]** reproduced with tool output in this audit ·
**[INFERRED]** judgement from evidence, not directly reproduced ·
**[OPEN DECISION]** needs an owner call.

### CRITICAL

**C1 — The shipped zip cannot rebuild the graph on a clean machine. [VERIFIED]**

Six Python files reference three absolute external paths:
`/orig-host/relate-reader-burden`, `/orig-host/slop-wiki/wiki`,
`/orig-host/antemuse/public`. The zip contains 120 files and **none** of
those trees. `build.py:16-18` sets `READER_BURDEN` and does
`import pipeline as rb` from that unshipped directory; `build.py:167` globs the
unshipped wiki for `WikiPage` nodes; `diagnose.py:25` and several tests do the
same import.

Direct proof from an extracted copy of the zip:

```
extracted files: 120
contains relate-reader-burden: False
contains slop-wiki: False
contains antemuse: False
build.rb.__file__ = /orig-host/relate-reader-burden/pipeline.py   # OUTSIDE the zip
wiki files present: 24                                             # from the host, not the zip
```

`SUBMISSION.md` calls its demo script "exact commands, all verified"; step 6 is
`python3 build.py && ...`. It was verified **on this host only**, where those
directories happen to exist. On a judge's clone, `build.py` fails at import
before any `CREATE` runs. Local green tests therefore mask a hard portability
failure. This is the single most consequential finding.

*Impact:* Devpost "Documentation and reproducibility" (15 pts) and
"Functionality and completeness" (25 pts).

**C2 — The Devpost checklist is still not satisfied. [VERIFIED]**

`SUBMISSION.md` already admits no public repo, no `relate` topic tag, no Devpost
submission. Two further gaps found: there is **no `.git` repository at all**,
**no `LICENSE` file**, and **no install/prerequisite section in README** — no
`pip`, `cargo`, `curl`, binary download, or `relate` version requirement appears
anywhere in the README. A judge is never told how to obtain the `relate` binary
that every command depends on.

*Tag:* **[OPEN DECISION]** for publishing — it requires explicit authorization.

### IMPORTANT

**I1 — The graph contradicts its own abstention gate. [VERIFIED]**

`verify.py:55-63` asserts `value_created_correlation is None` and
`accuracy_vs_resolved_outcomes is None` — but it reads **only the two JSON
files**, not the graph. Meanwhile the v0.5 `AuditFinding` nodes store:

```
MATCH (f:AuditFinding) WHERE f.status='ABSTAIN' RETURN f.metric, f.value, f.note
  accuracy_vs_resolved_outcomes | value -1 | note "null / untested; -1 is a sentinel, NOT a measurement"
  value_created_correlation     | value -1 | note "null / untested; -1 is a sentinel, NOT a measurement"
```

So `verify.py` reports 44/44 green while a direct Cypher query returns a
**number** for exactly the two constructs the project refuses to measure. The
`status` and `note` mitigate a careful reader but do not prevent a naive one,
and no test guards it (`test_SOR3` checks raw text, not numeric abstentions).

*Fix:* omit `value` on abstention rows (or store the string `null`), and add a
graph-level assertion so the JSON gate and the graph cannot diverge.

**I2 — "Flags unsupported figures" is materially overstated. [VERIFIED]**

`CLAIM_PATTERNS['unsupported']` only matches `up to N%`, `Nx faster`,
`N% accurate/accuracy/effective/faster`, `#1`, `industry-leading`, `at scale`,
`trusted by thousands`. Adversarial inputs:

```
"Improves productivity by 300%."            -> 0 findings
"10x faster than the leading alternative."  -> 1 finding
"Cuts costs by 85% for every team."         -> 0 findings
"Boosts conversion 47% with no downside."   -> 0 findings
```

Three of four obvious bare-figure claims pass silently. The ranked
`unsupported` guidance ("Attach the measurement contract at the point of the
figure") therefore almost never fires. Novel hype recall is also partial: a
paragraph with eight hype phrases produced four findings (`best-in-class`,
`cutting-edge`, `revolutionary`, `world-class`); `unmatched`, `unprecedented`,
`next-generation` and `zero friction` were missed.

The docs say "hand-curated, not learned" — accurate, but the **magnitude** of
the gap is not disclosed, and the product description leads with this
capability.

*Fix:* widen the numeric patterns and publish a measured recall figure on a
held-out set, or soften the claim.

**I3 — Citation [5] does not support the sentence it cites. [VERIFIED]**

`BUSINESS-CASE.md`: "Plain-language practice already frames the issue as a
reader burden — whether a document can be **found, understood and used**. ISO
24495-1 and the US plainlanguage.gov guidance are the reference points.[5][8]"

Fetched `https://www.iso.org/standard/78907.html` abstract says only: "This
document establishes governing principles and guidelines for developing plain
language documents." The triad is absent. It is a real ISO 24495-1 definition —
it appears on the paid OBP preview
(`https://www.iso.org/obp/ui/en/#!iso:std:78907:en`) and in secondary sources —
but **not on the cited page**. `http://plainlanguage.gov` [8] 200-redirects to
`https://digital.gov/guides/plain-language`, whose fetched text also does not
state the triad.

`sources.py verify` passes because it checks ID/URL consistency, **not** that a
source supports a claim. This is exactly the failure mode the citation skill
warns about.

*Fix:* cite the OBP preview or a secondary source that quotes the definition
verbatim, or rephrase to what the cited pages actually say. Also update the
ledger URL for [8] to the canonical redirect target.

**I4 — "10/10 repeatability" is unscoped. [VERIFIED]**

`test_repeat.py` hashes `graph.json`, `relate info` output, parquet **file
contents**, and query results. It does not hash raw store-directory bytes. Two
fresh builds produced different raw directory hashes (`9a6915aaa0c94bc6` vs
`5b44d90dc2a3bf40`), with 5 differing files: 4 content-addressed parquet
**filenames** plus `manifest.json`. Logical content is stable; the claim should
say "logical outputs and parquet payloads", not "the store".

### MINOR

- **M1 [VERIFIED]** No test guards the `-1` abstention sentinel; a regression
  would not be caught.
- **M2 [VERIFIED]** Ledger entry [8] `http://plainlanguage.gov` is a redirect
  to `https://digital.gov/guides/plain-language` (200). The ledger should hold
  the canonical URL.
- **M3 [VERIFIED]** `SUBMISSION.md:35` demo `--text` fixture contains
  "It detects AI with 100% accuracy and is private by design" — an adversarial
  input, but a skimming judge could read it as a product claim. Add a comment.
- **M4 [OPEN DECISION]** `BRAND.md` deliberately introduces no product name;
  Devpost needs a project title. Owner decision, scoring risk on "Creativity".
- **M5 [INFERRED]** The `Document.sha256` snapshot caveat in README is
  overcautious: `verification.json` and `repeatability.json` are rewritten
  deterministically, and all 29 document hashes matched on disk. No defect.

---

## What passed (verified, not assumed)

- Fail-closed: `diagnose.py --graph /tmp/definitely-missing.rl` → **exit 2** with
  a clear error. No silent fallback.
- 25/25 named queries, 44/44 `verify.py` assertions, 45 TDD tests across 6
  suites, 10/10 logical repeatability, bundle equivalence, negative control.
- **0** stale or missing `Document.sha256` across all 29 documents; **0**
  `Query.row_count` mismatches across all 25 queries.
- Demo commands #1–#5 in `SUBMISSION.md` all execute with exit 0 (info, three
  Cypher queries, published text, `--file` on a real published page, PC suite).
- Citations [4] EU AI Act Art. 50, [5] ISO 24495-1, [6] GPTZero, [7]
  arXiv 2303.13408, [8] plainlanguage.gov — fetched and read in this audit.
  [1] Google spam policies and [2] BetterUp figures were verified against
  saved evidence earlier in this session, **not re-fetched here**. [7] is
  verbatim: "DIPPER drops detection accuracy of DetectGPT from 70.3% to
  4.6% (at a constant false positive rate of 1%)". An initial hypothesis that
  [7] was a misattribution was **disproved** — 2303.13408 is the DIPPER paper.
- No raw draft text, raw page text, or rendered CLI section headers in
  `graph.json`.
- No overclaims in public copy: every "detects AI" / "pricing" / "customers"
  hit is a prohibition in `BRAND.md`, an honest disclaimer, or the test fixture.
- Detector precision on clean inputs: 0 false positives on factual prose,
  "team" prose, hedged claims, and legitimate figures.
- Abstention gates in the JSON files remain `null / untested`.
- Audit was non-destructive: `anti-slop.rl` sha256 and mtime unchanged.

---

## Prioritized actions

**The two wins (do these first):**

1. **Make the zip self-contained.** Vendor `pipeline.py` + `fixtures.json` from
   `relate-reader-burden`, the 24 wiki filenames from `slop-wiki`, and the
   published-page evidence already in `published-pages-evidence.json` into the
   bundle; replace all `/orig-host/...` absolutes with paths relative to
   `__file__`. Add a `relate` install/version line to README and a LICENSE.
   Then prove it by rebuilding from an extracted zip with the host paths hidden.
   This is the only change that lets a judge reproduce the graph.
2. **Fix I1 and I2 together.** Drop the `-1` sentinel from abstention rows and
   add a graph-level gate; widen the unsupported-figure patterns and publish a
   measured recall number (or soften the product description). These are the two
   places where the submission says one thing and the artifact does another.

**Secondary:** fix citation [5]/[8]; scope the repeatability claim; add the
demo-fixture comment; decide the product name.

---

## Remediation (authorized pass: C1 + I1 + I2)

spec: `specs/changes/audit-remediation/`.

**C1 — self-contained bundle. RESOLVED.** Added `vendor/` containing
`pipeline.py`, `fixtures.json`, 24 wiki filenames (`wiki-pages.json`), 22 real
published pages, `sources.py` + `_hermes_home.py`, `diagram_primitives.py`, and
a provenance `README.md`. Every shipped Python now resolves inputs relative to
`__file__`; `build.py` reads `wiki-pages.json` instead of globbing an external
dir; temp dirs use the default temp location; `build_published_evidence.py
--roots` defaults to the vendored pages; `SUBMISSION.md` demo #4 points at the
vendored page. README gained a Prerequisites section (Relate v1.5.0, Python 3
stdlib only, no network) and the project gained an MIT `LICENSE`.
`test_clean_room.py` (6 tests) guards regression. **Zero** `/orig-host/...`
runtime paths remain in shipped Python.

**I1 — graph-level abstention. RESOLVED.** Abstention `AuditFinding` rows now
omit `value` entirely and set `abstains: true`. Query
`26-abstention-integrity.cypher` returns two rows with `value: null`;
`verify.py` has a graph-level gate, and `test_SOR9` / `test_CR6` guard it. The
JSON gates remain `null / untested`.

**I2 — unsupported figures. RESOLVED.** Widened
`CLAIM_PATTERNS['unsupported']` with clause-initial claim verbs, percent +
outcome nouns and `Nx` multipliers; fixed two patterns whose trailing word
boundary after `%` could never match. Added `test_claim_figures.py` (RED gate:
5 of 6 claims missed + coverage file absent → final 4/4 OK) and
`claim-coverage.json` (6/6 claim probes flagged, 0/5 clean controls fired).
Product copy in `SUBMISSION.md`, `BUSINESS-CASE.md`, `BRAND.md` and `README.md`
now states coverage is hand-curated and partial. Existing
`test_published_copy.py` remains green. **This is a coverage measurement, not
validation.**

**Also closed:** I4 (hardcoded totals removed from docs; counts now read from
`manifest.json`, `results/_run_summary.json`, `verification.json`), M1
(abstention regression tests), M5 (all 36 document hashes matched after the
final build).

**Still open:** C2 publishing, I3 citation [5]/[8], M2 canonical URL, M3 demo
fixture comment, M4 product name.

### Re-verification (fresh, post-remediation)

- `test_claim_figures.py` RED: `Ran 4 tests / FAILED (failures=2)` → 4/4 OK.
- Eight TDD suites, 56 tests, all OK: 8/8, 7/7, 7/7, 7/7, 8/8, 9/9, 4/4, 6/6.
- Build 511/535 `anti-slop-method-graph-v0.5`; 26/26 queries; 45/45 assertions; 10/10 repeatability; bundle equivalence; negative control.
- Clean-room: final zip extracted to scratch; `python3 build.py` and the CLI run
  there with `build.rb.__file__` inside the extracted tree.
- Read-only proof: bundle + parquet + WAL hashes and mtime unchanged across two
  real CLI runs.
- Citation QA exit 0 on `BUSINESS-CASE.md` and `BRAND.md` using the vendored
  `sources.py`; image paths resolve.
- Abstention gates unchanged in JSON; `/orig-host/antemuse` working tree
  untouched; nothing pushed, published, tagged, submitted or deployed.

## Honest limits of this audit

- All probes ran on this host, where the three external repos exist. C1 was
  demonstrated structurally (missing files + proven external import) in the
  as-found pass, and by a clean-room extraction of the remediated zip. The
  host's external directories were never removed or renamed.
- Citation checks used fetched page text for [1], [2], [4], [5], [6], [7], [8];
  [3] HBR was not re-fetched (paywalled) and its claim is a weak "published a
  related account" statement.
- No human-resolved verdicts exist, so nothing here validates detector
  accuracy, usefulness, or value created. That remains `null / untested`.
- No judging, competitor, or uniqueness study was performed. "Strong" and
  "not submittable" are engineering judgements, not scores.
- This audit did not modify the submission under review.

---

## Next decision

The fix pass is complete and verified. The next decision is **publishing**:
a public GitHub repo tagged `relate` and the Devpost submission. That is the
only remaining step between this verified local build and an enterable hackathon
entry, and it still needs your explicit go-ahead.
