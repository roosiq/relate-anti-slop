# anti-slop — installable Relate DB + skill package

Drops a full Relate graph, a deterministic checker, and an agent skill into
**any workspace**. No credentials, no hardcoded local paths, no local model.

> The LLM pass uses the **harness's own agent calls**. The agent running the
> skill does the inference itself and supplies findings via
> `--agent-findings`; for headless/CI runs, `--llm` launches a clean one-shot
> Hermes lane using the harness's configured provider. There is no local model
> endpoint and no API key in this package.

## Install — one line, from source

```bash
curl -sSfL -o install.py https://raw.githubusercontent.com/roosiq/relate-anti-slop/main/antislop/install.py
python3 install.py
```

Only `install.py` is downloaded. It fetches `MANIFEST.json` and all 46 bundled
files from the same source ref, verifies every SHA-256 before writing anything,
and refuses on a mismatch. Pin an immutable commit with `--ref <sha>`.

## Install — offline, from a cloned copy

Clone the repo (or copy this folder), then:

```bash
python3 antislop/install.py
```

Same result, no network. The installer detects `anti-slop.rl` beside itself and
installs from the bundle.

## What it creates

- `.antislop/` — `diagnose.py`, `llm_lane.py`, `hermes_lane.py`,
  `construct_lane.py`, the single-file Relate store `anti-slop.rl`, `queries/`,
  `vendor/`, `UNSLOP.md`, `SKILL.md`, `LICENSE`, and `SOURCE.json`
  (per-file SHA-256 + source ref).
- `antislop/SKILL.md` in the agent's skills directory
  (`$HERMES_HOME/skills` or `~/.hermes/skills`) — loadable with `skill_view`.
- `.github/prompts/unslop.prompt.md`, `.claude/commands/unslop.md` and
  `.antislop/AGENT.md` — how to run it from Copilot / Claude Code / Hermes.

Options: `--dir DIR`, `--skills-dir DIR`, `--ref REF`, `--no-commands`,
`--skip-pull` (re-verify an existing folder). Override the source host with
`ANTISLOP_SOURCE_BASE` for mirrors.

The `relate` CLI is the one external prerequisite. Install it from source:
`curl -sSfL https://relatedb.ai/install.sh | bash`
(docs: https://relatedb.ai/docs/get-started/install/). The installer does not
run that automatically.

## Use

```bash
cd .antislop
python3 diagnose.py --mode published --text "<copy you are about to publish>"
```

Then, as the agent, supply your own findings:

```bash
python3 diagnose.py --mode published --agent-findings findings.json --text "<same copy>"
```

or headless:

```bash
python3 diagnose.py --mode published --llm --text "<same copy>"
```

`--agent-findings` makes **zero** model calls inside the tool — the harness
agent is the LLM pass. `--llm` uses `hermes_lane.py`, which runs
`hermes chat --query-file - --oneshot -Q --ignore-rules -t '' --max-turns 1`:
a fresh isolated session, no tools, no memory, no AGENTS.md, no prior
conversation, using the provider/credentials the user already configured.
It fails closed; the checker falls back to deterministic findings with a
disclosed note.

## What the checker is

Offline and deterministic by default. It queries the bundled Relate store
read-only; ranked fixes come from `GuidanceRule` nodes and detection rules from
`DetectorRule` nodes, so editing a rule in the graph changes CLI output without
touching Python. A missing store is a hard error. Three modes: `published`,
`style`, and the default short-draft ask/apply/verify loop.

## Honest limits

- Hand-curated rules with disclosed coverage gaps. The optional LLM pass is
  non-deterministic and model-adjudicated; it is not a validated detector.
- Accuracy against human-resolved outcomes is `null / untested`; value created
  is an explicit ABSTAIN. No numeric accuracy claim is made.
- The checker points at claims that need a decision and asks for evidence. It
  does not classify authorship, does not grade writing, and does not claim to
  improve quality.
- Bundled provenance strings that named the original author's home directory
  were normalized with a same-length byte replacement, so the `.rl` bundle
  keeps its byte lengths and stays valid. A post-install scan enforces this.

## Verify after install

```bash
python3 install.py --skip-pull     # re-scan + self-check, no rewrite
```

The self-check asserts that a real agent-supplied finding is merged and an
invented span is rejected. After changing a bundled file, regenerate the
manifest with `python3 antislop/build_manifest.py`.
