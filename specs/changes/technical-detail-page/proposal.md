# Proposal — a dedicated technical detail page

## Goal

Move the technical depth competitors put in their main submission description
onto its own page, while keeping the plain-language meaning up front on both the
main page and the Devpost description.

## Why

Measured comparison against 188 submissions: our Devpost project description is
185 words with one technical signal; the field median is 792 words and 175/188
mention Cypher. The detail exists in `README.md` (4,765 words) and
`SUBMISSION.md`'s judge walkthrough, but not in the first screenful. The owner
asked for that depth on a separate technical page, not in the description.

## Non-goals / must not change

- No change to the main page's plain-language voice or 480-word ceiling.
- No invented graph traversal: 0 of 32 named queries use a variable-length
  path, and the page states that boundary explicitly.
- No client-side JS, inline styles or external runtime subresources.
- No new product capability, storage, API or branding.
- No Devpost submission.

## Changes

- `site/src/technical.html`: opens with `In plain words`, then Relate modes,
  graph model + measured counts, a verbatim runtime Cypher query, the
  fixed-hop / catalogue boundary, install commands, dated measurements,
  disclosures and non-claims.
- `site/src/worker.js`: public `/technical` route plus two aliases, served from
  a generated fragment, not draft-gated.
- `site/scripts/sync.py`: generates `TECHNICAL_HTML`, gates the page
  (meaning first, no scripts/inline styles, no prohibited claims outside code
  blocks, at least two code blocks) and allowlists the routes.
- `site/scripts/check.mjs`, `site/scripts/verify_live.py`: matching gates.
- `site/src/index.html`: one "Technical detail" link; `site/src/sitemap.xml`:
  the new URL.
- `SUBMISSION.md`: meaning stays up front, one pointer to the technical page.
- `README.md`, `HACKATHON.md`: pointers.
- `sor.py`: hash the new public copy as a Document; update the deployment
  version.
- `test_technical_detail_page.py`: RED gate (19 tests).

## Acceptance

RED 18/19 fail; GREEN 19/19; all suites green; `verify.py` 65/65; repeat 10/10;
0 stale hashes after the final settle; both hostnames 51/51 live checks;
desktop and mobile browser QA clean; fresh public clone builds and passes.
