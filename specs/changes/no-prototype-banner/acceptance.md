# Acceptance — no prototype banner (2026-12-04)

## RED gate (real)

`test_no_banner.py` before the change: **4 failures** — banner token present,
`truth-strip.html` still shipped, worker still imported/injected `TRUTH_STRIP`,
and "Local prototype" appeared 3 times. After: **5/5 OK**.

## Verification commands and measured results

| Gate | Command | Result |
|---|---|---|
| RED suite | `python3 test_no_banner.py` | 4 failures -> **OK 5/5** |
| Site build gate | `python3 site/scripts/sync.py` | PASS (asserts no banner token/class) |
| Deployable dir | `node site/scripts/check.mjs` | PASS (asserts token + class absent) |
| Syntax | `python3 -m py_compile $(ls *.py)` | PASS |
| Graph cycle 1 | `python3 build.py` | `anti-slop-method-graph-v0.8`, 792 / 789, sum_ok True (794 / 789 after the 2 new spec docs) |
| Queries + clone | `python3 run.py`, `relate clone ./store ./anti-slop.rl` | PASS |
| All TDD suites | 20 `test_*.py` | **20 / 20 pass** |
| Acceptance assertions | `python3 verify.py` | **65 / 65 pass** |
| Repeatability | `python3 test_repeat.py` | **10/10** on graph/info/parquet/results; bundle True |
| Word cap | `test_page_brevity.py` | **468** source words, 4/4 OK |
| Live verification | `python3 site/scripts/verify_live.py <url>` | **41 / 41 pass** |
| Browser QA | headless Chrome 1440x900 + 390x844 | no banner, no overflow, clipping, overlap, failed requests or console errors |

## Deployed

`npx wrangler deploy --config site/wrangler.jsonc` — dry run clean, then
Version ID `358a03da-2cbf-4b40-8d62-fa378ad4d2b9` (100%, `workers.dev` only,
`DRAFT_MODE=true`). Served page: no `truth-strip` class, no "Draft status"
link, exactly one "Local prototype" (the `Availability` metadata row), the
`/status` link retained. Root 200, `/status` 200, `/_health` 200, `/nope` 404.
`sor.py` deployment node and `site/README.md` version ID updated.

## Honest limits

The product is still a local, non-deployed prototype with no live agent wiring,
no accuracy or value measurement (both `null / untested`). Removing the banner
is a presentation change; it does not change the product's status. No custom
domain, commit, push, public repo, topic tag or Devpost entry.
