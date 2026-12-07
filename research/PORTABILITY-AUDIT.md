# Portability audit — things that only work on this machine

Audit date: 2026-12-07. Scope: `/orig-host/relate-anti-slop` (working repo),
the public clone at `~/.hermes/cache/scratch/relate-anti-slop-publish`, the
portable installer, and the installed skill package. Method: full-tree regex
scan for absolute home paths, loopback URLs, local model IDs, credentials,
hostnames, committed machine artifacts, plus reading every runtime Python
entry point. No secrets were found.

Trigger: the `--llm` pass was wired to a local Qwen endpoint
(`127.0.0.1:8094`). It was rebuilt to use the harness's agent calls. This
audit asks what else is host-bound.

---

## A. Fixed in this audit

**A1 — `construct_lane.py` had the identical bug.** `--construct` was still
hardcoded to `http://127.0.0.1:8094/v1/chat/completions`, model
`Qwen4-35B-A3B`, via urllib. Rewired through `hermes_lane.py` (same clean
one-shot harness lane as `--llm`). RED test `test_C9`, then GREEN; real
harness call verified. `test_construct_lane.py` 9/9.

**A2 — `--construct` was broken in the shipped package.** `diagnose.py`
offers the flag but `construct_lane.py` was not in the 45-file bundle, so an
installed copy exited 2 with `No module named 'construct_lane'`. Now bundled
(normalized). Verified `--construct` from the installed copy returns real
harness findings. Guard `test_P5`.

Gates after: `run_all_tests.py` 38/38, `verify.py` 63/63, py_compile OK,
package local-reference scan CLEAN.

---

## B. Real portability defects still open (need a decision)

**B1 — The public installer ships a checker with NO harness wiring.**
`antislop/install.py` on `main` pins commit `5b9d1da` and pulls 43 files.
That commit predates `llm_lane.py`, `hermes_lane.py`, `SKILL.md`,
`--agent-findings` and `--llm`. A dev following the README's one-line curl
install gets a deterministic-only checker with none of the harness-wired skill
work. The new `antislop-package/` (SKILL.md + full DB + harness modules) is
**local and untracked** — it is not published. This is the largest gap: the
installable artifact and the working artifact are different things.
*Options:* publish `antislop-package/` and repoint the installer, or retire
the old installer in favor of the package. Needs your go (publish = push).

**B2 — Human-eval frame regeneration only works here.**
`research/human-eval/build_frame.py` reads four sibling repos under
`Path.home()`: `~/antemuse/public`, `~/toslop/public`,
`~/concept.cooking/public`, `~/ryancook.name/public`. On a clean clone those
do not exist and the frame cannot be regenerated. `test_human_eval.py`
compares `content_sha256` against those live files, so any edit to a sibling
repo turns the test RED (this happened twice in this session; resolved by
regenerating the frame). The frame currently records `175` records with
`source_path`/`text_location` as **absolute `/orig-host/...` paths** pointing
into `~/.hermes/cache/scratch/human-eval-protected/` — a scratch tree pruned
after 24h idle. `verbatim_source_available: true` is a host-only claim.
*Options:* keep it as an intentionally-local research instrument and label
it clearly, or make sources configurable via env/CLI paths and store relative
provenance. Not fixed: it is research evidence, and changing it silently
would alter the abstention record.

**B3 — `research/human-eval/negative_control.py` reads a private artifact.**
`~/toslop-private-artifacts/qwen_weak_labels_20260702/...`. It fails open
(prints an error JSON, exit 0), so no test breaks, but the diagnostic is
meaningless on any other machine. Same category as B2.

**B4 — Dev-only loopback tools.** `views/record_video.py` defaults
`ANTISLOP_CDP=http://127.0.0.1:9222` (needs a local Chrome debug port);
`views/README.md` documents `http://127.0.0.1:8899/live.html` and
`ANTISLOP_FRAMES=<host scratch path>`; `brag-output-full/README.md` hardcodes
`HYPERFRAMES_FFMPEG_PATH=<host>/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg`.
These are build/demo helpers, not shipped runtime, but they will fail for a
dev. Env-overridable already in most cases; the ffmpeg path is a literal.

---

## C. Committed machine artifacts (should be untracked / ignored)

Tracked in both the working repo and the public clone:

- `site/.wrangler/state/v3/**` — 19 SQLite + `-shm`/`-wal` files of local
  Miniflare (Cloudflare emulator) state, including a trace-store DB whose
  filename is a machine hash. One of these WAL files contains `/orig-host`.
- `store/wal/00000002.log`, `store/wal/.relate.lock`, `store/wal/.relate.writer`
  — a WAL and two lock files.

`.gitignore` covers `__pycache__/`, `*.pyc`, `repeats/`, `.DS_Store`, `*.tmp`
but **not** `.wrangler/` or `store/wal/`. These are generated local state, not
source. Removing them is a repo change (untrack), so I did not do it
unasked.

---

## D. Inert provenance — not runtime, but host-identifying

These are hash-only metadata, comments, or historical run records. Nothing
reads them at runtime; `test_clean_room.py` CR1 guards shipped Python and the
installer strips them with a same-length byte replacement at install time.
They still put the author's home directory into public files:

- Absolute `/orig-host/...` provenance in `graph.json`, `methods.json`,
  `published-pages-evidence.json`, `accuracy-and-value-audit.json`,
  `repeats/run00..09/graph.json`, `vendor/fixtures.json`,
  `vendor/wiki-pages.json`, `research/human-eval/sampling-frame.json`.
- `/orig-host/...` in comments: `vendor/pipeline.py`, `vendor/README.md`.
- `cd /orig-host/relate-anti-slop` and host scratch paths in 14 markdown
  files under `specs/` and `research/` (historical spec/acceptance records of
  past runs).
- `anti-slop.ryan*` is a domain string inside `anti-slop.rl`, not a path.
- Author name "Ryan Cook" in `LICENSE`/`SKILL.md` is correct attribution, not
  a defect.

Note the clean-room guard's blind spot: CR1 only checks shipped **Python**
for `'/orig-host/'`. It does not check JSON, `.rl`, docs, loopback URLs, or
local model IDs — which is exactly why A1 survived until now. Consider
extending it to cover loopback URLs and local model IDs across all shipped
files.

---

## E. Clean / verified

- No secrets found (`sk-`, `ghp_`, `xox`, AWS keys, private keys, literal
  key/token assignments): 0 matches.
- No symlinks in the working repo.
- Runtime Python (67 non-vendor/non-generated files) now has **zero**
  absolute home paths, loopback URLs, or local model IDs outside test guards.
- `diagnose.py` resolves everything from `ROOT = Path(__file__).parent`; the
  only external binaries are `relate` (documented prerequisite) and `hermes`
  (harness, PATH-resolved, user's own provider/credentials).
- Installed skill package: 46 files, zero `/home/` refs, self-check OK,
  `--llm`, `--agent-findings`, `--construct` all verified from a foreign
  workspace.

## F. One environment note (pre-existing, not introduced here)

`~/.hermes/.hermes-update-in-progress.lock` is dated 2026-10-17; Hermes
prints "a source update is unfinished" on stderr for one-shot calls. It does
not affect exit codes or output. I did not run `hermes update` (a system
change) without being asked.
