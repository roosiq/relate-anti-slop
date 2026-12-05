# Proposal — withdraw the W06 trailing-participle rule

## Measured problem

Running the published-copy lane over all 257 notes (117,306 words) published at
https://ryancook-research-wikis.r-k-cook.workers.dev/ produced 250 findings, of
which 218 were `inflation`; 213 began with an `-ing` word. Every sampled case
was an ordinary technical participial clause, e.g. "TREC distinguishes the
statement of information need (the topic) from the data structure given to the
system (the query), framing the query as an encoding of the need."

## Root cause

`DR056` in `research/detector-rules.json` is
`,\s+([a-z]+ing\b[^.!?]*)[.!?]?$`; `DR057` is a small finite-verb allowlist.
`structural_claim_findings` emitted the match as `kind='inflation'` with the
question "What does the product actually do, in plain words?". The graph already
records this as a partial-fidelity derivation: "regex lost the POS/grammar
requirement; a noun ending in -ing fires the rule". `research/pattern-registry.md`
names the false-positive risk explicitly: "Legitimate participial clauses
describing a real consequence."

Two defects at once: the rule fires on nouns and legitimate consequence clauses,
and an authorship-adjacent triage cue is scored as benefit inflation. W06 is not
a claim-support or readability construct; the `unslop-draft` skill keeps those
lanes separate. A first hypothesis (splitting sentences on newlines) was tested
and **rejected**: it raised the count from 213 to 282, because more line-final
clauses matched the end anchor.

## Decision

Withdraw W06 from the published-copy claim lane. Do not add a POS tagger to a
stdlib-only offline tool, and do not substitute a word list for the grammar
requirement. DR056/DR057 stay declared in the store with their honest
partial-fidelity provenance, but the interpreter no longer applies them. The
`Detector` node DET02 is marked `implementation='withdrawn'`,
`graph_sourced=false`, with the reason in its note. Reimplementation is an open
decision requiring a POS/dependency parser and a disclosed probe set.

## Non-goals / must not change

- No change to A01 (structural figure rule) or W08 (vague authority).
- No change to the lexicon inflation words (`leverage`, `transform`, `seamless`).
- No change to CLI output format, no new rule family, no new Method node.
- No numeric accuracy or value claim; both remain untested.
- No private-vault note is read or stored; evidence is hash-only.
- No deploy and no Devpost submission.

## Acceptance

`test_w06_false_positive_fix.py`: RED (8 failures) -> GREEN. Every legitimate
participle case is clean; genuine inflation, A01 and W08 still fire; the
withdrawal is queryable in the graph. Full battery green, `verify.py` 65/65,
repeat 10/10, 0 stale hashes after the settle. A corpus re-run over the 257
published notes is recorded in the external evidence report.
