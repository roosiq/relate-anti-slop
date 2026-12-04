# Spec — documentation page on Cloudflare, shadcn design tokens

## Goal
A static technical documentation page for `anti-slop`, built on the
shadcn/ui dark design-token layer, deployed as a NEW Cloudflare Worker on
`workers.dev`. It states what the local prototype does, what it refuses to
conclude, how the Relate graph is used, and how to run it. Marketing is kept to
a minimum: a sidebar of sections, reference tables, code blocks and a compact
status list replace the earlier hero and calls to action.

## Non-goals
- No custom domain, zone route, DNS change, git commit or push.
- No overwriting any existing Worker or live site.
- No signup, pricing, accounts, analytics, hosted service, or client-side JS.
- No invented accuracy, value, customers, traction, or availability claims.
- No light theme. Dark is the brand.
- No Tailwind/React runtime. shadcn **tokens** (HSL CSS variables) are used
  with plain semantic CSS; this is documented rather than implied.

## Acceptance criteria
1. `public/` is a clean deploy dir containing only deployable files; sync
   re-runs guards and wipes it first.
2. Page uses the exact shadcn HSL triplets from `brand/tokens.css`; token
   contract is machine-readable.
3. No injected banner. The local-prototype status is stated once in the
   metadata grid; `/status` stays draft-gated by `DRAFT_MODE` and 404s when the
   flag is off.
4. Every unconfirmed fact is a `data-pending` placeholder; CI asserts each is
   present and that no invented price/state/credential/outcome appears.
5. No external runtime refs (no CDN scripts, external fonts, external
   stylesheets). Every referenced local asset returns 200.
6. `wrangler deploy --dry-run` passes; upload succeeds; `workers.dev` GET
   matches the expected body byte-for-byte after token substitution.
7. Real-browser acceptance: desktop + mobile, zero console errors, zero failed
   requests, zero broken images, visible focus, no horizontal overflow.
8. Deep link, unknown-route branded 404, `/_health`, `robots.txt`,
   `sitemap.xml` and security headers verified on the live surface.
9. Custom-domain state checked via the Cloudflare API; workers.dev-only stated.

## Affected paths
`site/` (new), `brand/tokens.css` (read-only source of tokens). The research
artifact, graph, bundle and zip are not modified by the site build.

## Verification commands
```
python3 site/scripts/sync.py
node --check site/src/worker.js
node site/scripts/check.mjs
wrangler deploy --config site/wrangler.jsonc --dry-run
wrangler deploy --config site/wrangler.jsonc
python3 site/scripts/verify_live.py <workers.dev-url>
wrangler deployments list --config site/wrangler.jsonc
```

## Reader-first rewrite (2026-12-04)

Applied `research/current-content-audit.md`: reader-facing headings, one real
captured before/after example, the `6 of 6` stat panel removed, the internals
section deleted, negation ratio 48% → 9.5%, rule-of-three triads 5 → 0. The
worked example is a real CLI run (`research/site-worked-example.txt`). Three
measured detector gaps (A01 / W06 / W08) were fixed in the same pass so the
hero claim is true. RED suite: `test_site_content_fixes.py`.

## Documentation conversion (2026-12-04)

Owner request: "make our site more like a technical documentation site with
minimal marketing". Added `test_docs_site.py` (7 RED assertions): a sticky
sidebar linking eight section ids, three reference tables, command blocks,
`In plain words`, no hero/CTA/card furniture, low negation load and no internal
jargon. `sync.py` gained `NO_MARKETING`; `check.mjs` and `verify_live.py`
markers were updated to the new section names; both asset guards allowlist the
`/status` Worker route. The reader-first landing-page rewrite below is kept as
the record of the previous direction, not as current layout.

## Plain-language rule
All public copy and all tool output must be understandable without internal
terms. `sync.py` and `test_writing_style.py` WS7 reject internal jargon in the
deployable page. The 2026-12-04 rewrite removed node names, construct ids,
`ABSTAIN` and `null / untested` from the public page.

## Must not change
No existing repo, Worker, route, DNS record or custom domain. No secrets in
source. No push or force-replace.
