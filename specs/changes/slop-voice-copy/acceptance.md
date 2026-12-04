# Acceptance — slop-voice copy (2026-12-04)

Owner direction: "This is meant to unslop the content. Look at how people are
talking about slop content and use similar language." Two earlier framings
(evidence-first, then person-first) were rejected.

## What changed

Public copy now uses the vernacular from `research/slop-voice-sources.md`:
slop, AI slop, filler, generic, soulless, AI tells, cut the slop, unslop, keep
the facts, you keep final cut. Retired from public prose: "evidence",
"abstains on", "null / untested", "verified facts", "claim shapes" as the
organizing idea. Tagline: **"Cut the slop. Keep the facts."**

Grounded sources (all fetched 2026-12-04, added to the site's Sources list):
Wikipedia *AI slop*; Macquarie / Euronews 2025 Word of the Year; gounslop
"AI tells"; Ranger of the Realms *On Slop*.

## Verification commands and measured results

| Gate | Command | Result |
|---|---|---|
| RED suite before rewrite | `python3 test_slop_voice.py` | **FAILED (4 failures)** — real RED |
| RED suite after rewrite | `python3 test_slop_voice.py` | **OK, 5/5** |
| Source-of-truth notes hashed | `python3 build.py` | `research/slop-voice-sources.md` registered; 80 hashed docs |
| Site build gate | `python3 site/scripts/sync.py` | PASS (new voice assertion added) |
| Deployable-dir gate | `node site/scripts/check.mjs` | PASS |
| Syntax | `python3 -m py_compile $(ls *.py)` | PASS |
| Graph cycle 1 | `python3 build.py` | `anti-slop-method-graph-v0.8`, 789 / 789, sum_ok True |
| Queries | `python3 run.py` | PASS |
| Bundle | `relate clone ./store ./anti-slop.rl` | PASS |
| All TDD suites | 17 `test_*.py` | **17 / 17 pass** |
| Acceptance assertions | `python3 verify.py` | **61 / 61 pass** (SLOP1/SLOP2/SLOP3 added) |
| Repeatability | `python3 test_repeat.py` | **10/10** on graph/info/parquet/results; bundle True |
| Archive | `python3 make_zip.py` | 14,799,597 bytes / 307 files; no self-inclusion |
| Settle cycle | `build.py` → `run.py` → `relate clone` | 789 / 789 |
| Stale hashes | SHA-256 check over `graph.json` documents | **0 stale** |

## Capability claim verified against a real run

`python3 diagnose.py --mode published --text "Our platform boosts productivity by 300%. We leverage a seamless, game-changing workflow. Ready to reimagine work?"`
→ 6 findings: `boosts productivity by 300%` (unsupported), `game-changing`,
`leverage`, `reimagine`, `seamless` (inflation), `Ready to reimagine work?`
(slogan). Every slop example quoted in the new lede is one the tool actually
flags. The style lane likewise returned a plainer version for hard-to-read
wording. No word cluster was presented as an authorship verdict.

## Videos

- `python3 brag-output-full/work/generate.py` → 7 compositions, plans, briefs,
  share copies. `npx hyperframes check --json`: **7/7 ok: true, 0 errors**.
- `npx hyperframes render --output ../brag.mp4`: 7/7, each 600 frames /
  20.000s / H.264+AAC; poster extracted and baked as frame 0.
- `python3 brag-output/work/render_frames.py` → 600 frames;
  `bash brag-output/work/encode.sh` → 20.000s / 600 frames / H.264+AAC;
  poster baked as frame 0.
- Vision check of all 8 posters: **no clipping, overlap, blank panels or
  double exposure**.

## Browser QA (local serve, not a deploy)

Served `site/public/` locally with worker-equivalent token substitution
(`__DRAFT_BANNER__`, `__SITE_ORIGIN__`). Root 200, `/_health` ok,
`/status` 200. DOM: 1 h1, 8 h2, 8 h3, 5 tables, 6 code blocks, 8 ToC links,
3 `data-pending` placeholders, truth strip present, no unsubstituted tokens.
Headless Chrome at **1440x900** and **390x844**: no horizontal overflow, no
clipped elements, no failed requests, no console errors. Vision check of both
screenshots: legible, contained, no broken placeholders.

## Preserved / not changed

Product name, CLI output strings, detectors, word lists, graph schema,
docs-site structure (8 section ids, ToC, tables, code blocks), truth strip,
draft gating, 3 placeholders, no-icon decision, runtime read-only contract,
`accuracy_vs_resolved_outcomes` and `value_created_correlation` still
`null / untested`. The captured worked example is still a real run.

## Deployed (2026-12-04, owner: "update our marketing page with this language")

`npx wrangler deploy --config site/wrangler.jsonc` — dry run clean, then
Version ID `73054986-3108-4857-9d74-e527355b5c2a` (100%, `citation-needed`,
`workers.dev` only, `DRAFT_MODE=true`). `verify_live.py` **40/40** against
`https://citation-needed.r-k-cook.workers.dev`; `_health` ok. Served public
prose carries the slop voice and zero retired vocabulary. Browser QA on the
live URL at 1440x900 and 390x844: no overflow, clipping, overlap, failed
requests or console errors. `sor.py` deployment node and `site/README.md`
version ID updated; graph rebuilt.

## Redeployed after the brevity revision

`npx wrangler deploy --config site/wrangler.jsonc` → Version ID
`df7b9082-c013-4288-9818-91e87a73453e` (100%, `workers.dev` only,
`DRAFT_MODE=true`). `verify_live.py` **40/40**; served prose **498 words**
(479 source words + 19 from the injected truth strip), zero retired vocabulary.
Live browser QA at 1440x900 and 390x844 clean. `sor.py` deployment node and
`site/README.md` version ID updated.

## Revision: shorter, tool-first page (owner: "Too many words on that page" / "Talk about what the tool does")

- Visible prose **894 → 479 words** (−46%); lede **60 → 33 words** and now
  opens with the tool's function: "anti-slop flags the slop in a page…".
- `test_page_brevity.py` RED suite: 2 real failures before the cut (894 words,
  60-word lede), 4/4 after. `sync.py` gained a ≤480-word build-time assertion;
  `verify.py` gained `SLOP4` (≤480 words) and `SLOP5` (lede names the tool and
  its function).
- Every structural gate preserved: 8 section ids and ToC links, 5 tables,
  6 code blocks, 8 `<h3>`, `In plain words`, truth strip, 3 placeholders,
  draft gating, no-icon, no marketing furniture, real captured worked example,
  8 sources. Status page prose cut too (keeps the required
  "Not implemented, never relabelled DONE, never simulated" phrase).
- Slop vernacular retained; retired audit vocabulary still absent. The 8 share
  copies, 7 video compositions, brand tagline and videos were **not** changed
  by this revision — the direction was about the page.

## Not done (no authorization)

No custom domain, no commit, no push, no public repo, no `relate` topic tag,
no Devpost entry. Accuracy and value created remain `null / untested`.
