# Published-copy lane — independent modern-judge evaluation (2026-12-06)

> **Superseded 2026-12-07 (portability audit):** the local Qwen endpoint `127.0.0.1:8094` described below was removed. Both opt-in LLM lanes (`--llm` and `--construct`) now run through the user's agent harness via `hermes_lane.py`. The frozen results below remain valid as recorded evidence for the implementation that was judged; no re-judging was done.

**Question asked:** does the tool do a good enough job at the simple thing it
claims — flag the slop in a piece of copy and ask one useful question per flag?

**Verdict: no.** It is precise but under-inclusive. What it flags is genuine
slop; it misses most of the slop in front of it. This is a diagnostic check, not
improvement evidence.

## Method

- **14 slop excerpts + 3 clean controls**, verbatim from 8 real public product
  pages fetched 2026-12-06 (Notion, monday.com, Asana, HubSpot, Salesforce,
  Zendesk, Intercom, Airtable, ClickUp, Wrike). Each excerpt was checked to be
  an exact substring of the fetched page prose; each source page has a recorded
  SHA-256. IDs `S01`–`S14` (slop) and `C01`–`C03` (controls).
- Full source list, hashes, verbatim excerpts, tool stdout, and every judge
  response live in the scratch evaluation bundle:
  `/orig-host/.hermes/cache/scratch/anti-slop-design-review/`
  (`eval-samples.json`, `eval-runs.json`, `judge-responses.json`,
  `eval-summary.json`, `source-pages.json`). No raw page text is stored in this
  repo artifact — IDs and hashes only.
- The tool was run for real, once per excerpt:
  `python3 diagnose.py --mode published --text <excerpt>` (exit 0 on all 17).
- **5 modern independent judges**, blinded to the tool's identity, each scoring
  all 17 samples against a fixed rubric (real spans, correct/wrong flags, missed
  spans, question usefulness, coverage, good-enough verdict). All are current
  2026-era frontier models from five different vendors:
  - `~google/gemini-neon-latest` (Google)
  - `anthropic/claude-sonnet-5.5` (Anthropic)
  - `openai/gpt-6.2-astra` (OpenAI)
  - `~moonshotai/kimi-pro-latest` (Moonshot)
  - `~deepseek/deepseek-pro-latest` (DeepSeek)
- 85/85 judge responses collected (17 × 5). No response was imputed; 17 calls
  that returned empty content were retried with a larger token budget and all
  succeeded. Served through the account's own Nous inference credential.

## Results

| Measure | Result |
|---|---|
| Slop samples where the tool flagged anything | 9 / 14 |
| Slop samples where the tool was completely silent | 5 / 14 (36%) |
| Flagged spans judged genuine / not genuine (summed over 85 responses) | 49 / 1 — precision proxy **0.98** |
| Judge-listed missed slop spans across the slop samples | 126 |
| Slop samples with a majority (>=3 of 5) "good enough" vote | **3 / 14** |
| Samples unanimously "not good enough" (0/5) | **11 / 17** |
| Per-judge "good enough" rate | Google 6/17, Anthropic 5/17, OpenAI 4/17, Moonshot 5/17, DeepSeek 3/17 |
| Clean controls where the tool raised a false alarm | 0 / 3 |
| Clean controls where a judge still listed real slop | 3 / 3 (see limits) |

Every slop sample the tool was silent on received **0/5** good-enough votes.
The three samples that passed (`S01`, `S07`, `S08`) were short, single-flag
cases: a bare "up to N%" figure and two inflated adjectives.

## Why it misses (mechanism, from `research/detector-rules.json`)

The published lane is a fixed regex lexicon, not a detector of the construct.
Its numeric rules are literal shapes: `up to \d+%`, `\d+x faster`,
`(improve|boost|deliver|...)\b[^.!?]{0,48}?\b\d+%`,
`\d+% (improvement|increase|reduction|...)`, `industry-leading`, `#1`,
`at scale`, `trusted by thousands`. A bare percentage in any other phrasing —
`85% of Fortune 100 companies choose X`, `averaging 76% across N customers`,
`many seeing over 85%` — matches nothing. Vague benefit phrases such as
"significant efficiency gains" are outside the lexicon entirely. On one sample
the tool flagged `industry leading` but attached the question
"What measurement contract backs this figure?" to a phrase that is not a
figure, while ignoring three real numbers in the same sentence.

## Gap taxonomy — what the judges named that the tool missed

126 missed-span mentions across 85 responses, 41 distinct normalized phrases.
Counts below are judges out of 5 naming the gap on that sample; variants of the
same phrase were unioned. Full source-page text, verbatim excerpts, tool stdout
and judge outputs live in the scratch bundle; only sample IDs and short quoted
spans appear here.

**A. Bare numbers outside the allowed shapes (all 5 judges, S05 / S11)**
- `S05` — a bare `X% of Y companies choose Z` statistic: 5/5.
- `S11` — `averaging 76%`, `12,000+ customers`, `many seeing over 85%`: 5/5.
- Mechanism: `DR054` (`\d+%`) only fires inside `structural_claim_findings`,
  which requires a change verb from `DR053`'s fixed list
  (`improv*|boost*|increas*|reduc*|cut*|sav*|accelerat*|grow*|rais*|lower*|
  deliver*|generat*|...`) before the figure, within 90 characters, with no
  hedge. `choose`, `averaging`, `seeing` are not on that list. The lexicon's
  `unsupported` rules are literal shapes: `up to \d+%`, `\d+x faster`,
  `\d+% accurate|...`, `\d+% improvement|...`, `industry-leading`, `#1`,
  `at scale`, `trusted by thousands`. The tool caught `up to 91%` (S01) and
  `up to 80%` (S10) but missed every other percentage in the set — i.e. it
  matches the shape, not the number.

**B. Vague capability / outcome promises with no figure (largest group)**
- `S02` `the new way`, `drive business results` — 5/5.
- `S03` `get complex work done in minutes`, `build any tool`,
  `automate manual work` — 5/5 each.
- `S04` `understands your work`, `keeps projects moving`,
  `gets smarter over time` — 5/5 each.
- `S10` `continuously learn from every interaction`,
  `handle more complex workflows`, `deliver better outcomes` — 5/5.
- `S13` `significant efficiency gains` — 5/5.
- `S14` `ramp up productivity`, `securely` — 5/5 each.
- `S06` `direct, timely, and personalized customer engagement` — 5/5.
- `S07` `suite of content tools` — 1/5.
- Mechanism: no rule for benefit verbs, comparatives (`better`, `smarter`,
  `more complex`) or unqualified outcome nouns without an attached figure.
  `vague_assertion` has only 7 fixed phrases (`a wide range of`,
  `everything you need`, `all-in-one`, `endless possibilities`, `countless`,
  `solutions for`, `unlock potential`).

**C. Superlatives and absolutes outside the fixed list**
- `S09` `unmatched growth`, `reinvented sales process` — 5/5 each.
- `S12` `no technical expertise required` — 5/5.
- `S08` `entire sales team` — 2/5.
- `S03` `build any tool`, `S10` `every interaction` — universal quantifiers.
- Mechanism: `inflation` covers `best-in-class`, `cutting-edge`,
  `game-changing`, `revolutionary`, `reimagine`, `world-class`, but not
  `unmatched`, `reinvented`, `no X required`, `any`, `every`, `entire`.
  `certainty` covers `100%`, `guaranteed`, `always`, `never wrong`,
  `zero risk`, `fully secure`, but not a bare `securely` or a
  `no expertise required` claim.

**D. Question-quality defects (separate from missed spans)**
- Of 45 non-`n/a` question votes: 18 `yes`, 26 `partial`, 1 `no` — 27/45
  (60%) not fully useful.
- Generic question reused verbatim for every `inflation` flag
  ("What does the product actually do, in plain words?"); judges said it does
  not ask what `best` is measured against (S07), does not target the
  superlative (S12), and does not target `seamless` (S14).
- Mismatched question: on `S11` "What measurement contract backs this
  figure?" was attached to `industry leading`, which is not a figure — 1 judge
  rated the question `no`, others called it "clunky, mismatched".
- Jargon: "measurement contract" called out by 6 responses (S01, S11, S13).
- Hedge ignored: `up to 91%` (S01) flagged without addressing `up to`.
- Span truncation: `S13` flagged `delivered 384%` rather than the full
  `384% ROI over three years`.

**E. One precision dissent**
- `S13` `unlock` judged not genuine slop by 1 of 5 judges (the only wrong flag
  out of 50 flag-judgements). Minor.

**F. Gaps in our own evaluation that the judges exposed**
- The 3 clean controls were not clean. `C02` had 4/5 judges list real slop
  (`every agent action across your organization`, `real-time` — absolutist
  and hedged wording); `C01` 1/5 (`Accurate as of December 2023`); `C03` 1/5.
  The 0/3 false-alarm result is therefore a lower bound.
- The question/span mismatch and the generic-question problem were not
  measured by any existing gate; they surfaced only through the judge rubric.
- Coverage across all 85 responses: 40 `poor`, 24 `partial`, 21 `good`.

## Relation to the existing audit

This reproduces the direction of `accuracy-and-value-audit.json` (2026-12-03):
balanced accuracy 0.512, sensitivity 0.357, two trivial baselines beating the
detector, and "value is low false alarms, not finding burden". That audit
measured the *ambiguity* lane on complaint prose; this one measures the
*published-copy* lane on real marketing copy, with independent model judges.
Both point the same way: high specificity, low recall.

## Honest limits

- **Model-adjudicated, not human-reviewed.** Five LLMs are independent models,
  not five independent humans. Their verdicts agree strongly but carry shared
  failure modes.
- **17 samples is a smoke test, not accuracy evidence.** It does not meet the
  standing bar of >=2,000 provenance-backed `(draft, intent, resolved outcome)`
  instances, held-out source-diverse calibration, or a protected final set.
  Construct validity and value created remain unmeasured / abstained.
- **The clean controls are not perfectly clean.** Several judges read hedging
  or absolutist wording into them; one judge called a date footnote an
  "unsupported accuracy claim". False-alarm rate is therefore a lower bound.
- **Source pages are live marketing pages**, not developer drafts. They are the
  published-copy lane's intended input, but they are not resolved outcomes.
- No model output in this evaluation was used to retrain or tune the detector.
- No deploy, no commit, no push.

## What this means for the copy

The docs page was simplified in the same pass to name the simple thing plainly
("points at inflated words and bare numbers and asks one question about each")
and to state the limit up front: "It matches a fixed list of words and numbers.
It misses plenty." Any copy implying reliable slop detection would overclaim.

---

## Post-fix re-evaluation (2026-12-07)

The six gap families were remediated in `specs/changes/published-lane-gap-remediation/`.
The same five modern independent judges re-scored the tool, blinded, with 285/285
post-fix responses collected (2 empty-content calls retried). Full artifacts:
`specs/changes/published-lane-gap-remediation/acceptance.md`.

| Set | n slop | Tool flagged | good-enough votes | majority-good samples | precision proxy | judge-listed missed spans |
|---|---|---|---|---|---|---|
| Diagnostic, pre-fix | 14 | 9/14 | 14/70 (20%) | 3/14 | 0.98 | 126 |
| Diagnostic, post-fix | 14 | 14/14 | 52/70 (74%) | 11/14 | 0.980 | 30 |
| Held-out calibration, post-fix | 21 | 16/21 (pre-fix 0/21) | 43/105 (41%) | 8/21 | 0.939 | 109 |
| Protected-final, post-fix | 12 | 9/12 | 11/60 (18%) | 1/12 | 0.900 | 60 |

Question usefulness on the diagnostic slop set went from 18 yes / 26 partial /
1 no to 45 yes / 24 partial / 1 no. Coverage went from 40 poor / 24 partial /
21 good (all 85 pre-fix responses) to 52 good / 17 partial / 1 poor on the
post-fix diagnostic set.

**What this means.** All six identified gaps are closed on the diagnostic set
and every repository gate is green (63/63 `verify.py`, 33/33 test suites).
But on fresh copy from five further unseen domains the tool is still judged
good enough only 18% of the time, with 60 further missed spans named. The
underlying limitation — a fixed deterministic rule list rather than a detector
of the construct — is unchanged. This is engineering repair with diagnostic
validation, **not improvement evidence**: no >=2,000 provenance-backed
`(draft, intent, resolved outcome)` triples, no independent human adjudication,
and `accuracy_vs_resolved_outcomes` / `value_created` remain ABSTAIN. The
held-out set was used to decide to generalize three rule families, so it is a
calibration set; protected-final was measured once with no tuning.

**Disclosures.** One diagnostic "clean" control (`C02`) is now flagged by the
universal-quantifier rule; 4/5 judges had already called that same control
absolutist in the pre-fix run, so it was never clean. All 7 authored controls
on held-out and protected-final stayed quiet. `views/build_trace.py` was
updated to measure (rather than assert away) the bare-percentage residuals now
flagged in its page-sourced "corrected" copies; both trace artifacts were
regenerated and `views/test_live_trace.py` passes 121/121. No deploy, commit
or push.

---

## Redo of the simple-functionality test (2026-12-07)

The owner asked to **redo** the test after the remediation. Re-running the 14
diagnostic samples would only measure memorization, so this round uses a
**fresh, untouched** sample set:

- **16 verbatim slop excerpts** from **8 public domains never used in any
  earlier round**: `gong.io`, `clari.com`, `outreach.io`, `apollo.io`,
  `gainsight.com`, `zoominfo.com`, `jasper.ai`, `writer.com`. Every excerpt is
  an exact substring of fetched HTML; page SHA-256 and text SHA-256 are
  recorded. Samples were selected with a neutral claim-like linguistic marker,
  **not** by running the detector. (10 URLs attempted; `6sense.com` returned
  HTTP 403 and `drift.com` returned a 334-byte redirect stub, so neither was
  used.)
- **4 authored clean controls**, all genuinely factual.
- The same **5 modern independent judges** (`~google/gemini-neon-latest`,
  `anthropic/claude-sonnet-5.5`, `openai/gpt-6.2-astra`,
  `~moonshotai/kimi-pro-latest`, `~deepseek/deepseek-pro-latest`), blinded,
  same rubric. **100/100** responses collected (1 empty-content call retried
  successfully); none imputed or synthesized.
- Pre-fix output measured with `git show HEAD:diagnose.py` + the pre-fix
  `anti-slop.rl` bundle, for a clean before/after on fresh data.

| Measure | Diagnostic (trained-on) | Held-out | 1st protected-final | **Fresh redo** |
|---|---|---|---|---|
| good-enough votes | 52/70 (74%) | 43/105 (41%) | 11/60 (18%) | **24/80 (30%)** |
| majority-good samples | 11/14 | 8/21 | 1/12 | **4/16** |
| tool flagged (slop) | 14/14 | 16/21 | 9/12 | **6/16** |
| precision proxy | 0.980 | 0.939 | 0.900 | **1.000** |

- Deterministic on fresh data: **pre-fix 0/16 flagged → post-fix 6/16**.
- Coverage on fresh data: 22 good / 8 partial / **50 poor**. Question
  usefulness: 26 yes / 4 partial / 1 no / 49 n/a (the tool was silent on 10
  samples). Judges listed **136 missed phrases**; the 45 phrases the tool did
  flag were **all judged genuine slop** (45 correct / 0 wrong).
- Clean controls: tool raised **0/4** flags; judges named **0** genuine slop
  phrases on them, so the controls are genuinely clean this time.
- Judge agreement is consistent, not one harsh outlier: per-judge good-enough
  counts were 5, 5, 4, 4, 6 out of 16.
- Samples the tool missed entirely (10/16): "Send pipeline to the moon…",
  "Create predictable revenue in an unpredictable market", "Outreach AI
  agents act as teammates…", "With visibility into everything…", "Gainsight
  gives your people and AI agents the context…", "See the whole customer…",
  "Everything your company knows about an account in one place…", "Forty
  plays you can run on day one…", "Make every seller your best seller",
  "Intelligence compounds as your teams work…".

**Answer to the original question — does it do a good enough job at that
simple thing yet? No.** On genuinely fresh copy, ~70% of judge votes say the
checker is not good enough and 10 of 16 slop sentences get no flag at all.
What the remediation bought is **precision, not coverage**: every flag it does
raise is correct, and the fix lifted fresh-data detection from 0/16 to 6/16,
but it still misses most vague capability/outcome claims because those are
phrasings a fixed rule list has not seen. The public copy's "It misses plenty"
is accurate. This remains diagnostic validation, not improvement evidence:
no >=2,000 provenance-backed `(draft, intent, resolved outcome)` triples, no
independent human adjudication, accuracy and value remain ABSTAIN. No rules
were added or tuned on this redo set, so it is a clean (if small) estimate.
No deploy, commit or push.

---

## New gaps named by the fresh redo (2026-12-07)

The 5 judges listed **136 missed phrases (57 distinct)** across the 16 fresh
samples. Grouped against the original A–F taxonomy:

**Resolved on fresh data (no new gap here).**
- **A** bare numbers: `R07` "Join over 600,000 companies using Apollo" was
  flagged and got 5/5 good-enough votes.
- **D** question *wording*: 26 yes / 4 partial / 1 no; the "no" was on a
  sample the tool missed entirely, and the partials are coverage-driven, not
  jargon ("measurement contract" is gone).
- **E** precision: **0 wrong flags across 100 responses** (45 correct / 0 wrong).
- **F** clean controls: tool **0/4** flags, judges named **0** real spans on
  them — genuinely clean this time.

**N1 — universal quantifiers beyond the noun whitelist (new mechanism).**
`DR144` matches `every|entire|whole|all` only when followed by a bounded noun
list (`app|agent|team|layer|time|memory|business|detail|version|tool|process|
file|decision|conversation|need|work|data|product|company|organization`).
Unanimous 5/5 misses: `everything your company knows`, `agents that use all
of it`, `nobody working from their own copy`, `visibility into everything
surrounding your deals`, `the whole customer`, `across the whole journey`,
`make every seller your best seller`, `across the full revenue lifecycle`,
`signals nobody else collects`. Negation-absolutes (`nobody`, `no one`,
`nothing`) have no rule at all. Root cause: the fix is a whitelist, not a
quantifier detector.

**N2 — idiom / metaphor hyperbole (genuinely new family).**
`send pipeline to the moon`, `to the moon`, `intelligence compounds as your
teams work`, `make every seller your best seller`. The original `slogan` family
covered rhetorical questions only. Judges: 4/5, 5/5, 4/5, 5/5.

**N3 — open-ended benefit verb + vague object (family B still open; now proven phrasal).**
`take on real work`, `act as teammates`, `generate more pipeline`, `close more
revenue`, `turn pipeline into closed revenue`, `retain and grow more
customers`, `take the right actions`, `the context to act at the right
moment`, `outputs get more refined and compliant`, `create predictable
revenue`. None appear in the 19 added lexicon rules, which are phrases taken
from the 14 diagnostic samples. This is the fixed-list limitation measured
directly on unseen copy.

**N4 — adjective whitelist for comparatives / superlatives (new mechanism).**
`DR145` covers `smarter|faster|easier|better|more agile|more fluid|more
efficient`. Fresh misses: `more refined`, `more compliant`, `best seller`,
`targeted and efficient`, `predictable revenue`, `and more`, `Scale`. Same
whitelist problem as N1.

**N5 — shallow flags (new).** On `R01` and `R14` the tool caught 2 spans each,
but judges listed 15 and 21 real spans and named 7 and 10 further misses;
4/5 and 1 judge rated the questions `partial`/`no` because they probe only the
spans that were flagged. Original gap D was about wording; this is incomplete
coverage producing incomplete questions. The other 4 flagged samples had **0**
judge-listed misses — when the tool engages fully it is clean.

**Severity.** 10/16 samples were completely silent; on **9 of those 10 all
five judges independently named a miss** — unanimous failures, not borderline.
This is a recall problem, not a precision or trust problem: everything the
tool does flag is correct. No rules were added or tuned on this set.

---

## AC8 test of the new-gap requirements (2026-12-07)

R1–R5 were specified in `specs/changes/published-lane-new-gap-requirements/`
and built as 7 graph-resident structural rules (`DR147`–`DR153`). This is the
**fresh independent test**; the 16-sample redo set was used as a calibration
set to derive the requirements and is no longer a clean estimate.

**Set.** 16 verbatim slop excerpts from 10 public domains never used in any
earlier round (`freshworks.com`, `pipedrive.com`, `zoho.com`, `basecamp.com`,
`coda.io`, `loom.com`, `amplitude.com`, `mixpanel.com`, `klaviyo.com`,
`attio.com`) plus 4 authored clean controls; page and text SHA-256 recorded.
Selected with a neutral claim-like marker, not by running the detector. Same 5
modern independent judges, blinded, same rubric: **100/100** real responses,
none imputed. No rules added or tuned on this set.

| Measure | Diagnostic | 1st protected-final | Redo (calibration) | **AC8 fresh** |
|---|---|---|---|---|
| good-enough votes | 52/70 (74%) | 11/60 (18%) | 24/80 (30%) | **26/80 (32%)** |
| majority-good samples | 11/14 | 1/12 | 4/16 | **7/16** |
| tool flagged | 14/14 | 9/12 | 6/16 | **10/16** |
| precision proxy | 0.980 | 0.900 | 1.000 | **0.920** |

- Deterministic: **pre-fix 0/16 → post-fix 10/16** flagged.
- Coverage 22 good / 25 partial / 33 poor (redo 22 / 8 / 50). Questions
  28 yes / 22 partial / 30 n/a, 0 `no`. Judges listed 176 real spans and 104
  missed; 69 flags correct, 6 wrong.
- Clean controls: tool 0/4 flags, judges named 0 real spans on them.
- Judge variance: per-judge good-enough 5, 7, 0, 7, 7 out of 16 — one
  (`openai/gpt-6.2-astra`) returned 0/16, dragging the aggregate down.

**New precision gap (N6).** The 6 wrong flags are duplicate / over-broad
spans, not false alarms on factual prose: a `quantifier_span` crossing an
em-dash clause boundary (`T06`), an R1 span duplicating a lexicon `all-in-one`
flag (`T09`), and a long R1 span absorbing `empower` (`T03`). Not fixed after
the test, because that would invalidate the judged output. No post-test tuning.

**Six samples stayed completely silent** (`T02`, `T07`, `T10`, `T12`, `T13`,
`T16`), with all five judges naming a miss on each. Unanimous phrases:
`improve CSAT, loyalty, and long-term value`, `famously straightforward`,
`easiest-to-use`, `the easiest screen recorder you'll ever use`, `the highest
performing analytics agent on the market`, `finds the patterns worth acting
on`, `tells you why they matter`, `recommends what to do next`, `builds
pipeline, advances deals, and grows accounts around the clock`. These are
superlatives, evaluative adjectives and open-ended benefit verbs outside even
the broadened classes — the deterministic-rule boundary R2/R4 disclosed.

**Conclusion.** The build improved coverage (0/16 → 10/16 flagged, poor
coverage 50 → 33, majority-good 4/16 → 7/16) but barely moved the
good-enough verdict (30% → 32%) and cost precision (1.000 → 0.920). The tool
is still not good enough at its one simple job. This is diagnostic
validation, not improvement evidence: no >=2,000 provenance-backed triples,
no human adjudication, accuracy and value remain ABSTAIN. No deploy, commit
or push. Full detail in the change's `acceptance.md`.

---

## Rerun after the N6 precision fix (2026-12-07)

The owner asked to rerun the test. The one defect the AC8 test surfaced that
was *fixable* — N6, duplicate / clause-crossing spans — was fixed **before**
this rerun: `DR147` now stops a quantifier span at ` and ` and at em/en dashes,
and `claim_audit()` drops a structural span that absorbs or restates a phrase
already kept. `test_new_gap_requirements.py` gained `AC9` (9/9 pass). No other
rule was added or tuned after AC8.

Deterministic before/after of the fix on the AC8 set: 17 → 14 findings, the
three over-broad spans replaced by exact ones (`every step of your sales
cycle`, `entire business`, `all your operational needs`, `all-in-one`). No
regressions on the diagnostic / held-out / protected-final / redo sets.

**Rerun set.** 16 verbatim slop excerpts from **12 public domains never used
in any earlier round** (`mailchimp.com`, `calendly.com`, `docusign.com`,
`box.com`, `pagerduty.com`, `sentry.io`, `about.gitlab.com`,
`atlassian.com`, `postman.com`, `surveymonkey.com`, `ringcentral.com`,
`twilio.com`) plus 4 authored clean controls; page and text SHA-256 recorded.
Selected with a neutral claim-like marker, not by running the detector. Same 5
modern independent judges, blinded, same rubric: **100/100** real responses
(2 empty-content calls retried successfully), none imputed. No tuning on this
set. Judges confirmed genuine slop on **16/16** samples, so the denominator is
valid.

| Measure | Redo | AC8 | **Rerun** |
|---|---|---|---|
| good-enough votes | 24/80 (30%) | 26/80 (32%) | **22/80 (28%)** |
| majority-good samples | 4/16 | 7/16 | **4/16** |
| tool flagged | 6/16 | 10/16 | **5/16** |
| precision proxy | 1.000 | 0.920 | **1.000** |
| poor coverage | 50/80 | 33/80 | **50/80** |

- Deterministic: **pre-fix 0/16 → post-fix 5/16** flagged. The lower count
  than AC8's 10/16 is sample-set variance in which phrasings the fixed rule
  list happens to match, not a regression.
- **N6 is resolved:** 35 flags judged correct, **0 wrong**, precision back to
  1.000; no duplicate or clause-crossing spans remain.
- Clean controls: tool **0/4** flags, judges named **0** real slop phrases.
- Judge variance is stable across rounds: per-judge good-enough 6, 5, 1, 5, 5
  out of 16. `openai/gpt-6.2-astra` is again the harsh outlier (1/16; AC8 was
  0/16), so it is a consistent rater difference, not noise.
- 11 of 16 samples were completely silent; on 9 of them all five judges
  independently named real slop. Coverage 20 good / 10 partial / 50 poor.
  Judges listed 151 real spans and 109 missed. Questions 20 yes / 5 partial /
  55 n/a, 0 `no`.

**Conclusion.** The rerun confirms the precision fix and confirms the main
finding: the tool is still **not good enough** at its one simple job. On a
third independent set of untouched copy, ~72% of judge votes say the checker
is not good enough and 11/16 slop sentences get no flag. Precision is now
perfect but recall is the open problem, and it is structural: a deterministic
rule list cannot cover arbitrary unseen phrasings. No further rules were added
after this test. This remains diagnostic validation, **not improvement
evidence** — no >=2,000 provenance-backed triples, no human adjudication,
accuracy and value remain ABSTAIN. No deploy, commit or push.

---

## Remaining gaps to close (2026-12-07, after the rerun)

Measured from the rerun's 100 judge responses: 46 distinct missed phrases,
109 mentions, 11/16 samples completely silent, precision 1.000 (0 wrong
flags). Precision, duplicate spans, clean controls, bare numbers and question
wording are **closed**; recall is not.

**Trivially closeable (fixed shapes, high judge agreement).** Each of the
following was checked in isolation against the current tool and returns zero
findings: `end-to-end` (7 mentions, 2 samples), `in one place` (3x),
`AI-powered` (3x), `fewer tools` / `less effort` / `more space` (R3 covers
`more|most|best...` but not `fewer|less`), `trusted by` / bare `trusted`
(U07, 3x — the tool flags `70%` but not the authority wrapper),
`uncover insights`, `reveal wins, gaps, and new opportunities` (U15, 5x).
These are cheap deterministic additions.

**Whack-a-mole (closeable only by enumeration).** `personalize your visit`,
`the info that matters most`, `handles the tasks before, during, and after
meetings`, `designs, builds, and runs workflows`, `accelerating productivity`,
`building resilience`, `accelerating change`, `single source of truth`,
`one data plane`, `building blocks`, `a new generation`, `context-rich`,
`only as good as`, `orchestrate`. R2/R4 are bounded idiom and verb/object
lexicons; these are outside them.

**Decisive evidence against more phrase rules.** Across the three independent
fresh sets (redo, AC8, rerun), judges named **137 distinct missed phrases with
ZERO exact-normalized overlap between any pair** (57 / 34 / 46 distinct,
pairwise intersections all 0). Judges quote inconsistently, so exact-string
overlap is a lower bound on semantic overlap — the recurring *families*
(quantifiers, vague benefit verbs, superlatives, idioms) are stable, but the
specific phrasings are disjoint. Adding these phrases would be tuning to a
calibration set, which is why none were added after the rerun.

**Gaps that actually need closing (no amount of regex closes these).**
1. **Construct-level detection with provenance-backed calibration.** The
   standing bar: >=2,000 provenance-backed `(draft, stated intent, resolved
   outcome)` triples, held-out source-diverse calibration, a protected final
   set, and a declared abstention policy. Currently accuracy and value created
   remain ABSTAIN; no improvement claim is possible.
2. **Independent human adjudication / gold labels.** All verdicts so far are
   model-adjudicated. One judge (`gpt-6.2-astra`) is a consistent harsh
   outlier (0/16 on AC8, 1/16 on the rerun vs 5-7/16 for the other four);
   there is no human gold set to calibrate the panel against.
3. **Abstention instead of implied cleanliness.** The CLI prints "Nothing
   flagged. No unsupported claim shapes found." on 11/16 slop samples — an
   unsupported claim of cleanliness. The tool needs an explicit abstention /
   low-coverage state rather than a negative result.
4. **Partial-flag coverage.** On 3 of the 5 flagged samples (U04, U07, U15)
   judges still listed further misses; 55/80 question votes were `n/a` because
   the tool was silent. R5 (no shallow flags) is only partly closed.
5. **Stable measurement.** Tool-flagged counts were 6/16, 10/16 and 5/16 on
   three fresh sets; good-enough votes 30% / 32% / 28%. The estimate swings
   with which phrasings happen to match, so no single-set number is a reliable
   measure of the construct. Clean controls are authored, not source-diverse
   real factual published prose.

---

## Pre-registered convergence test — FAILED (2026-12-07)

The owner asked to close the gaps and retest until a successful full test.
`specs/changes/published-lane-convergence-test/proposal.md` froze the bar
**before** the test set was selected: S1 >=13/16 majority-good samples,
S2 >=64/80 good-enough votes, S3 precision >=0.95, S4 0 clean-control tool
flags, S5 0 judges naming real slop on clean controls, S6 100/100 responses.
No rule added, removed or tuned after the set was selected; no second run.

**Closed before the test:** G3 abstention (`## Coverage note` section; the
judge-visible claims section is byte-identical to prior rounds); G4 partial
coverage (5 new graph-resident rules `DR154`–`DR158`, 158 declared / 156
active; deterministic coverage on calibration sets rerun 5/16->16/16, AC8
10/16->16/16, redo 6/16->16/16, diagnostic 14/14, held-out 21/21); G5
distribution reporting. All gates green (63/63 verify, 34/34 suites, views
123/123).

**Set:** 16 verbatim slop excerpts from 13 public domains never used before
(podio, teamwork, proofhub, shortcut, productboard, aha, pendo, churnzero,
activecampaign, braze, customer.io, front, brevo) + 4 authored clean controls;
SHA-256 recorded; neutral marker selection, never detector-driven. Same 5
modern judges, blinded, same rubric: **100/100 real responses** (1 retry),
none imputed. Judges confirmed genuine slop on 15/16 samples.

| # | Bar | Got | Result |
|---|---|---|---|
| S1 majority-good samples | >=13/16 | **4/16** | FAIL |
| S2 good-enough votes | >=64/80 | **19/80 (24%)** | FAIL |
| S3 precision | >=0.95 | **0.950** (57/3) | PASS |
| S4 clean tool flags | 0/4 | **0/4** | PASS |
| S5 judges naming slop on clean | 0 | **2** | FAIL |
| S6 responses | 100/100 | **100/100** | PASS |

Deterministic pre-fix 0/16 -> post-fix **11/16** flagged. Coverage 16 good /
38 partial / 26 poor; questions 31 yes / 22 partial / 3 no / 24 n/a. Judges
listed 169 real spans and **113 missed**; 57 flags correct, 3 wrong. Judge
variance collapsed this round (4, 4, 4, 3, 4 out of 16) — the earlier harsh
outlier converged, so 24% is not a one-rater artifact. S5 failed because one
judge called the bare counts in `VC04` "real slop" while the tool raised 0
flags there; that is a rater disagreement a human gold set would settle.

**Why no further retest.** Four independent fresh sets now total **181 distinct
judge-listed missed phrases with essentially zero exact overlap** (57 / 34 / 46
/ 45 distinct; five of six pairwise intersections 0, one 1; none in all four).
New phrases this round: `powerful` (9x), `sharper`, `boost accountability`,
`fast`, `always current`, `always ready`, `knows your business`, `agentic
product system`, `the best builders in the AI era choose Pendo`. Adding them
would be tuning on the test set; a fifth set until a pass appears would be
p-hacking. A deterministic rule list is not a detector of the construct.

**G1/G2 remain genuine blockers:** >=2,000 provenance-backed `(draft, intent,
resolved outcome)` triples with held-out source-diverse calibration, and
independent human adjudication / gold labels. Accuracy and value remain
ABSTAIN; this is diagnostic validation, not improvement evidence. No deploy,
commit or push. Full detail in the change's `acceptance.md`.

---

## Cycles 2 and 3 of the pre-registered convergence test (2026-12-07)

A local transformer (`Qwen4-35B-A3B`, 131k ctx, `127.0.0.1:8094`) enabled an
opt-in construct-level second pass (`construct_lane.py`, `--construct`); the
Relate `DetectorRule` nodes stay load-bearing. Prototyped on the three
disclosed calibration sets ONLY (48 sentences): 47/48 produced >=1 span,
coverage of judge-listed MISSED spans 96% / 96% / 83%, predicted-span
precision proxy 98% / 100% / 100%, 0 spans on 6 factual/hedged clean
sentences. The frozen cycle-1 test set was not touched.

| Measure (frozen bar) | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---|---|---|
| S1 majority-good (>=13/16) | 4/16 | 9/16 | 7/16 |
| S2 good-enough (>=64/80) | 19/80 (24%) | 50/80 (62%) | 40/80 (50%) |
| S3 precision (>=0.95) | 0.950 | 0.846 | 0.894 |
| S4 clean tool flags (0) | 0 | 0 | 0 |
| S5 judges naming slop on clean (0) | 2 | 0 | 0 |
| S6 responses (100) | 100 | 100 | 100 |
| Result | FAIL | FAIL | FAIL |

Cycle 2: 16 verbatim excerpts from 13 never-used domains, 100/100 real judge
responses. Coverage 64 good / 14 partial / 2 poor; judge-listed missed spans
**113 -> 18**. Failure analysis: one canned question for every construct span
(52 partial / 8 no) and 27 wrong flags on plain descriptors, a whole-sentence
span and overlapping fragments.

Cycle 3: claim-specific question selection + span-quality filter. 16 verbatim
excerpts from 12 never-used domains, **100/100** real responses (4 retries).
Coverage 43 good / 31 partial / 6 poor; questions 32 yes / 32 partial / 6 no;
missed 41; precision 84 correct / 10 wrong. A pre-scoring filter bug was
corrected using only cycle-2 calibration evidence and disclosed.

**All three cycles failed the unchanged frozen bar** (S1 4/16, 9/16, 7/16;
S2 24%, 62%, 50%). The pre-registered stopping rule (cycle 3 is last) is
honored: no fourth set, bar never lowered. Detector and judges are both models
— agreement is construct alignment, not ground truth. Question usefulness is
the binding constraint and precision/coverage trade off. G1 (>=2,000
provenance-backed triples, held-out calibration, protected final set) and G2
(independent human adjudication / gold labels) remain genuine blockers.
Accuracy and value remain ABSTAIN; diagnostic validation only. No deploy,
commit or push. Full detail in the convergence test's `acceptance.md`.

