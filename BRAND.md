# Brand and voice — anti-slop

> **Superseded in part.** The full brand system now lives in
> `brand/BRAND-BOOK.md` (name, shadcn-dark design framework, distorted flowing
> imagery, asset manifest) and `brand/WEBSITE-BRIEF.md` (site handoff). This page
> keeps the original voice contract and truth boundary; the visual direction
> below is the earlier light/geometric one and is no longer current. The product
> name was decided by the owner on 2026-12-04: `anti-slop`
> (`brand/brand.json`).

**The product name is `anti-slop`**, decided by the owner on 2026-12-04. It is
lowercase, unbracketed, and generated from one token in `brand/brand.json`;
the swap test proves a rename is one token edit plus one generator run. The
earlier bracketed proposal is archived under
`brand/assets/_superseded-name/README.md` — not for use. This page keeps the
original voice contract and truth boundary; the visual direction below is the
earlier light/geometric one and is no longer current.

## Truth boundary (first-screenful fact, not a footer note)

This is a **local prototype**, not a hosted service. The documentation is
served at `anti-slop.ryancook.name`; the check itself runs offline from a local
checkout and reads a persistent Relate store on disk. There is no hosted tool,
no signup, no public API, no pricing, no customers, no uptime or SLA.
A reader must be told this beside the first product claim, not in a disclaimer
at the bottom.

Do not claim: hosted availability, accounts, tiers, accuracy guarantees,
"detects AI", "private by design", certifications, customers, traction, or
market share. Do not invent a number to fill an unconfirmed field.

## Copy contract

```text
Audience: people who publish copy — developers, editors, small teams
Job: decide whether a claim in their own copy is supportable, and what to ask for
Voice: plain, skeptical, specific; names the limit and stops
Must say: what the tool flags, why, that it does not verify truth or authorship,
          that it is a local prototype, and what it abstains from
Must not say: AI-written verdicts, accuracy guarantees, benefit inflation,
              invented certainty, slogan chains, fake empathy
Preserve: the decided name `anti-slop`, routes, construct separation, privacy truth
Remove: "transform", "unlock", "seamless", "effortless", "game-changing",
        "leverage", "synergy", "delve into", "embark on", "world-class"
```

## Voice as observable choices

- **What the writer notices:** a line they are about to publish that makes a
  promise they cannot support, a benefit word doing the work of a fact, a
  vague quantifier, an absolute certainty.
- **What it distrusts:** unqualified figures, "always"/"never" claims,
  authorship guesses, style scores presented as proof.
- **What it refuses to claim:** that the copy is AI-written, that a claim is
  false, that the document created value, that a reader was helped.
- **Sentence rhythm:** short declarative sentences, one explanatory sentence
  where a limit needs it. No slogan chains, no rhetorical questions, no
  mic-drop fragments.
- **Vocabulary:** the writer's verbs first — "run", "see", "decide",
  "edit", "ship" — then ordinary words like "file", "line", "keep", "change",
  "cut". The check belongs inside the writing loop, not behind a web form. Use
  "abstain" only in internal records.
- **How much explanation:** enough to let the reader decide whether to act,
  then stop.

## Hero, subhead, CTA — SUPERSEDED, NOT FOR USE

> Owner request 2026-12-04 converted the page to technical documentation with
> minimal marketing. The draft below is retained as the archived record of the
> earlier landing-page direction. The deployed page has no hero, slogan or CTA.



```text
[Hero] Cut the slop from the page you are about to publish.
[Truth strip] Local prototype — runs offline on your machine. No account,
              no hosted service, no data leaves the checkout.
[Subhead] Run the check on the file you are writing. anti-slop points at the
          filler: inflated numbers,
          stock buzzwords, empty slogans. It asks one plain question per line.
          You keep final cut. It does not guess who wrote the text or score its
          value.
[CTA] Run the check
```

The CTA names the action. It does not repeat a brand position.

## Construct separation is part of the brand

The tool reports four separate things and never merges them: ambiguity,
published-copy claim support, slop-likeness, and authorship probability.
`value_created` is an explicit abstention, not a score. Public copy must keep
these distinct — a resemblance score is "not a claim about who wrote it".[5][8]

## Status (honest, kept on an internal page)

- **DONE:** deterministic parser; persistent Relate store (exact counts in
  `manifest.json`); runtime read-only Cypher; seven TDD suites; a portable
  agent contract; a real user-journey transcript; a 24-page research wiki.
- **STAND-IN:** the published-copy claim lexicons are hand-curated, not
  learned; the fixtures are local published pages.
- **OPEN:** live Copilot/Claude Code/MCP wiring; a
  human-resolved validation corpus; hosted deployment.
- **CLOSED:** no authorship probability score; no value-created score; no
  numeric correlation claim. These are decisions, not shipped features, and
  they are not relabelled DONE.

Unverified facts appear only as machine-checkable placeholders in internal
surfaces. Public pages state an unconfirmed fact once in plain language. No
pricing, plan tiers, signup, customers, uptime, SLAs or certifications appear
anywhere.

## Mark — retired from public surfaces

Owner request 2026-12-04: "remove the weird icon". The geometric three-node
mark is no longer used on the site, the browser tab, the lockup or the social
card. The header is text-only: the wordmark `anti-slop` in real HTML. No
`rel="icon"` link is emitted and no favicon asset is deployed.

`assets/mark.svg` / `assets/mark.png` and the generated favicon copies remain
as archived design artifacts under `brand/assets/_superseded-mark/README.md` —
not for use. `test_published_copy.py` still asserts the two original files
exist as a historical record.

## Sources

[5] https://www.iso.org/standard/78907.html
[8] http://plainlanguage.gov
