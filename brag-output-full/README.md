# Full `/brag` workflow — all seven tone presets

Ran the complete upstream `/brag` workflow (not `slim`) against
`/orig-host/relate-anti-slop` on 2026-12-04, once per tone preset.

## What "full workflow" meant here

| Step | Deliverable | Gate |
|---|---|---|
| 1 Inspect | project identity, exact tokens, real copy | 9-question rubric answered |
| 2 Plan | `<tone>/brag-plan.md` | scene durations sum to 20.0s |
| 3 Brief | `<tone>/composition-brief.md` | written before composition |
| 3 Compose | `<tone>/composition/index.html` + manifest + copied audio assets | — |
| 3 Check | `npx hyperframes check --json` | **`ok: true`, 0 errors in all 7 sections** for all 7 runs |
| 4 Render | `npx hyperframes render --output ../brag.mp4` | 600 frames / 20.000s / H.264 + AAC |
| 4 Poster | `<tone>/brag.jpg`, settled frame | baked as frame 0, duration unchanged |
| 4 Share | `<tone>/share-copy.txt` | 1–3 sentences, tone-matched |

## Runs

| Tone | Scenes | Music (bundled) | Poster beat | Video |
|---|---|---|---|---|
| `default` | 5 | vol-10 | 2.5s | `brag.mp4` |
| `polished` | 4 | vol-11 | 2.5s | `brag.mp4` |
| `yc-parody` | 5 | vol-1 | 2.5s | `brag.mp4` |
| `chaotic` | 8 | vol-9 | 18.0s | `brag.mp4` |
| `cinematic` | 5 | vol-12 | 2.5s | `brag.mp4` |
| `app-store` | 5 | vol-12 | 2.5s | `brag.mp4` |
| `deadpan` | 4 | vol-9 | 2.5s | `brag.mp4` |

All are landscape 1920×1080 @ 30fps, 20.0s, 600 video frames.

## Environment fixes that made it work

- `hermes skills install --yes --category creative --name hyperframes
  official/creative/hyperframes` installed the composition/CLI reference skill.
  The `skills-sh/heygen-com/hyperframes/*` domain skills are **stale**
  (upstream files removed) or guard-blocked; they are instructional, not runtime
  dependencies, so the CLI path works without them.
- `HYPERFRAMES_FFMPEG_PATH` (path to a local ffmpeg binary; e.g. `$(command -v ffmpeg)`)
  — that build has `libx264`. The system `/usr/sbin/ffmpeg` does not, and
  `npx hyperframes render` fails with `H264_ENCODER_UNAVAILABLE` otherwise.
  A WebM render (`--format webm`) also works as a fallback and was tested.
- `check` rejects font stacks containing `SFMono-Regular` (no `@font-face`),
  so compositions use generic `sans-serif` / `monospace`.
- `check` also flags text under 28px and dead stretches >3s; fixed by raising
  the footer to 28px and adding a mid-scene scale tween. Contrast passes
  (15/15, 16/16, 13/13 … text checks). Remaining warnings are advisory
  structural suggestions (`timeline_track_too_dense`,
  `nested_structure_needs_subcomposition`) — zero errors, gate passes.

## Honest constraints

- Every on-screen line follows the reader's actions (paste, see, decide,
  edit, publish). All copy is verified project material: facts from
  `brand/brand.json`, counts from `manifest.json`, or real `diagnose.py` output.
  No prohibited claims, invented metrics, customer data, secrets or host paths.
- All 7 posters and mid-video frames were vision-checked: no clipping,
  overlap, blank panels or double exposure.
- `brag-output/` (the earlier slim run) and `brag-output-full/` are skill-trial
  artifacts, **not** part of the hackathon submission bundle; both are excluded
  from `relate-anti-slop.zip`.
- No deploy, push, tag or Devpost submission occurred.
