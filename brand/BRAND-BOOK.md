# anti-slop — brand book

> **Owner decision, 2026-12-04:** the product name is **`anti-slop`**, written
> lowercase with no brackets. The earlier bracketed proposal is superseded and
> archived under `brand/assets/_superseded-name/README.md` — not for use.
> `brand/brand.json` is the single name token.

**Verdict:** the name is **anti-slop**. The visual direction is **shadcn/ui dark
with distorted flowing imagery** — dark is the brand, there is no light theme,
and the moving colour is a background, never a claim. Every asset is generated
from one replaceable token in `brand/brand.json`; the swap test proves a rename
is one token edit plus one generator run.

Everything below is tagged **[VERIFIED]** (backed by tool output in this
session), **[INFERRED]** (a design judgement), or **[OPEN DECISION]** (needs the
owner). Exact asset filenames, dimensions and formats are in the manifest near
the end.

---

## 1. Name

**Decided by the owner, 2026-12-04:** `anti-slop`. Lowercase, one hyphen, no
brackets. The wordmark is generated from `brand/brand.json`, so a later rename
remains one token edit plus one generator run; the swap test proves it.

**Why it works** [INFERRED]: it names the job category — work against slop —
instead of naming a defect in someone else's sentence. It is short, sayable, and
usable as a domain, package name and CLI flag. It promises nothing about
detection, accuracy or authorship, which matches the graph's explicit
abstentions. It also matches the existing project lineage: `relate-anti-slop`,
the Anti-Slop wiki, and the "unslop my content" skill.

**Archived, not for use:** the earlier bracketed proposal and its full
Jobs-to-be-Done analysis are preserved under
`brand/assets/_superseded-name/README.md`. It was rejected because it implied
citation-finding while the tool abstains on truth, and because brackets cannot
function as an identifier.

**Remaining open decisions** [OPEN DECISION]: domain and trademark availability
were not checked; the target repository/domain and publication (public repo,
`relate` topic tag, Devpost entry) remain owner calls. The **name** is no longer
open.

---

## 2. Positioning

**One-liner:** Your draft came back sounding like everyone else. Run the
check on the file you are writing, from an agent command or skill contract,
and anti-slop points at the slop: inflated numbers, buzzwords like "leverage"
and "seamless", and empty slogans. It asks one plain question per line. You cut
the filler; the facts stay yours. It runs offline from a checkout and never
fills in facts for you.

**Tagline:** Cut the slop. Keep the facts.

**What it is:** a local CLI plus a persistent Relate graph. Five deterministic,
hand-curated lexicons flag claim shapes; ranked fixes are loaded from
`GuidanceRule` nodes at runtime; the graph also stores the method, its limits,
its sources and its explicit abstentions. [VERIFIED]

**What it is not:** an AI detector, a truth verifier, a value score, a hosted
service, or a validated product. [VERIFIED]

**The differentiator, stated as a limit:** most entries in the field build a
graph of *things that are connected*. This one builds a graph of *things that
are missing* — the absent citation edge, the abstention, the limit — and shows
you the path from a flagged line back to the reason it was flagged. [INFERRED]

---

## 3. Truth boundary (first-screenful, not a footer)

This is a **local, non-deployed prototype**. It runs offline from a checkout.
There is no hosted service, no signup, no account, no public API, no pricing,
no customers, no uptime or SLA, no certification and no traction. [VERIFIED]

**Supported claims:** it flags five claim shapes deterministically; its fixes are
graph-sourced; it stays read-only at runtime; it abstains explicitly.
**Bounded claims:** coverage is partial and hand-curated — measured on a
disclosed probe set (6 of 6 claim probes flagged, 0 of 5 clean controls fired),
which is a coverage measurement, **not validation**.
**Prohibited claims:** "detects AI", "knows who wrote it", "private by design",
accuracy guarantees, "100%", value-created scores, AND any claim that an OPEN
capability is live.

Accuracy against human-resolved outcomes is `null / untested`. Value created is
an explicit abstention. [VERIFIED]

Status vocabulary, kept on an internal page: **DONE / STAND-IN / OPEN / CLOSED**.
A closure is a decision, not a shipped feature: every entry keeps "not
implemented, never relabelled DONE, never simulated" beside it. The truth strip
and that internal page are injected from a **runtime flag** so publishing
changes configuration, not every page. [INFERRED: design rule]

Exact test counts and dated build numbers stay out of public copy; they live in
dated evidence files. Unconfirmed facts appear only as machine-checkable
placeholder elements (for example `data-pending="..."`), with a CI gate
asserting each required placeholder is present and that no invented price,
state, credential or outcome appears. [INFERRED: design rule]

---

## 4. Copy contract

```
Audience: developers and editors publishing landing pages, product pages,
          docs and release notes without an editorial review step
Job:      decide whether a claim in the copy is supportable before publishing
Voice:    plainspoken skeptical editor; short declaratives; names the exact
          span; asks, never invents; names uncertainty once and stops
Must say: local-prototype status; what is flagged; what is NOT concluded;
          the next action
Must not say: AI authorship, accuracy guarantees, hosted availability,
          pricing, customers, test counts, benefit inflation, slogan chains,
          rhetorical questions, fake empathy
Preserve: construct separation, abstentions, graph-sourced fixes, privacy truth
Remove:   "transform", "unlock", "seamless", "revolutionary", "game-changing",
          "confidence", "cutting-edge", "world-class", "leverage" (except as a
          detected span in an example)
```

**Voice, as observable choices** [INFERRED]:

- Notices the exact word that is doing unsupported work.
- Distrusts absolute claims, unqualified figures and benefit words.
- Sentence rhythm: short declaratives, then one normal explanatory sentence.
- Vocabulary: the reader's actions first — "run", "see", "decide", "edit",
  "ship" — then "file", "line", "keep", "change", "cut". Internal records keep
  "claim", "span" and "estimate".
- Explains only as much as the reader needs to decide.
- One dry observation is enough; no motivational recovery line.

**Use:** "What measurement contract backs this figure?" · "Name the person or
team who must act." · "The score cannot tell you who wrote the text." · "It
asks; the developer answers."

**Avoid:** "Our advanced intelligence gives you confidence to uncover the truth
behind every post." · "Seamlessly transform your workflow." · "Ready to
reimagine work?" · any sentence that ends in a rhetorical question.

---

## 5. Design framework

### shadcn/ui dark tokens

`brand/tokens.css` emits the HSL triplets shadcn components consume. Dark is
the only theme. Base is shadcn zinc dark; `--primary` and `--ring` are overridden
to teal. [INFERRED: theme choice]

| Token | HSL | Hex | Contrast on `#09090B` |
|---|---|---|---|
| `--background` | `240 10% 3.9%` | `#09090B` | — |
| `--foreground` | `0 0% 98%` | `#FAFAFA` | 19.06:1 |
| `--primary` | `168 58% 42%` | `#2DA990` | 6.81:1 |
| `--secondary` / `--muted` / `--border` | `240 3.7% 15.9%` | `#27272A` | — |
| `--muted-foreground` | `240 5% 64.9%` | `#A1A1AA` | 7.76:1 |
| `--destructive` | `0 62.8% 30.6%` | `#7F1D1D` | background token; its foreground is 9.60:1 |

Semantic accents keep the meaning already used in the project's diagrams:
teal = verified/source-preserved, amber = declared/hand-curated, slate =
graph/provenance, violet = derived output, red = boundary/abstention.
[VERIFIED: existing diagram legend]

### Type

System stack only — `system-ui` and `ui-monospace`. **No webfonts**, so the site
makes no external requests and works offline. Scale 12 / 14 / 16 / 20 / 28 / 40 /
56 px; body leading 1.5, heading 1.15. The wordmark is monospace with square
brackets in teal and the inner phrase in foreground white. [INFERRED]

### Space, shape, motion

4px base: 4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96. Radius `0.5rem`
(shadcn default), plus 4px / 8px / 12px / pill. 12-column grid, max width
1080px, 24px gutters, breakpoints 640 / 960. Focus: 2px solid `--ring`, offset
2px. Motion 120ms ease-out, `prefers-reduced-motion` honoured. [INFERRED]

### Distorted flowing imagery

The visual signature. Two production forms, both text-free:

1. **Raster plates** (`flowfield.py`): a smooth vertical ribbon gradient
   displaced by layered value noise plus sinusoidal flow, then bent with a
   bilinear remap, soft-glowed, vignetted and darkened on the left so lettering
   can sit there. Deterministic seeds, no model, no network. [VERIFIED]
2. **Editable SVG** (`flow.svg`): `feTurbulence` + `feDisplacementMap` warping
   gradient ribbons in the browser. No external requests. [VERIFIED]

A text-free dark scrim sits behind lettering. Imagery never sits *under* small
text without it. [VERIFIED: OG card fix]

### Mark

Three nodes, two solid edges, one dashed unresolved relationship, with a small
open circle at the gap. Two things connected; one relationship unresolved. It is
a picture of a missing citation edge, not a network logo. [INFERRED]

### Components

Truth strip, claim card, evidence question, verdict badge, abstention badge,
ranked fix list, code block, nav, footer, primary/secondary buttons, and an
internal DONE/STAND-IN/OPEN/CLOSED status table. shadcn surfaces: `bg-card`,
`border-border`, `text-muted-foreground`, `rounded-lg`, `ring`. [INFERRED]

---

## 6. Asset manifest

All paths relative to `/orig-host/relate-anti-slop/brand/`. Lettering in every
SVG is editable `<text>`; PNG/WebP plates are text-free. Nothing makes an
external request. [VERIFIED]

| File | Dimensions | Format | Use |
|---|---|---|---|
| `assets/wordmark.svg` / `.png` | 760 × 180 | SVG / PNG | Wordmark. SVG is transparent with light lettering for dark surfaces; the PNG is a **dark preview** (a transparent light wordmark would wash out on a white page) |
| `assets/lockup.svg` / `.png` | 1000 × 200 | SVG / PNG | Wordmark + tagline on dark; no geometric mark |
| ~~`assets/favicon.svg` / `.png`~~ | — | — | **Retired 2026-12-04.** Archived under `brand/assets/_superseded-mark/README.md`; not deployed. The site emits no favicon link. |
| `assets/og-card.svg` / `.png` | 1200 × 630 | SVG / PNG | Social card: flow plate + editable lettering |
| `assets/design-system.svg` / `.png` | 1200 × 1020 | SVG / PNG | This system on one sheet |
| `assets/flow-hero.png` / `.webp` | 1600 × 900 | PNG / WebP | Hero background, text-free |
| `assets/flow-og.png` / `.webp` | 1200 × 630 | PNG / WebP | Social background, text-free |
| `assets/flow-texture.png` / `.webp` | 1200 × 980 | PNG / WebP | Low-contrast sheet background |
| `assets/flow-swatch.png` / `.webp` | 600 × 400 | PNG / WebP | Swatch sample |
| `assets/flow.svg` | 1600 × 900 | SVG | Browser-rendered flow (filters) |
| `assets/flow.svg.png` | 1600 × 900 | PNG | Preview of the filtered SVG |
| `tokens.css` | — | CSS | shadcn dark tokens + component classes |
| `brand.json` | — | JSON | Single source of truth for the name |
| `build_brand_assets.py`, `flowfield.py` | — | Python | Deterministic generators |

**Licence / consent.** All brand assets are generated in-repo; no third-party
imagery, fonts, stock photography or model outputs are used. The wordmark uses
generic installed font stacks with no font licence to ship. MIT applies to the
project (`../LICENSE`); vendored inputs retain their provenance
(`../vendor/README.md`). [VERIFIED]

**Wordmark swap.** Change `name` and `wordmark` in `brand.json`, then run
`python3 brand/build_brand_assets.py`. Every SVG/PNG regenerates. No baked
lettering, no hand-edited asset. [VERIFIED]

### Do not produce

- AI-generated people, faces, hands, mascots or robots.
- Stock photography, customer logos, testimonials, badges or "as seen in" strips.
- Pricing tables, plan tiers, signup forms, account screens, uptime or SLA claims.
- Fake dashboards with invented metrics, fake charts, or accuracy percentages.
- Gradient meshes with baked-in lettering; any raster with production text in it.
- Sparkle / "AI" icons, brain icons, neural-network clichés.
- A light theme. Dark is the brand.
- Any claim that an OPEN capability is live, or that accuracy is validated.
- External font, image or script requests.

---

## 7. Register

**VERIFIED:** name collisions checked across 169 Devpost entries; contrast
ratios computed; SVG external-request scan returned NONE; flow plates are
text-free; all brand assets rendered at the declared dimensions and inspected;
abstention and accuracy gates still `null / untested`; no repo, tag or
submission created.

**INFERRED:** the JTBD framing, the conceptual fit of the name, the differentiator,
the theme choice, typography, spacing, voice rules and component list. These are
design judgements, not measured outcomes.

**OPEN DECISION:** final product name; domain and trademark availability (NOT
checked); target repository/domain for the informational website; publication
(public repo, `relate` topic tag, Devpost submission).

---

## 7b. Plain-language rule (added 2026-12-04)

All tool output and all public copy must be understandable without internal
terms. The words `hard_gap`, `ABSTAIN`, `GuidanceRule`, `Construct(C9 ...)`,
`slop_likeness` and `value_created` are internal labels; in public prose they
are replaced by ordinary sentences. Where a machine token must remain for a
test, it sits in a small parenthetical with a plain explanation. The site copy
was rewritten to plain English and a regression test (`test_writing_style.py`
WS7) rejects internal jargon in the public page.

## 8. Honest limits

- The name is a recommendation. It has not been trademark- or domain-checked.
- No user research, switch interviews or human-resolved verdicts exist. Nothing
  here establishes usefulness, accuracy or value created.
- The flow imagery is procedural, not a model output, and is deliberately
  abstract; it carries no information and must never be read as evidence.
- The earlier light/geometric direction is archived at
  `assets/_superseded-light/`, not deleted, so the record is intact.
- The informational website is built as a **labelled preview** at
  `https://anti-slop.ryancook.name`, a custom domain on the `ryancook.name`
  zone, with `https://citation-needed.r-k-cook.workers.dev` kept as the
  `workers.dev` preview. It uses the shadcn token layer with plain semantic CSS,
  not Tailwind/React components. See `WEBSITE-BRIEF.md` and `site/SPEC.md`.
