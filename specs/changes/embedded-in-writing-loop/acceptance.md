# Acceptance — embedded in the writing loop (2026-12-04)

## What changed

- "Paste a page" is gone from every public surface. The check now runs on
  "the file you are writing", from "an agent command or skill contract",
  "before it ships". Examples: lede "anti-slop checks the file you are writing
  before it ships"; Install section "Drop `UNSLOP.md` into an agent's command
  or skill folder. No plugin ships."; Run section commands now use
  `--file ./copy.html` instead of `--text "..."`.
- Brand tagline stays "Cut the slop. Keep the facts."; one-liner, voice,
  job-to-be-done, BRAND.md, BRAND-BOOK.md, WEBSITE-BRIEF.md, README and
  SUBMISSION ledes all reframed. Status page Done row now says "run the check
  on the file you're editing"; its honest "Editor or AI-assistant connection
  not built" row is unchanged.
- All 8 share copies, 7 video compositions, the slim video, the slim brag plan
  and all 8 posters regenerated with the same framing.

## RED gate (real)

`test_embedded_framing.py` before the rewrite: **3 failures** — 15 public files
still contained "paste", the page had no writing-loop framing, and all 8 share
copies lacked it. After: **4/4 OK**.

## Verification commands and measured results

| Gate | Command | Result |
|---|---|---|
| RED suite | `python3 test_embedded_framing.py` | 3 failures -> **OK 4/4** |
| Site build gate | `python3 site/scripts/sync.py` | PASS (new no-paste + framing assertions) |
| Deployable dir | `node site/scripts/check.mjs` | PASS |
| Syntax | `python3 -m py_compile $(ls *.py)` | PASS |
| Graph cycle 1 | `python3 build.py` | `anti-slop-method-graph-v0.8`, 790 / 789, sum_ok True (792 / 789 after the 2 new spec docs) |
| Queries + clone | `python3 run.py`, `relate clone ./store ./anti-slop.rl` | PASS |
| All TDD suites | 19 `test_*.py` | **19 / 19 pass** |
| Acceptance assertions | `python3 verify.py` | **65 / 65 pass** (SLOP6 no-paste, SLOP7 framing added) |
| Repeatability | `python3 test_repeat.py` | **10/10** on graph/info/parquet/results; bundle True |
| Word cap | `test_page_brevity.py` | **476** source words, 39-word lede, 4/4 OK |
| Video check | `npx hyperframes check --json` x7 | **7/7 ok: true, 0 errors** |
| Video render | `npx hyperframes render` x7 + slim | 8 x 600 frames / 20.000s / H.264+AAC; posters baked |
| Poster vision | 8-panel contact sheet | no clipping, overlap, blank panels or double exposure |

## Deployed

`npx wrangler deploy --config site/wrangler.jsonc` — dry run clean, then
Version ID `133b278d-b88d-4de3-8225-58528e50cbaf` (100%, `workers.dev` only,
`DRAFT_MODE=true`). `verify_live.py` **40/40**; served prose **495 words**
(476 source + 19 injected truth strip), zero "paste", embedded framing present.
Live browser QA at 1440x900 and 390x844 clean: no overflow, clipping, overlap,
failed requests or console errors. `sor.py` deployment node and
`site/README.md` version ID updated.

## Honest limits

The product is still a local prototype with **no live agent wiring**. The copy
positions it inside the writing loop as a portable contract an agent can invoke;
it does not claim an installed plugin, MCP server or editor integration. No
accuracy, authorship or value claim; `null / untested` abstentions intact. No
custom domain, commit, push, public repo, topic tag or Devpost entry.
