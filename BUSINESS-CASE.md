# Business case — working draft

This is a **hypothesis document**, not a pitch deck. It states what is known,
what is reported, and what is still open. No customers, pricing, traction,
market size, uptime, SLA or certification figures appear here, because none
exist. It is a local prototype; nothing is deployed.

## The problem, plainly

People who publish copy — landing pages, product pages, docs, release notes —
often cannot tell which sentences make claims they cannot support. Benefit
words stand in for facts, percentages appear without a population, and
absolute certainty appears where only an estimate is possible. The reader is
left to supply the evidence.

Three things make this current:

- Search platforms treat scaled, low-value generated content as spam
  regardless of how it was produced. Google's spam policies name "scaled
  content abuse" as unoriginal content providing "little to no value to users,
  no matter how it's created".[1]
- Disclosure duties are being written into law: Article 50 of the EU AI Act
  sets transparency obligations for AI-generated content.[4]
- Plain-language practice already frames the issue as a reader burden —
  whether a document can be found, understood and used. ISO 24495-1 and the
  US plainlanguage.gov guidance are the reference points.[5][8]

## Evidence, and how strong it is

BetterUp's "workslop" page reports a September 2025 online survey of 1,150
full-time U.S. desk workers: 40% said they had received workslop in the
previous month, with an estimated $186 per employee per month in lost
productivity.[2] These are **vendor-affiliated, self-reported survey
figures**, not independently audited measurements. They establish that the
problem is reported, not its prevalence or cost. HBR published a related
account of AI-generated "workslop" in the workplace.[3] Neither source
validates any tool; reports of harm are not the artifacts that caused them.

Detection is not a substitute. GPTZero states it abandoned perplexity and
burstiness as its primary method,[6] and the DIPPER paraphrase attack reduced
DetectGPT detection from 70.3% to 4.6% at a 1% false-positive rate.[7] A tool
that guesses authorship answers a different question, and is fragile under
rewriting.

## What the product does

Given published copy, the tool flags claim shapes it cannot support from the
text alone: benefit inflation, invented certainty, unsupported figures, vague
product assertions and rhetorical slogans. **Coverage is partial**: the rules
are hand-curated lexicons, not a learned model, and their measured coverage on
a disclosed probe set is recorded in `claim-coverage.json`. For each flag it gives a
plain-language fix, asks for the evidence, and never rewrites the claim into
something stronger. The reasons behind each fix live in a persistent Relate
graph, so an agent can traverse the path from a finding to the method, its
limits and its evidence sources.

The graph is the product's memory, not a score: it also records which
constructs it refuses to measure. `value_created` is an explicit abstention
with zero measuring methods.

## What it does not do

- It does not decide whether copy was AI-written.
- It does not verify that a claim is true.
- It does not score the value a document created.
- It does not claim accuracy against human-resolved outcomes. That evidence
  does not exist yet; the correlation between slop-like content and value
  created is recorded as `untested` (`null`), not as a number.

## Who has the problem

Working hypothesis, **OPEN**: people who publish copy without an editorial
review step — small product teams, developer-maintained docs, solo
publishers. This has not been validated with users. The adjacent, better
established need is the platform side: search policy already penalises
low-value scaled content,[1] and disclosure law is being written.[4]

## Competition and adjacent approaches

This sits beside, not above, four existing approaches: authorship and
AI-text detectors,[6][7] platform content-quality policy,[1] plain-language
standards,[5][8] and transparency regulation.[4] No claim of uniqueness or
superiority is made; the differentiation is a narrow one — asking for
evidence instead of guessing authorship — and it is unproven.

## Business model — hypotheses, all OPEN and unvalidated

- **Agent-distributed, no hosted service.** A portable prompt/skill contract
  runs inside the reader's own agent. Cost to the user is a local checkout.
  Consequence: no recurring revenue, but no infrastructure or data-handling
  burden.
- **Editorial review layer.** Teams adopt it as a pre-publish check. Unproven
  willingness to pay; no pricing is proposed.
- **Evidence/citation service.** Extend the graph to hold an organisation's
  own claim-to-evidence records. Speculative; would change privacy and
  storage properties and is not built.

None of these has a customer, a price, a pilot or a conversion number. They
are labelled OPEN deliberately.

## Risks

- **Construct risk.** Earlier versions measured obligation slots, which
  published copy largely lacks; on 106 real published pages that version
  produced mostly one repeated false positive. The published-copy lane is a
  correction, not a validated fix.
- **Evidence risk.** No human-resolved verdicts exist. A green test suite is
  code validity, not construct validity.
- **Adoption risk.** No live Copilot/Claude Code/MCP integration is built;
  the command files are plain text, not wired.
- **Overclaim risk.** Claiming "detects AI" or quoting an accuracy figure
  would break the truth boundary and the product's own rules.

## What would validate it

1. A held-out, source-diverse corpus of at least 2,000 provenance-backed
   `(published copy, claim, resolved evidence)` instances with human
   adjudication under a written rubric.
2. Predeclared abstention states and an absolute quality floor; a protected
   final evaluation set.
3. Independent measurement of whether editors act on the flags, separate from
   whether the flags are "correct" against a label.
4. Only then: any public accuracy or usefulness claim.

Until then the honest position is: a well-specified, reproducible prototype
with a narrow, testable hypothesis and no demonstrated real-world effect.

## Sources

[1] https://developers.google.com/search/docs/essentials/spam-policies
[2] https://www.betterup.com/workslop
[3] https://hbr.org/2025/09/ai-generated-workslop-is-destroying-productivity
[4] https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50
[5] https://www.iso.org/standard/78907.html
[6] https://gptzero.me/news/perplexity-and-burstiness-what-is-it
[7] https://arxiv.org/abs/2303.13408
[8] http://plainlanguage.gov
