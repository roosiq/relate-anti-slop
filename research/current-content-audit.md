# Audit — the site content as of 2026-12-04 (SUPERSEDED)

> **SUPERSEDED 2026-12-04.** Every finding below was applied in the same-day
> reader-first rewrite (`specs/changes/reader-first-site/`). The quotes describe
> the *previous* page and no longer describe the deployed site. Kept as the
> verified record of what was delivered and replaced. Current deployment:
> version `026d8d17-7982-41e7-b3df-564697a8c85e`.

**Verdict:** the page is honest, technically clean and passes every automated
check we have. It is also **not a landing page**. It is an audit report written
for a hackathon judge, and its central promise is not delivered by the product
it describes. All three lanes return "nothing flagged" on it, which is the
blind spot, not the all-clear.

**Source artifact (pulled first, 2026-12-04):** `https://citation-needed.r-k-cook.workers.dev/` —
HTTP 200, `text/html`, 10,311 bytes, sha256 `cecc26a6015701dacd23…`, 4,020
chars of prose in 99 text nodes, truth strip present, 3 `data-pending`
placeholders. Source file: `/home/ryan/relate-anti-slop/site/src/index.html`
(line numbers below). Captured runs: `research/current-content-audit-evidence.txt`.

---

## Register

- **[VERIFIED]** — reproduced with a fetched page body, a real CLI run or a
  measured count on this host.
- **[INFERRED]** — editorial judgement about the reader's experience.
- **[OPEN DECISION]** — needs the owner; not resolved here.

Nothing in this document changes the site, the graph, the code or the deploy.

---

## Findings, ranked by impact

### F1 — The page is an audit report, not a landing page [VERIFIED]
**Evidence.** All six `<h2>` headings, verbatim from lines 53, 91, 103, 117,
129, 140:

> What it finds · What it does not do · Why a saved file helps · What we know,
> and what we do not · Run it · Sources

Measured: **6/6 headings are about the tool; 0 are about the reader's problem.**
**Why it matters.** A reader with a landing page to fix cannot tell what they
would get, why they would care, or what to do. "Why a saved file helps"
(line 103) is a section about our graph internals.
**Action.** Replace the six-section structure with: reader problem → one worked
example → what the check does → honest limit → one action.

### F2 — The hero makes a capability claim the product does not deliver [VERIFIED]
**Evidence.** Line 42, verbatim:

> "Paste a page you are about to publish. [citation needed] points to words
> that promise something the page does not back up, and asks you for the
> evidence."

Measured on this host (`research/content-fix-worked-example.txt`):
`--mode published` returns **0 findings** on `Industry experts argue our
platform leverages a robust framework, boosting productivity by 300%.` and
only **3/8** on eight natural sentences containing figures. The tool also
returns **0 findings** when run on the hero sentence itself.
**Why it matters.** The site commits the exact "promise without proof" it says
it catches.
**Action.** Either fix the detector first (see F7) or narrow the claim to what
is measured, with the measurement contract beside it.

### F3 — The headline stat hides its population [VERIFIED]
**Evidence.** Line 120: `6 of 6` / "test sentences with a bare number were
flagged". Line 124 does disclose it in a footnote: "These are eleven short
sentences we wrote ourselves." But the stat panel label carries no population,
and the adjacent measured reality is **3/8 on natural sentences**.
**Why it matters.** Per the project's own public-copy rule, a measurement claim
must state its population at the point of the figure, and exact test counts do
not belong in public copy at all — they go stale.
**Action.** Remove the stat panel from public copy; put the numbers in a dated
evidence document. If a figure stays, put population and exclusions beside it.

### F4 — No worked example [VERIFIED]
**Evidence.** Line 86, verbatim:

> A real example: on one published page the tool pointed at <code>leverage</code> and asked what the product actually does.

(Source line 86, reproduced with its markup.)

That is a *mention* of an example, not an example. The six category cards
(lines 56–84) show `<code>` fragments such as `detects AI` and `300%`, but
there is **0** input → exact flag → question asked → improved sentence
sequences anywhere on the page. The real worked example produced on 2026-12-04
is not on the site.
**Action.** Put one real before/after on the page. It is the single highest-value
edit: it demonstrates the product instead of describing it.

### F5 — Nearly half the sentences are disclaimers [VERIFIED]
**Evidence.** Measured on the fetched prose: **26 of 54 sentences (48%)**
contain a negation (`not`, `never`, `no`, `nothing`, `does not`, …). Verbatim,
lines 42, 92, 94–96, 98, 124:

> "It never says who wrote the text, and never says whether the text did any
> good."
> "Three questions this tool deliberately does not answer. They are not
> scored, and no number is invented for them."
> "We have not measured accuracy against real human decisions, and we do not
> claim the tool improves anything."

Lines 94–96 carry three "Not covered" badges.

**Why it matters.** Honesty is required; the *proportion* is the problem. A
first-time reader meets a wall of what the product is not before learning what
it is. `public-product-copy` calls for one quiet truth strip plus a draft-only
status page — not scattered caveats in body copy.
**Action.** Keep the truth strip (it is correctly flag-injected and
first-screenful). Collapse the three "Not covered" bullets and the negated
body sentences into one short limit line; move the rest to `/status`.

### F6 — The anti-slop page uses Wikipedia's documented AI-writing patterns [VERIFIED]
**Evidence.** Verbatim, line 98:

> "It is not a verdict about the writer, the truth, or the result."

— negative parallelism plus a rule-of-three triad. Line 42 supplies "It never
says … and never says …". The structural prototype in
`research/parsing-probe-run.txt` found **5 rule-of-three hits in 54 sentences**
of the live prose (lines 108–112 of the evidence run). Wikipedia's `WP:AISIGNS`
documents both as LLM-associated patterns; our own registry records them as
`L04` and `L07`.
**Why it matters.** These are weak cues on their own and legitimate in human
writing — but a page whose entire subject is detecting bad writing should not
be dense with the field's named tells.
**Action.** Secondary. Rewrite the worst two sentences after F1–F4.

### F7 — "0 findings" was reported as clean copy [VERIFIED]
**Evidence.** Evidence run lines 28 and 32, verbatim from the CLI on the
fetched prose:

> "Nothing flagged. No unsupported claim shapes found."
> "No fixes needed: no unsupported claim shapes detected."

Style mode line 78: "No word swaps needed. The text already uses plain words,
so nothing was changed." In the 2026-12-03 handoff I reported this as evidence
the copy was clean.
**Why it matters.** A hand-written lexicon cannot see framing, omission,
self-reference or claims about itself. Detector silence was never evidence of
quality.
**Action.** Add a framing/presence inventory as a separate deterministic lane
(registry `S01`, `S10`, `P12`); never infer quality from an empty finding list.

### F8 — Implementation internals in public copy [VERIFIED]
**Evidence.** Line 103 heading "Why a saved file helps"; line 104 "You can see
all of that in a file you can inspect."; line 112 verbatim:

> "The same file also holds the project's own records: its checks, its
> results, and five example runs."

**Why it matters.** Violates the standing plain-language rule: internal
identifiers and system internals belong in internal docs, not on a public
page. A reader who does not know the codebase cannot use this section.
**Action.** Delete the section; one sentence about graph-sourced fixes belongs
in the README, not the hero page.

### F9 — The reader's own text is nearly absent [INFERRED]
**Evidence.** Measured: **24 of 54 sentences** have the tool/check/product as a
subject candidate; `you / your / reader` appear only **8 times** across 4,020
chars. The reader's text appears once, as "a page you are about to publish"
(line 42).
**Why it matters.** The page describes the tool, not the reader's problem. This
is the same defect as F1 seen from the sentence level.
**Action.** Resolved by F1's restructure; no separate edit.

### F10 — No way to use the product from the page [VERIFIED]
**Evidence.** Line 44 "Run the check" is an anchor to `#run`, which renders CLI
commands (lines 132–134): `python3 diagnose.py --mode published --text "..."`.
There is no text input or submit control on the page (checked against the live
DOM).
**Why it matters.** Honest for a local prototype, but it is a docs page, not a
product surface.
**Action.** Secondary, and gated on the open decision about whether the preview
ever becomes interactive.

---

## What is actually clean [VERIFIED]

Do not rewrite these; they are working correctly.

- Truth strip is first-screenful and injected from `DRAFT_MODE` (not hardcoded
  into copy); `/status` 404s when the flag is off — verified on 2026-12-03.
- 3 `data-pending` placeholders present in the raw HTML; no invented price,
  customer, uptime, SLA, certification or outcome.
- Prohibited-claim grep passes with `<code>`/`<pre>` examples excluded; the
  `detects AI` / `100% accurate` strings are quoted detected spans, not claims.
- No external runtime requests; shadcn dark tokens; text contrast verified
  earlier (foreground 19.06:1, primary 6.81:1, muted 7.76:1).
- Abstentions are honest: accuracy is labelled "Not measured" (line 122), and
  the page says "we do not claim the tool improves anything" (line 124).
- Deployed surface: 35/35 live checks, desktop/mobile browser pass, no console
  errors, no broken images, no overflow.

---

## Prioritized actions

**The two wins (do these first):**

1. **One edit to hero + section 04 + section 01** — lead with the reader's
   problem, put one real worked example on the page, and remove the `6 of 6`
   stat panel. Fixes F1, F2, F3, F4 and most of F9 in a single rewrite. Highest
   reader impact, lowest cost.
2. **Implement `A01` + `W06` + `W08` as RED-tested rules** — the measured
   figure-rule gap (3/8 → 8/8 structural), trailing-participle analyses and
   vague attributions. This is what makes the hero claim true rather than
   merely reworded.

**Secondary:**

3. Collapse the negation load (F5), delete "Why a saved file helps" (F8),
   rewrite the two worst triads (F6), and add a framing-inventory lane (F7).
4. The in-page affordance (F10) is gated on an open product decision, not a
   copy fix.

---

## Honest limits

- Prose was extracted from the rendered page body with `<code>`/`<pre>`/`head`
  excluded; the 54-sentence count is an approximation from a single
  segmentation regex, not a pinned tokenizer.
- "0 sections about the reader's problem" is a classification of six `<h2>`
  headings, not a semantic judgement of every paragraph.
- The 3/8 and 8/8 figures come from eight authored probe sentences, not a
  held-out corpus; they are a coverage demonstration, not validation.
- The prototype detectors are structural regex approximations, not a POS
  tagger. Accuracy and value created remain `null / untested`.
- No user research, no switch interviews, no human-resolved verdicts. The
  "reader" and "problem" statements are hypotheses.
- This is an audit only. No code, graph, site, deploy, name or domain changed.

---

## Open decisions

1. **Product name** — `[citation needed]` remains a proposal, not signed off.
2. **Whether the fix-resolution ledger is built** — prior research only.
3. **Whether the preview ever becomes interactive or gets a custom domain** —
   currently a labelled `DRAFT_MODE=true` preview on `workers.dev`.

**The one decision that unblocks the work:** approve the reader-first rewrite
(F1–F4) as the next change, or keep the current honest-but-internal framing
and implement the detectors first. Recommended: the rewrite and the detectors
in the same pass, since neither is useful without the other.
