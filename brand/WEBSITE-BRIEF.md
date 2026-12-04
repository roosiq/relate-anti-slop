# Informational website — designer-ready brief

**Purpose:** one public, static, informational page for `anti-slop`.
It explains what the local prototype does, what it refuses to conclude, how the
Relate graph is used, and how to run it. It does not sell anything and does not
collect anything.

**Status:** built and deployed as a **labelled preview** (2026-12-04) at
`https://anti-slop.ryancook.name`, a custom domain on the `ryancook.name` zone,
alongside `https://citation-needed.r-k-cook.workers.dev`. Implementation lives
in `site/`. The name is decided (`anti-slop`, owner 2026-12-04) and the public
repo is published; the Devpost submission remains [OPEN DECISION].

---

## 1. Decisions needed before implementation

- **Final product name** — `brand/brand.json` holds the recommendation; the
  wordmark is replaceable with one edit and one generator run.
- **Web address** — `https://anti-slop.ryancook.name`, a custom domain on the
  `ryancook.name` zone, alongside the `workers.dev` preview.
- **Publication** — the public repo `roosiq/relate-anti-slop` and the `relate`
  topic are published. The Devpost submission remains an open owner decision.

This is a substantial web-development change, so the repo's spec-driven
lifecycle applies: intent spec → clarify → approval gate 1 → plan/checklist/
tasks → approval gate 2 → implementation with TDD and two-stage review →
browser acceptance → convergence. This brief is an input to that spec, not a
substitute for it.

---

## 2. Page information architecture

Single page, dark, static, no client-side data fetching.

| # | Section | Job |
|---|---|---|
| 1 | Hero + truth strip | Say what it is and that it is local, in the first screenful |
| 2 | What it finds | Six kinds of hard-to-support or hard-to-read writing |
| 3 | What it does not do | Three questions the tool does not answer |
| 4 | Why a saved file helps | Where the suggested answers come from |
| 5 | What we know, and what we do not | Honest limits, in plain words |
| 6 | Run it | Exact commands, prerequisites |
| 7 | Sources | Numbered links |

### Section copy (SUPERSEDED 2026-12-04 — archived draft)

> The copy below was the first plain-English draft. `research/current-content-audit.md`
> found it was an audit report rather than a landing page, and it was replaced
> by the reader-first rewrite. Kept as the record of what was delivered and
> replaced. Current page: hero → *Your page, before and after* (one real
> captured CLI run) → *What the check asks* → *Where it stops* → *Try it on your
> page* → *Sources*. See `site/SPEC.md`.

**No banner.** The owner asked for the injected prototype strip to be
removed. The local-prototype fact stays as one quiet metadata row, and the
draft-only `/status` page keeps the full status list.

**Hero**
> **Cut the slop. Keep the facts.**
>
> Your draft came back sounding like everyone else. Run the check on the file
> you are writing and `anti-slop` points at the slop: the 300% boost with
> nothing behind it, the "leverage" and "seamless", the empty slogan. You cut
> the filler and keep final cut. It also offers a plainer version of
> hard-to-read sentences. It does not tell you who wrote the text or whether it
> is true.
>
> `Run the check` (links to the Run it section)

No hype words, no rhetorical questions, no internal terms.

**What it finds** — six cards: promises with no proof, numbers with no
explanation, big words with no facts, vague offers, empty questions, and
hard-to-read sentences. A real example: on one published page the tool pointed
at `leverage` and asked what the product actually does. The suggested answers
live in a saved file, so changing one there changes the answer here.

**What it does not do** — three "Not covered" lines: it does not say whether a
person or a model wrote the text; it does not say whether a claim is true; it
does not say whether the text achieved anything.

**Why a saved file helps** — each suggested answer is stored with its reason,
its limits and where the idea came from. The tool reads that file and never
writes to it. Change a stored reason and the answer changes.

**What we know, and what we do not** — the rules are a fixed hand-written list.
6 of 6 test sentences with a bare number were flagged, 0 of 5 plain sentences
were flagged by mistake, and accuracy against human judgements is **Not
measured**. These are eleven sentences we wrote ourselves; they show the rules
fire, not that the tool is right.

**Run it**
> Python 3 with no extra packages, plus the `relate` program. Nothing calls the
> network while it runs.
>
> ```
> python3 build.py
> python3 diagnose.py --mode published --text "..."
> python3 diagnose.py --mode style --text "..."
> relate info -d ./anti-slop.rl --json
> ```

**Sources** — rendered from the citation ledger, not hand-typed.

### Internal status page (draft-only)

DONE / STAND-IN / OPEN / CLOSED, with "not implemented, never relabelled DONE,
never simulated" beside each entry. Gated behind the same runtime flag as the
truth strip so it **404s in production**. Every unconfirmed fact appears as a
machine-checkable placeholder (`data-pending="..."`) and CI asserts each
required placeholder is present and that no invented price, state, credential
or outcome appears.

---

## 3. Art assets — exact manifest

All paths relative to `brand/`. Nothing outside this list is needed.

| File | Dimensions | Format | Role | Licence / consent |
|---|---|---|---|---|
| `assets/flow-hero.webp` | 1600 × 900 | WebP (PNG mirror `flow-hero.png`) | Hero background, full-bleed, text-free | Generated in-repo; MIT; no third-party imagery |
| `assets/flow-hero.png` | 1600 × 900 | PNG | Lossless mirror / print | Same |
| `assets/flow-og.webp` | 1200 × 630 | WebP (PNG mirror `flow-og.png`) | Social share background | Same |
| `assets/flow-og.png` | 1200 × 630 | PNG | Social share fallback | Same |
| `assets/flow-texture.webp` | 1200 × 980 | WebP (PNG mirror) | Low-contrast section background | Same |
| `assets/flow-swatch.webp` | 600 × 400 | WebP (PNG mirror) | Inline swatch in §5 | Same |
| `assets/flow.svg` | 1600 × 900 | SVG | Optional animated/edited flow; `feTurbulence` + `feDisplacementMap` | Same |
| `assets/wordmark.svg` | 760 × 180 | SVG | Header wordmark, editable `<text>`, transparent with light lettering for dark surfaces. PNG preview is rendered on dark | Generic installed font stack; no font licence to ship |
| `assets/lockup.svg` | 1000 × 200 | SVG | Footer lockup with mark + tagline | Same |
| ~~`assets/favicon.svg`~~ | — | — | **Retired 2026-12-04.** No favicon link or header icon on any page. |
| `assets/og-card.svg` | 1200 × 630 | SVG | Composed social card | Same |
| `assets/og-card.png` | 1200 × 630 | PNG | Rendered social card | Same |
| `assets/design-system.svg` | 1200 × 1020 | SVG | Reference sheet, not shipped to the public page | Same |
| `tokens.css` | — | CSS | shadcn dark tokens + component classes | MIT |

**Consent requirements:** none. There are no people, no brands, no customer
marks, no stock photography and no model-generated likenesses. All imagery is
procedural and generated by `brand/flowfield.py`. System fonts only — no webfont
licence and no external font request.

**Lettering rule:** production lettering stays editable SVG `<text>` or real
HTML. Raster plates are text-free. Never bake a wordmark, headline or label into
a PNG/WebP.

---

## 4. Do not produce

- AI-generated people, faces, hands, mascots, robots or brain/sparkle "AI" icons.
- Stock photography, customer logos, testimonials, "as seen in" strips, badges.
- Pricing tables, plan tiers, signup forms, account screens, uptime/SLA claims.
- Fake dashboards, invented metrics, accuracy percentages, fake charts.
- Gradient meshes with baked-in lettering; any raster containing production text.
- A light theme. Dark is the brand.
- Any claim that an OPEN capability is live, that accuracy is validated, or that
  the tool detects AI authorship.
- External font, image, script or analytics requests. The site must work offline.
- Hardcoded truth strip or status page copy — both are flag-driven.
- Exact test counts or dated build numbers in public copy.

---

## 5. Composition rules

- Hero: `flow-hero.webp` full-bleed, with the left scrim from `.cn-flow::after`
  in `tokens.css`. Lettering sits on the left half, never on the bright right.
- Use `bg-card`, `border-border`, `text-muted-foreground`, `rounded-lg` (0.5rem),
  `ring` — shadcn surfaces, not custom shadows.
- One real worked example in §2, not a feature grid.
- The one number a casual reader should retain is the coverage measurement, and
  it must appear with its population ("a disclosed probe set", six claim probes
  and five clean controls) adjacent to it. Never render it alone in a headline.
- Keep the probability/flag distinct from authorship, truth and value.
- Terse nav and button labels. Save the point of view for headlines and
  explanatory text. A CTA names the action, not the brand position.

---

## 6. Acceptance checks (for the eventual build)

- Truth strip present in the first screenful; status page 404s when the flag is
  off; publishing changes configuration, not page copy.
- CI asserts every `data-pending` placeholder is present and that no invented
  price, state, credential or outcome appears in the built output.
- Prohibited-claim grep scoped to public copy; the internal status page
  legitimately names the prohibitions and must not trip it.
- No subresource attribute points to an `http(s)` URL (`xmlns` is a namespace,
  not a request). No external fonts.
- Desktop and mobile browser checks: text wrapping, overflow, visible focus,
  semantic headings/labels, contrast, console errors, failed requests.
- Direct navigation and deep links; refresh behaviour; no placeholder content,
  broken controls or clipped layouts.
- Exact asset dimensions verified with a script before handoff.
- Read the headline, explanation and CTA aloud in sequence. If it sounds like
  campaign language, revise.

---

## 7. Honest limits of this brief

- No target repo or domain chosen; no spec written; no approval gates passed.
- No user research. The audience and job are hypotheses.
- The name is a proposal. Every asset is generated from `brand/brand.json` so a
  rename is a one-line edit plus one generator run.
- Accuracy and value created remain `null / untested`. The site must not imply
  otherwise.
