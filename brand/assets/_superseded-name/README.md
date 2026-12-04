# SUPERSEDED NAME — NOT FOR USE

Owner decision 2026-12-04: the product is named **anti-slop**. The bracketed
proposal below was rejected and is kept only as the record of what was
delivered and replaced. `brand/brand.json` holds the decided name. Nothing in
this directory should be used on a public surface, asset or submission.

---

## Archived Section 1 (rejected proposal)

**Recommended:** `Citation Needed` / `[citation needed]`

It is the editorial mark Wikipedia editors append to an unsourced statement.
That is the product's exact mechanism: point at the claim, ask for the evidence,
do not decide whether the claim is true. It also matches the graph ontology —
a `ClaimFinding` with no supporting `EVIDENCED_BY` edge is literally a claim
that needs a citation. [INFERRED: conceptual fit]

**Method used:** Jobs-to-be-Done (Clayton Christensen et al., *Competing Against
Luck*, 2016; Bob Moesta's four forces), applied to the job rather than the
feature list, with the anti-slop rule refusing the first five obvious names.

The job:

> When I am about to publish a landing page, product page, doc or release note
> and I cannot tell which sentences make claims I cannot back up, I want
> something to point at the exact span and ask me for the evidence, so I can
> publish without quietly inventing facts.

The four forces: the push is publishing copy you cannot defend; the pull is a
ranked list of concrete spans; the anxieties are a tool that "detects AI" or
invents an owner; the habit is shipping without a check. The brand is built
against forces 3 and 4, not 2 — it is quiet, local, and refuses to guess.
[INFERRED]

**Refused first five** (baseline distribution): `Unslop`, `SlopCheck`,
`ClaimCheck`, `AntiSlop`, `Evidence`. All are noun-plus-category shapes that
could have been generated for any other prompt. [VERIFIED: generation record]

**Alternatives** [INFERRED]:

- **Burden of Proof** — a legal term for the obligation to support a claim.
  Ties back to the reader-burden work and puts the obligation on the writer.
  Tradeoff: longer, formal, hard to own.
- **Voucher** — the bookkeeping document that evidences a figure. Concrete and
  domain-foreign. Tradeoff: also means a discount coupon, the wrong reading.

**Live-field check** [VERIFIED]: read the Devpost `relate.devpost.com` project
gallery, all 8 pages, 169 entries (176 distinct names across cached pages).
No exact collision with any of the three candidates. There is a crowded
**Trace / Graph / Trail / Audit / Cite** cluster — `CiteMap`, `CiteWeave`,
`CrossCheck`, `Groundwork`, `Precedent`, `Paper Trail`, `AuditGraph`,
`Deadline Trace`, `Claim Graph`, `Claim Rings` — which is a reason *not* to name
this another `ClaimX` or `CiteX` product.

**Known collision** [VERIFIED]: a browser extension called "Wikipedia Citation
Needed" exists. It is not an in-play hackathon entry and does not gate this
choice, but it is a real tradeoff for anyone wanting a unique coined name.
Domain and trademark availability were **not checked** [OPEN DECISION].

## Why it was rejected

The owner rejected it 2026-12-04. It named a defect in someone else's sentence
rather than the job; it implied citation-finding while the graph abstains on
truth and authorship; brackets cannot serve as a domain, package, CLI flag or
spoken name; it is Wikipedia insider jargon on a plain-language product; and it
was never approved — `brand.json` had it as an open owner decision.
