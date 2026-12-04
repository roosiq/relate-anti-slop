# Atomic pattern registry

**93 isolated patterns. Status: research / detection-ready spec; no implementation emitted.**

Each record is one individually detectable unit. `probe` is a constructed minimal trigger, not a collected corpus example. 
Wikipedia primary page: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing (rev 1389425302, 2026-12-03). Guide: https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup/Guide_and_resources.

## Axes

- **`claim_support`** — Does the copy back up what it asserts? (our published lane, C9)
- **`readability`** — Is the writing easy to follow? (our style lane, C10)
- **`draft_obligations`** — What must the reader supply? (our ambiguity lane)
- **`content_framing`** — Is the page about the reader or about the tool?
- **`self_reference`** — Claims the tool makes about itself
- **`structural_gap`** — A missing capability or inconsistency in the app
- **`authorship_triage`** — Wikipedia-style LLM-likeness cues — NOT a construct of this app
- **`process_provenance`** — Needs evidence outside the text — explicit abstention
- **`negative_control`** — Wikipedia says this is ineffective; never score it

## Parsing strategies (the "full list of options" for how to detect)

### P1 — Co-occurrence / density, not single words

- From: WP:AISIGNS "High density of AI vocabulary"
- Recipe: One cue is coincidence. Score clusters per structural unit (per sentence/clause, not per token). Wikipedia: "where there is one, there are likely others".
- Inspiration for our app: Our lanes fire one finding per regex hit. A cluster gate over sentences is the missing layer.

### P2 — Position in the sentence or document

- From: WP:AISIGNS (sentence-initial "Additionally", trailing -ing clauses, lead sentences, section titles)
- Recipe: Attach an offset and a position role (sentence-initial / clause-final / heading / lead). The same word in a different position is a different signal.
- Inspiration for our app: Fixes the measured A01 gap: our figure rule only fires at sentence start.

### P3 — Grammar-derived, not word-list

- From: deterministic-text-extraction skill; Wikipedia "Signs of human writing / Syntax"
- Recipe: Detect POS/dependency shapes: sentence-final present-participle clause with no finite verb; coordinated triple of same POS; copula absent where a copular predicate is expected. One tag pattern must catch several surface realisations.
- Inspiration for our app: Avoids laundering a "bad words" table into a detector.

### P4 — Presence detectors paired with absence detectors

- From: WP:HUMANSIGNS (simple is/has, plain verbs, qualifiers, superlatives)
- Recipe: When measuring emptiness, also count concrete nouns, proper nouns, resolved dates, explicit actors and numerals. Keep them on a separate axis.
- Inspiration for our app: Our lanes are almost purely absence/flag detectors.

### P5 — Named negative controls

- From: WP:AISIGNS "Ineffective indicators"
- Recipe: Maintain an explicit rejected-pattern list (perfect grammar, mixed register, formal prose, isolated transitions, unsourced content). Never let them enter an aggregate.
- Inspiration for our app: Wikipedia AI-vocabulary terms belong here for our app, not in a lexicon.

### P6 — Era drift / dated clusters

- From: WP:AISIGNS model-era breakdown (GPT-4 → GPT-6)
- Recipe: Tag each cue set with an observed date window; treat it as time-bounded evidence, not a permanent rule. Wikipedia warns much of the list is outdated as of Aug 2026.
- Inspiration for our app: Any rule we adopt needs a date and a review condition.

### P7 — Structural / markup irregularities

- From: WP:AISIGNS "Markup irregularities", G15 technical indicators
- Recipe: Parse the document structure: heading levels, code fences, unused named references, placeholder tokens, utm parameters, oaicite/turn0search0 artifacts.
- Inspiration for our app: Objective signs G15 accepts; no style judgement needed.

### P8 — Citation validation (external evidence)

- From: WP:AISIGNS "Citations"; G15 "non-existent or nonsensical references"
- Recipe: Resolve URLs, DOIs, ISBN checksums. Requires network/authority outside the text.
- Inspiration for our app: Our app is offline: declare this an abstention, never a zero.

### P9 — Process / provenance evidence

- From: WP:HUMANSIGNS (pre-2022-11-30 text, ability to explain editorial choices)
- Recipe: Needs revision history or a person. Not recoverable from text.
- Inspiration for our app: Explicit abstention node, not a scored feature.

### P10 — Descriptive, not prescriptive; ask, do not accuse

- From: WP:AISIGNS lead + caveats; cleanup guide "be vague about how it was determined" (WP:BEANS)
- Recipe: Emit spans and questions, not verdicts. Never reveal the detection recipe to a subject. Never treat the sign as the problem itself.
- Inspiration for our app: Matches our "ask, never invent" rule; argues against a score output.

### P11 — Cross-unit comparison (before / after, lane vs lane)

- From: Our measured app gaps A02/A05; intervention-delta design
- Recipe: Re-run all deterministic parses on both artifacts; require the targeted finding gone and no other axis worse.
- Inspiration for our app: The proposed Fix Resolution gate from research/content-fix-architecture.md.

### P12 — Document-level framing inventory

- From: Site self-audit S01/S08/S10
- Recipe: Inventory section headings and classify each by subject (reader / tool internals / limits / sources). Count, do not score sentiment.
- Inspiration for our app: Detects an audit report wearing a landing page's clothes.

## In-scope summary

- `adopt`: 46
- `negative_control`: 15
- `out_of_scope`: 9
- `propose`: 23

## Group summary

- `A_app_gaps`: 6
- `C_chatbot`: 14
- `E_comments`: 7
- `F_style`: 10
- `H_human_signs`: 6
- `L_language`: 10
- `R_references`: 10
- `S_site_audit`: 10
- `W_content`: 12
- `X_negative_controls`: 8

## Patterns

### A_app_gaps

#### A01 — App gap: Figure rule requires sentence-initial claim verb

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: The unsupported-figure regex only fires when a claim verb starts the sentence; measured 3/8 on natural sentences.
- Parseable signal: Regex anchored with (?:^|(?<=[.!?])\s+)(?:improv|boost|increas|reduc|…).
- Detection recipe: Grammar-derived replacement (P3): detect a numeral+%/x anywhere in a clause with a change verb, regardless of position. Add the 8-sentence probe as a RED baseline.
- Probe: `Our platform boosts productivity by 300%.`
- False-positive risk: Over-firing on legitimate figures.

#### A02 — App gap: Cross-lane disagreement

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: Ambiguity lane flags an evidence gap the published lane misses on the same sentence.
- Parseable signal: Two lanes on one string produce divergent finding sets.
- Detection recipe: P11: re-run all lanes on every input and reconcile; report conflicting findings as a first-class object.
- Probe: `Same input: published 0, ambiguity 1 [evidence].`
- False-positive risk: Lanes measure different constructs; disagreement can be correct.

#### A03 — App gap: Wikipedia claim-support tier unflagged

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `propose`
- What it is: "Industry experts argue…" and "-ing" analyses fire no rule in any lane.
- Parseable signal: Absence of W06/W08 detectors.
- Detection recipe: Implement W06 (POS pattern) and W08 (indefinite authority subject) with a RED test and a disclosed probe set.
- Probe: `Industry experts argue our platform boosts productivity by 300%.`
- False-positive risk: Human writers also use these.

#### A04 — App gap: No Fix / FixOutcome objects

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: Measured: Fix 0; GuidanceRule 14, ImprovementCheck 5, Revision 3.
- Parseable signal: Graph label inventory.
- Detection recipe: Schema + store-backed RED test asserting the families exist and are non-empty.
- Probe: `MATCH (n:Fix) RETURN count(n) → 0`
- False-positive risk: None.

#### A05 — App gap: Lanes parse independently

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: No re-parse across axes; style proof never checks claim/ambiguity regressions.
- Parseable signal: Single-axis output.
- Detection recipe: P11: one resolver re-parses all axes on before and after.
- Probe: `Style swaps words, then stops.`
- False-positive risk: None.

#### A06 — App gap: No persisted intervention delta

- Source: `Measured on this host, 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: Only ambiguity mode has an in-memory improvement_verified; nothing is persisted.
- Parseable signal: Absence of a delta/proof node.
- Detection recipe: Hash-only FixOutcome with before/after digests, delta and verdict.
- Probe: `improvement_verified printed, never stored.`
- False-positive risk: None.

### C_chatbot

#### C01 — Collaborative communication

- Source: `Wikipedia:Signs of AI writing / WP:CERTAINLY / WP:COLLABCOMM` (`WP:CERTAINLY`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Chatbot correspondence pasted into article text ("I hope this helps", "Certainly!").
- Parseable signal: Second-person address or assistant closing phrase.
- Detection recipe: Structural: 2nd-person pronoun + offer/closing in non-dialogue prose; position (P2) in article body.
- Probe: `Here is a Wikipedia-style article on the subject. I hope this helps!`
- False-positive risk: Legitimate in help pages.

#### C02 — Hedging disclaimers about source availability

- Source: `Wikipedia:Signs of AI writing / WP:AIDISCLAIMER` (`WP:AIDISCLAIMER`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: "While specific details are limited…", "based on available information".
- Parseable signal: Epistemic hedge about sources at paragraph start.
- Detection recipe: Position (P2) + hedge clause; Wikipedia dates sub-variants by era (P6).
- Probe: `While specific details are scarce, based on available information the subject should be treated as notable.`
- False-positive risk: Legitimate academic hedging.

#### C03 — Phrasal templates and placeholder text

- Source: `Wikipedia:Signs of AI writing / WP:AIPLACEHOLDER` (`WP:AIPLACEHOLDER`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Unfilled template slots in prose.
- Parseable signal: Bracketed placeholder or "insert X here".
- Detection recipe: Structural token patterns: [Date], [Birth Date], URL placeholders. G15 accepts unfilled placeholders.
- Probe: `Smith was born on [Birth Date].`
- False-positive risk: Human-made article templates also use placeholders (G15 footnote).

#### C04 — Date placeholders

- Source: `Wikipedia:Signs of AI writing / WP:AIPLACEHOLDER` (`WP:AIPLACEHOLDER`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Literal date placeholders.
- Parseable signal: Bracketed date token.
- Detection recipe: Character pattern.
- Probe: `[Insert year]`
- False-positive risk: Templates.

#### C05 — URL placeholders

- Source: `Wikipedia:Signs of AI writing / WP:AIPLACEHOLDER` (`WP:AIPLACEHOLDER`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: example.com / [URL] in citations.
- Parseable signal: Placeholder domain token.
- Detection recipe: Literal domain + bracket pattern.
- Probe: `https://example.com/source`
- False-positive risk: Documentation examples.

#### C06 — Knowledge-cutoff statements

- Source: `Wikipedia:Signs of AI writing / WP:AICUTOFF` (`WP:AICUTOFF`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: "Up to my last training update…".
- Parseable signal: First-person model statement.
- Detection recipe: Historical indicator (2022–2023); low value now.
- Probe: `Up to my last knowledge update, I cannot confirm.`
- False-positive risk: Almost no false positives.

#### C07 — Prompt refusal / "as an AI language model"

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Prompt refusal"` (`WP:AISIGNS "Prompt refusal"`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Apology + self-identification + alternative offer.
- Parseable signal: First-person model self-reference.
- Detection recipe: Literal self-identification; Wikipedia notes outright refusals are now rare.
- Probe: `As an AI language model, I cannot add content, but I can help draft a bibliography.`
- False-positive risk: Quoted examples in discussions.

#### C08 — Section summaries

- Source: `Wikipedia:Signs of AI writing / WP:CONCLUSION / WP:INCONCLUSION` (`WP:CONCLUSION`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: "In summary / In conclusion / Overall" restating the section.
- Parseable signal: Paragraph-final summary opener.
- Detection recipe: Position (P2) + opener; Wikipedia dates it as historical (older models).
- Probe: `In summary, the pathway ensures rigorous research.`
- False-positive risk: Legitimate conclusions.

#### C09 — Abrupt cut offs

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Abrupt cut offs"` (`WP:AISIGNS "Abrupt cut offs"`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Text stops mid-sentence at a generation limit.
- Parseable signal: Document ends without terminal punctuation.
- Detection recipe: Structural: final token lacks sentence-final punctuation.
- Probe: `Final important tip: the ~~~~ at the very end is Wikipedia markup that automatically`
- False-positive risk: Truncated human notes.

#### PC10 — Submission statements in AfC drafts

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Submission statements"` (`WP:AISIGNS "Submission statements"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Instructions to a reviewer left inside a draft.
- Parseable signal: Imperative addressed to a reviewer at document start/end.
- Detection recipe: Position (P2) + 2nd-person imperative.
- Probe: `Delete this section before submission.`
- False-positive risk: Legitimate editorial notes.

#### C11 — Pre-placed maintenance templates

- Source: `Wikipedia:Signs of AI writing / WP:AIDECLINE` (`WP:AIDECLINE`)
- Axis: `authorship_triage` · Decision: `out_of_scope`
- What it is: Maintenance tags added before any editor would need them.
- Parseable signal: Template token in a brand-new document.
- Detection recipe: Structural: template presence + document age (needs provenance).
- Probe: `{{citation needed}} on a brand-new page`
- False-positive risk: Legitimate tagging.

#### C12 — Canned user pages

- Source: `Wikipedia:Signs of AI writing / WP:AIUSERPAGE` (`WP:AIUSERPAGE`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Boilerplate user-page text with placeholder interests.
- Parseable signal: Template-like self-description.
- Detection recipe: Structural: list of "I enjoy …" items with placeholders.
- Probe: `I enjoy contributing to articles about sports history, technology tools, and biographies.`
- False-positive risk: Genuine user pages.

#### C13 — Permissions gaming

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Permissions gaming"` (`WP:AISIGNS "Permissions gaming"`)
- Axis: `authorship_triage` · Decision: `out_of_scope`
- What it is: Attempts to work around permission/COI rules via canned instructions.
- Parseable signal: Procedural instruction text inside article/draft.
- Detection recipe: Requires platform policy knowledge outside text.
- Probe: `Declare COI on Talk page and in the edit summary before saving.`
- False-positive risk: Legitimate COI disclosure.

#### C14 — Promotional and advertisement-like language (2023-2025)

- Source: `Wikipedia:Signs of AI writing / WP:AIPUFFERY / WP:AIPEACOCK` (`WP:AIPUFFERY`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Older LLMs wrote press-release or travel-guide prose ("boasts a", "vibrant", "nestled", "in the heart of", "diverse array").
- Parseable signal: Cluster of promotional adjectives and place-description phrases.
- Detection recipe: Cluster gate (P1) over promotional adjective class per sentence; era-tagged (P6) as a historical indicator. Wikipedia notes these models tended to AVOID obvious superlatives.
- Probe: `Nestled in the heart of the region, the town boasts a vibrant and diverse array of cultural offerings.`
- False-positive risk: Legitimate travel writing; dated to older models.

### E_comments

#### E01 — Comment-specific indicators

- Source: `Wikipedia:Signs of AI writing / WP:AICOMMENT` (`WP:AICOMMENT`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Chatbot-style phrasing in discussion comments.
- Parseable signal: Second-person, assurance, canned structure.
- Detection recipe: Position (P2): comment body only.
- Probe: `You're absolutely right! Let me know if you need more.`
- False-positive risk: Polite human replies.

#### E02 — Canned assurance of policy adherence

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Edit summaries"` (`WP:AISIGNS "Edit summaries"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: "Ensured the content adheres to Wikipedia guidelines".
- Parseable signal: Procedural assurance verb + guideline noun.
- Detection recipe: Position (P2): edit summary.
- Probe: `Ensured that the article complies with neutrality and verifiability.`
- False-positive risk: Accurate summaries.

#### E03 — "Preserved / retained / avoided" procedural statements

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Edit summaries"` (`WP:AISIGNS "Edit summaries"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Copy-edit summary claiming information was preserved.
- Parseable signal: Procedural participle in summary.
- Detection recipe: Position (P2) + verb class.
- Probe: `Preserved the original citations while improving flow.`
- False-positive risk: Accurate summaries.

#### E04 — Overemphasis on parameter/template names

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Edit summaries"` (`WP:AISIGNS "Edit summaries"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Summary naming template parameters instead of the change.
- Parseable signal: Parameter-name tokens in summary.
- Detection recipe: Position (P2) + identifier pattern.
- Probe: `Updated |title= and |url= parameters.`
- False-positive risk: Legitimate technical summaries.

#### E05 — Reference to AfC review

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Edit summaries"` (`WP:AISIGNS "Edit summaries"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Summary mentioning Articles for Creation review.
- Parseable signal: AfC token in summary.
- Detection recipe: Position (P2).
- Probe: `Submitted via AfC after review.`
- False-positive risk: Legitimate.

#### E06 — Pronounced shift in writing style

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Miscellaneous"` (`WP:AISIGNS "Miscellaneous"`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: A large style discontinuity inside one document.
- Parseable signal: Variance of structural features across segments.
- Detection recipe: Corpus/segment comparison (P11); Wikipedia notes mixed registers can be human.
- Probe: `Formal prose followed by casual asides.`
- False-positive risk: Multiple human editors, youth, neurodivergence.

#### E07 — "Submission statements" in AfC drafts

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Miscellaneous"` (`WP:AISIGNS "Miscellaneous"`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Reviewer instructions left in a draft.
- Parseable signal: Imperative to reviewer.
- Detection recipe: Position (P2).
- Probe: `Delete this section before submission.`
- False-positive risk: Legitimate notes.

### F_style

#### F01 — Title case in section headings

- Source: `Wikipedia:Signs of AI writing / WP:AITITLECASE` (`WP:AITITLECASE`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Sentence-case headings replaced with title case.
- Parseable signal: Heading capitalisation pattern.
- Detection recipe: Structural: count words in heading with initial capitals beyond the first.
- Probe: `How To Use The Tool`
- False-positive risk: Proper nouns, titles.

#### F02 — Overuse of boldface / asterisk misuse

- Source: `Wikipedia:Signs of AI writing / WP:AIBOLD` (`WP:AIBOLD`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Whole phrases bolded in prose; literal ** markers.
- Parseable signal: Inline emphasis density.
- Detection recipe: Structural: emphasis markup per sentence; detect stray asterisk tokens.
- Probe: `**Standard Rotary Saws**: Typically used for drywall.`
- False-positive risk: Legitimate emphasis.

#### F03 — Inline-header vertical lists

- Source: `Wikipedia:Signs of AI writing / WP:AIBOLD` (`WP:AIBOLD`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Bullet lists where each item starts with a bold label.
- Parseable signal: List item = bold label + colon + text.
- Detection recipe: Structural: list ratio and per-item label pattern.
- Probe: `- **Construction and Renovation**: used for cutting.`
- False-positive risk: Legitimate glossaries.

#### F04 — Incorrect heading levels

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Style"` (`WP:AISIGNS "Style"`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Level-1 heading containing the article title, or multiple level-1 headings.
- Parseable signal: Heading-level sequence.
- Detection recipe: Structural: heading-level histogram.
- Probe: `# Article Title inside the body`
- False-positive risk: Some documents legitimately start at H1.

#### F05 — Emoji in headings or list entries

- Source: `Wikipedia:Signs of AI writing / WP:AIEMOJI` (`WP:AIEMOJI`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Decorative emoji at the start of a heading/list item.
- Parseable signal: Unicode emoji at token position 0 of a heading.
- Detection recipe: Structural: position-based (P2).
- Probe: `## ✨ Getting started`
- False-positive risk: Legitimate in some brand voices.

#### F06 — Curly quotation marks and apostrophes

- Source: `Wikipedia:Signs of AI writing / WP:AICURLY` (`WP:AICURLY`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Smart quotes instead of straight ones.
- Parseable signal: Unicode quotation characters.
- Detection recipe: Character-class check.
- Probe: `“seamless” experience`
- False-positive risk: Correct typography in many publications.

#### F07 — Markdown / code fences

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Markup irregularities"; G15 technical indicator` (`WP:AISIGNS "Markup irregularities"`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: ```wikitext fences, oaicite / turn0search0 / attributionIndex artifacts.
- Parseable signal: Fence tokens or model-specific citation keys.
- Detection recipe: Literal token scan of structural artifacts (P7). G15 accepts these as objective signs.
- Probe: ````wikitext
...
````
- False-positive risk: Rare false positives.

#### F08 — Bizarre wikitext

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`WP:AISIGNS "Ineffective indicators"`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Random-seeming markup errors.
- Parseable signal: Misplaced tags.
- Detection recipe: Wikipedia says this is NOT an effective indicator (browser extensions / VisualEditor).
- Probe: `Catch-22 i''s a satirical novel.`
- False-positive risk: High false-positive rate.

#### F09 — Correct wikitext

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`WP:AISIGNS "Ineffective indicators"`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Well-formed complex markup.
- Parseable signal: Valid templates.
- Detection recipe: Wikipedia: "getting the formatting correct … is normal". Never score.
- Probe: `{{cite journal|...}}`
- False-positive risk: Would punish competent humans.

#### F10 — Markup irregularities (general)

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Markup irregularities" / WP:AIMARKDOWN` (`WP:AISIGNS "Markup irregularities"`)
- Axis: `authorship_triage` · Decision: `adopt`
- What it is: Markdown fences, misplaced HTML, hallucinated templates, model-specific citation keys.
- Parseable signal: Structural artifact tokens.
- Detection recipe: P7: parse document structure for fence tokens, heading-level anomalies, undefined refs and oaicite/turn0search0/attributionIndex keys. G15 accepts the technical subset as objective signs.
- Probe: ````wiki
...
``` plus <ref name="turn0search0"/>`
- False-positive risk: Human editors also produce malformed markup.

### H_human_signs

#### H01 — Text predates ChatGPT launch

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `out_of_scope`
- What it is: Pre-2022-11-30 text cannot be LLM-generated.
- Parseable signal: Revision timestamp.
- Detection recipe: Needs revision history (P9) → explicit abstention offline.
- Probe: `An edit from 2019.`
- False-positive risk: Early beta LLMs existed.

#### H02 — Ability to explain editorial choices

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `out_of_scope`
- What it is: An editor can explain a mistake as a human error.
- Parseable signal: Dialogue, not text.
- Detection recipe: Needs a person (P9) → abstention.
- Probe: `I mistyped the URL; here is the correct link.`
- False-positive risk: Cannot be assessed from a document.

#### H03 — Simple is/has phrases

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS / WP:AISYNTAX` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `adopt`
- What it is: "there is a", "it has a" are more common in human Wikipedia prose.
- Parseable signal: BE/HAVE as main verb.
- Detection recipe: Presence detector (P4): count copular clauses per sentence. Pair with L02.
- Probe: `There is a small museum in the town.`
- False-positive risk: Wikipedia notes lead paragraphs skew the data.

#### H04 — Plain verbs over stiff synonyms

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `adopt`
- What it is: wrote vs authored, used vs utilized, died vs passed away.
- Parseable signal: Short common verb vs Latinate synonym.
- Detection recipe: Presence detector (P4): verb-class ratio, not a word list.
- Probe: `She wrote the report.`
- False-positive risk: Formal registers.

#### H05 — Qualifiers, intensifiers and wordy constructions

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `adopt`
- What it is: "very", "perhaps", "tends to", "as a result of", "in order to".
- Parseable signal: Hedge/intensifier tokens.
- Detection recipe: Presence detector (P4); Wikipedia cites Reinhart et al. PNAS 2025.
- Probe: `It perhaps tends to improve slightly.`
- False-positive risk: Could be padding too.

#### H06 — Superlative or definitive statements

- Source: `Wikipedia:Signs of AI writing / WP:HUMANSIGNS` (`WP:HUMANSIGNS`)
- Axis: `readability` · Decision: `adopt`
- What it is: "one of the best", "is the only", "was the first".
- Parseable signal: Superlative/definitive construction.
- Detection recipe: Presence detector (P4). Note our published lane flags some of these as invented certainty — keep axes separate.
- Probe: `It was the first such device.`
- False-positive risk: Puffery (W01) overlaps.

### L_language

#### L01 — High density of "AI vocabulary" words

- Source: `Wikipedia:Signs of AI writing / WP:AIVOCAB / WP:AIWORDS / WP:AILEXICON` (`WP:AIVOCAB`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Cluster of words statistically overused by LLMs; era-specific.
- Parseable signal: Multiple marked lexical items co-occurring in one edit.
- Detection recipe: Cluster gate (P1) per sentence; tag era (P6). Wikipedia: one or two is coincidence, "lots of them, lots of times" is the tell.
- Probe: `Additionally, the intricate tapestry underscores a pivotal and vibrant landscape.`
- False-positive risk: Human writers use these words; LLMs trained on human text. Wikipedia says the list is outdated as of Aug 2026.

#### L02 — Avoidance of basic copulatives

- Source: `Wikipedia:Signs of AI writing / WP:AINOCOPULA / WP:AIREPRESENTS` (`WP:AINOCOPULA`)
- Axis: `authorship_triage` · Decision: `propose`
- What it is: Replacing "is/are/has" with "serves as/stands as/boasts/features".
- Parseable signal: Copula absent where a copular predicate is expected; a substitute verb present.
- Detection recipe: Structural: detect a subject + non-copular verb + predicate nominative where BE would be grammatical. Do not enumerate the substitute verbs.
- Probe: `Gallery 825 serves as the exhibition space.`
- False-positive risk: Legitimate stylistic variation; Wikipedia notes lead paragraphs skew the data.

#### L03 — Negative parallelism: "not just X, but also Y"

- Source: `Wikipedia:Signs of AI writing / WP:AIPARALLEL` (`WP:AIPARALLEL`)
- Axis: `content_framing` · Decision: `adopt`
- What it is: Contrast frame that reads as correcting a misconception.
- Parseable signal: Correlative negation + additive coordination.
- Detection recipe: Grammar: detect "not [only/just] X, but [also] Y" coordination with two same-type constituents. One pattern catches all surface variants.
- Probe: `It is not just a tool, but also a framework for thinking.`
- False-positive risk: Common in human copywriting and legitimate contrasts.

#### L04 — Negative parallelism: "not X, but Y"

- Source: `Wikipedia:Signs of AI writing / WP:AIPARALLEL` (`WP:AIPARALLEL`)
- Axis: `content_framing` · Decision: `adopt`
- What it is: Same contrast frame without "just".
- Parseable signal: Negation + adversative coordination.
- Detection recipe: Grammar: X coordinated with Y under negation + but.
- Probe: `A flag is about the words, not a verdict about the writer.`
- False-positive risk: Legitimate clarifications.

#### L05 — Negative parallelism: "Y rather than X"

- Source: `Wikipedia:Signs of AI writing / WP:AIPARALLEL` (`WP:AIPARALLEL`)
- Axis: `content_framing` · Decision: `adopt`
- What it is: Preference/contrast frame.
- Parseable signal: Adversative preposition replacing a direct statement.
- Detection recipe: Grammar: rather-than coordination.
- Probe: `It should be presented as an estimate rather than a guarantee.`
- False-positive risk: Legitimate distinctions.

#### L06 — Leads treating list titles or broad titles as proper nouns

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS section` (`WP:AISIGNS section`)
- Axis: `authorship_triage` · Decision: `out_of_scope`
- What it is: "Refers to" used as though the article were about a term.
- Parseable signal: Lead sentence with "refers to" instead of a copula.
- Detection recipe: Position-based (P2): lead sentence + metalinguistic verb.
- Probe: `The term refers to a class of methods.`
- False-positive risk: Correct for articles genuinely about terms.

#### L07 — Rule of three

- Source: `Wikipedia:Signs of AI writing / WP:RO3` (`WP:RO3`)
- Axis: `content_framing` · Decision: `adopt`
- What it is: Triads of adjectives, nouns or short phrases used as stylistic flourish.
- Parseable signal: Three coordinated constituents of the same POS in one clause.
- Detection recipe: Grammar: detect comma + comma + conjunction with three same-type constituents. Wikipedia notes it is stronger in contexts where flourish is unlikely (edit summaries).
- Probe: `It is not a verdict about the writer, the truth, or the result.`
- False-positive risk: Extremely common in human writing; weak alone.

#### L08 — Overuse of em dashes

- Source: `Wikipedia:Signs of AI writing / WP:AIDASH` (`WP:AIDASH`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Spaced em dashes in places a comma or colon would do.
- Parseable signal: Em dash surrounded by spaces.
- Detection recipe: Position + punctuation density per sentence (P1/P2). Wikipedia dates this 2022–Sept 2026 as a historical indicator.
- Probe: `The tool — which is offline — asks questions.`
- False-positive risk: Legitimate typography; dated.

#### L09 — Lexical diversity / elegant variation

- Source: `Wikipedia:Signs of AI writing / WP:AIELEVAR` (`WP:AIELEVAR`)
- Axis: `authorship_triage` · Decision: `out_of_scope`
- What it is: Avoiding repetition by swapping synonyms unnaturally.
- Parseable signal: Multiple near-synonyms referring to the same entity.
- Detection recipe: Requires coreference; Wikipedia lists it under historical indicators. Drop or declare abstention.
- Probe: `The author, the writer, and the scribe all describe the same person.`
- False-positive risk: Legitimate style.

#### PL10 — Model-specific idiosyncrasies

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Differences between LLMs"` (`WP:AISIGNS "Differences between LLMs"`)
- Axis: `authorship_triage` · Decision: `negative_control`
- What it is: Grok overuses "causal/empirical/correlate"; other models differ.
- Parseable signal: Model-shaped lexical clusters.
- Detection recipe: Era/model tagged (P6); not transferable across models.
- Probe: `The empirical correlate underscores a causal pattern.`
- False-positive risk: Model changes invalidate the list.

### R_references

#### R01 — Broken / dead-on-arrival external links

- Source: `Wikipedia:Signs of AI writing / WP:AIFICTREF` (`WP:AIFICTREF`)
- Axis: `claim_support` · Decision: `out_of_scope`
- What it is: Several citations with URLs that never existed.
- Parseable signal: URL in citation.
- Detection recipe: Requires HTTP resolution (P8). Wikipedia: consult Wayback, do not take one example as definitive. Offline app → abstention.
- Probe: `https://nonexistent-journal.example/article`
- False-positive risk: Geoblocks, link rot, typos.

#### R02 — Invalid DOI / ISBN checksums

- Source: `Wikipedia:Signs of AI writing / WP:AIFICTREF` (`WP:AIFICTREF`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Unresolvable DOI or ISBN with invalid checksum.
- Parseable signal: Identifier token.
- Detection recipe: Checksum computation is deterministic and offline; DOI resolution is not.
- Probe: `ISBN 9999999999999`
- False-positive risk: Publisher errors.

#### R03 — DOIs pointing to unrelated articles

- Source: `Wikipedia:Signs of AI writing / WP:AIFICTREF` (`WP:AIFICTREF`)
- Axis: `claim_support` · Decision: `out_of_scope`
- What it is: Valid-looking DOI assigned to a different paper.
- Parseable signal: DOI + surrounding claim topic.
- Detection recipe: Requires external metadata (P8) → abstention.
- Probe: `doi:10.xxxx/beetle in a computer-science article`
- False-positive risk: Cross-discipline references.

#### R04 — Book citations without page numbers or URLs

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Citations"` (`WP:AISIGNS "Citations"`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Book citation with no locator.
- Parseable signal: Citation structure.
- Detection recipe: Structural: book citation node with missing page/url field.
- Probe: `Smith, J. (2020). A Book.`
- False-positive risk: Some books need no locator.

#### R05 — Incorrect or unconventional reference use

- Source: `Wikipedia:Signs of AI writing / WP:AICITESTYLE` (`WP:AICITESTYLE`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Ref tags placed oddly, or reused incorrectly.
- Parseable signal: Reference markup.
- Detection recipe: Structural parse of ref placement (P7).
- Probe: `<ref name="x"/> with no definition`
- False-positive risk: Valid shorthand.

#### R06 — utm_source parameters

- Source: `Wikipedia:Signs of AI writing / WP:UTMSOURCE` (`WP:UTMSOURCE`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Tracking parameters in citation URLs.
- Parseable signal: utm_* query key.
- Detection recipe: Literal query-parameter scan (P7).
- Probe: `https://example.com/?utm_source=chatgpt`
- False-positive risk: Legitimate campaign links.

#### R07 — Links to searches

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Links to searches"` (`WP:AISIGNS "Links to searches"`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: A search-results URL presented as a source.
- Parseable signal: Search-engine query URL.
- Detection recipe: URL host + path pattern.
- Probe: `https://www.google.com/search?q=...`
- False-positive risk: Legitimate search links.

#### R08 — Named references declared but unused

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Citations"` (`WP:AISIGNS "Citations"`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: A named ref defined in the references section but never cited in the body.
- Parseable signal: Ref definition with zero inbound uses.
- Detection recipe: Structural: count definition vs use (P7).
- Probe: `<ref name="unused">…</ref>`
- False-positive risk: Ref used in a transcluded template.

#### R09 — Outdated access-date parameters

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Outdated access-date"` (`WP:AISIGNS "Outdated access-date"`)
- Axis: `claim_support` · Decision: `propose`
- What it is: access-date far from publication or in the future.
- Parseable signal: Date field.
- Detection recipe: Date comparison; deterministic.
- Probe: `access-date=2020-01-01 on a 2025 source`
- False-positive risk: Legitimate archival access.

#### R10 — Overemphasis on presence/reliability of citations

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Edit summaries"` (`WP:AISIGNS "Edit summaries"`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Edit summary boasting "added verified sources".
- Parseable signal: Reporting verb + "sources/references".
- Detection recipe: Position (P2): edit-summary field only.
- Probe: `Added sourced information with independent secondary sources.`
- False-positive risk: Accurate summaries.

### S_site_audit

#### S01 — Site self-audit: Audit-report framing

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: The page is structured as a judge's audit, not a reader's landing page.
- Parseable signal: Six sections about the tool; none about the reader.
- Detection recipe: P12: classify each H2 by subject; flag if ≥3 are tool-internal and 0 are reader-problem.
- Probe: `What it finds / What it does not do / Why a saved file helps / What we know, and what we do not`
- False-positive risk: Some technical documentation is legitimately internal.

#### S02 — Site self-audit: No worked example

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: Abstract category cards but no real bad sentence → flag → question → improved sentence.
- Parseable signal: Absence of a before/after pair.
- Detection recipe: Structural: count sequences of (input sentence, flagged span, question, revised sentence). Missing → finding.
- Probe: `Six category cards with tiny code snippets.`
- False-positive risk: A short landing page may not need one.

#### S03 — Site self-audit: Unsupported capability claim about itself

- Source: `Site self-audit 2026-12-04`
- Axis: `self_reference` · Decision: `adopt`
- What it is: Hero promises a capability the product does not deliver.
- Parseable signal: Capability verb + unbounded object.
- Detection recipe: P11: compare capability claim against a measured behaviour probe. Our measured 3/8 contradicts "points to words that promise something".
- Probe: `points to words that promise something the page does not back up`
- False-positive risk: Genuine capability claims are fine.

#### S04 — Site self-audit: Headline stat hides its population

- Source: `Site self-audit 2026-12-04`
- Axis: `self_reference` · Decision: `adopt`
- What it is: "6 of 6" presented as coverage; measured 3/8 on natural sentences.
- Parseable signal: Numeral in a stat element with no adjacent population/denominator.
- Detection recipe: Structural: stat element + check for adjacent population phrase + compare against a declared probe set.
- Probe: `6 of 6 test sentences with a bare number were flagged`
- False-positive risk: Legitimate if population is stated.

#### S05 — Site self-audit: Disclaimer density / negation-heavy copy

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: Most sentences describe what the tool does not do.
- Parseable signal: Negated clauses / total clauses above a predeclared threshold.
- Detection recipe: Per-unit normalisation (P1/P4): ratio per sentence, not token density. Threshold declared before the run.
- Probe: `It never says… and never says… / What it does not do / Not covered ×3`
- False-positive risk: Honest disclaimers are necessary for a prototype.

#### S06 — Site self-audit: Negative parallelism + rule of three in own prose

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: The anti-slop page uses Wikipedia's documented tells.
- Parseable signal: L03/L04/L07 patterns in the site body.
- Detection recipe: Apply L03/L04/L07 detectors to the site's own text (self-audit).
- Probe: `It is not a verdict about the writer, the truth, or the result.`
- False-positive risk: Legitimate clarification.

#### S07 — Site self-audit: "0 findings" reported as clean copy

- Source: `Site self-audit 2026-12-04`
- Axis: `structural_gap` · Decision: `adopt`
- What it is: Detector silence was used as evidence of quality.
- Parseable signal: A claim derived from the absence of detector output.
- Detection recipe: P10: never infer quality from detector silence. Require a separate framing/presence inventory.
- Probe: `Nothing flagged. No unsupported claim shapes found.`
- False-positive risk: Silence can be correct.

#### S08 — Site self-audit: Implementation internals in public copy

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: "Why a saved file helps", graph, records, example runs.
- Parseable signal: Proper nouns of internal components in public headings/body.
- Detection recipe: P12: heading/body inventory for internal system names.
- Probe: `Why a saved file helps`
- False-positive risk: Technical audiences may want it.

#### S09 — Site self-audit: No way to use the product from the page

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: "Run it" requires a checkout and CLI; no interaction on the page.
- Parseable signal: Absence of an input/output affordance.
- Detection recipe: Structural: presence of a text input + submit control. Missing → finding.
- Probe: `python3 diagnose.py --mode published --text "..."`
- False-positive risk: A docs page need not have one.

#### S10 — Site self-audit: Self-reference instead of reader-reference

- Source: `Site self-audit 2026-12-04`
- Axis: `content_framing` · Decision: `adopt`
- What it is: The page describes the tool, not the reader's text.
- Parseable signal: Ratio of tool-subject to reader-subject sentences.
- Detection recipe: Pronoun/subject classification per sentence; per-unit (P1).
- Probe: `The check reads a page … The tool reads that file …`
- False-positive risk: About pages are legitimately self-referential.

### W_content

#### W01 — Undue emphasis on significance, legacy and broader trends

- Source: `Wikipedia:Signs of AI writing / WP:AILEGACY / WP:AITREND` (`WP:AILEGACY`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Statements that puff up a subject by claiming it represents or contributes to a broader topic.
- Parseable signal: Clause linking subject to significance/legacy with no specific evidence.
- Detection recipe: Structural: subject + copula/substitute verb + significance noun phrase + optional "broader" modifier. Detect the predicate class, not the literal adjectives.
- Probe: `The institute was established in 1989, marking a pivotal moment in the evolution of regional statistics.`
- False-positive risk: Genuine historical significance is a legitimate claim.

#### W02 — Claims a topic has shaped discussions about related topics

- Source: `Wikipedia:Signs of AI writing / WP:ITSHAPESDISCUSSIONS` (`WP:ITSHAPESDISCUSSIONS`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Vague claim that a topic influenced debate without naming the debate or a source.
- Parseable signal: Verb "shaped/has shaped" + "conversations/discussions/debate about" + related topic.
- Detection recipe: Structural: reporting verb with discourse noun as object and no attributed source in the clause.
- Probe: `The case has shaped discussions about privacy law.`
- False-positive risk: Real, sourced intellectual-history claims.

#### W03 — Undue emphasis on notability, attribution and media coverage

- Source: `Wikipedia:Signs of AI writing / WP:OVERATTRIBUTION / WP:AIATTR` (`WP:OVERATTRIBUTION`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Padding a biography with lists of outlets that covered the subject.
- Parseable signal: Plural media-outlet nouns + "cited/featured/profiled in", often in a dedicated paragraph.
- Detection recipe: Structural: coordinated NP list of outlet classes with a passive reporting verb and no specific article.
- Probe: `The work has been featured in independent coverage, national media outlets and trade publications.`
- False-positive risk: Legitimate notability sections on real biographies.

#### W04 — Identification by primary or tertiary sources

- Source: `Wikipedia:Signs of AI writing / WP:AIDENTIFY` (`WP:AIDENTIFY`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Claims sourced to databases, records or professional profiles rather than independent secondary sources.
- Parseable signal: "Databases/records/listings identify X as…", "his professional profile lists".
- Detection recipe: Structural: source-class NP as subject of an identification verb; flag source class, not the noun list.
- Probe: `Records identify the subject as the founder of the company.`
- False-positive risk: Primary sources are appropriate for some verifiable facts.

#### W05 — Undue emphasis on online presence

- Source: `Wikipedia:Signs of AI writing / WP:AIASSOCIATION (section)` (`WP:AIASSOCIATION (section)`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Asserting an "active digital presence" or "social media presence" instead of verifiable facts.
- Parseable signal: Presence noun + vague positive modifier.
- Detection recipe: Structural: existence predicate over an abstract presence noun with no measurable referent.
- Probe: `The organisation maintains an active digital presence.`
- False-positive risk: Legitimate for articles about online communities.

#### W06 — Superficial analyses

- Source: `Wikipedia:Signs of AI writing / WP:SUPERFICIAL` (`WP:SUPERFICIAL`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Trailing "-ing" participle clauses that add unattributed commentary about significance or impact.
- Parseable signal: Sentence-final present-participle clause with no finite verb and no attribution.
- Detection recipe: POS/grammar: detect VBG clause attached after a comma or at sentence end, with no finite verb inside the clause and no reporting verb. This is the grammar-derived replacement for the word list "highlighting/underscoring/fostering".
- Probe: `The census recorded 56,998 inhabitants, creating a lively community within its borders.`
- False-positive risk: Legitimate participial clauses describing a real consequence.

#### W07 — Vague expression of connection or association

- Source: `Wikipedia:Signs of AI writing / WP:AICONNECT / WP:AIASSOCIATION` (`WP:AICONNECT`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Alluding to a relationship instead of stating it ("associated with" rather than "was CEO of").
- Parseable signal: Passive/oblique association verb between two named entities.
- Detection recipe: Structural: entity + be/get + associated/connected/related + entity, where a specific relation verb is available but absent. Compare against a relation whitelist of explicit verbs.
- Probe: `In 2017 John Doe was associated with leadership of ExampleCorp.`
- False-positive risk: Genuine loose associations are sometimes correct.

#### W08 — Vague attributions and overgeneralization of opinions

- Source: `Wikipedia:Signs of AI writing / WP:AIWEASEL` (`WP:AIWEASEL`)
- Axis: `claim_support` · Decision: `adopt`
- What it is: Attributing a claim to an unnamed authority ("Experts argue", "Industry reports") or exaggerating source count.
- Parseable signal: Indefinite plural human/authority subject + reporting verb + proposition; or "several sources" with few citations.
- Detection recipe: Structural: indefinite plural NP as subject of a reporting/assertion verb, with citation count below the claimed breadth. Detect the subject class, not the phrases.
- Probe: `Experts argue the approach improves retention.`
- False-positive risk: Legitimate summaries of genuinely widespread consensus.

#### W09 — Outline-like conclusions about challenges and future prospects

- Source: `Wikipedia:Signs of AI writing / WP:FACESCHALLENGES` (`WP:FACESCHALLENGES`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Rigid "Despite its…, X faces challenges…" / "Future Outlook" formula at article end.
- Parseable signal: Concessive opener + challenges noun + vaguely positive closing section.
- Detection recipe: Structural: document-final section heading from a closed set plus a concessive clause in its first sentence. Wikipedia notes: "This sign is about the rigid formula, not simply the mention of challenges".
- Probe: `Despite its success, the programme faces several challenges and future prospects remain promising.`
- False-positive risk: Real challenges sections are valid.

#### W10 — "Awards and recognition" section

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS section` (`WP:AISIGNS section`)
- Axis: `claim_support` · Decision: `propose`
- What it is: A formulaic awards section inserted regardless of whether the subject has notable awards.
- Parseable signal: Heading + list of awards with little prose.
- Detection recipe: Structural: heading match + list density; compare claimed awards against citations present.
- Probe: `== Awards and recognition ==`
- False-positive risk: Many real articles legitimately list awards.

#### W11 — Canned emphasis on notability/attribution/media coverage (2025–2026)

- Source: `Wikipedia:Signs of AI writing / WP:AIVOCAB era note` (`WP:AIVOCAB era note`)
- Axis: `claim_support` · Decision: `propose`
- What it is: Newer models repeat notability/emphasis patterns instead of the older "delve/tapestry" vocabulary.
- Parseable signal: Cluster of emphasis verbs in one paragraph.
- Detection recipe: Cluster gate (P1) over emphasis predicates per paragraph; era-tagged (P6).
- Probe: `The report emphasises the significance, highlighting its enduring relevance.`
- False-positive risk: Legitimate emphasis.

#### W12 — Biases in content

- Source: `Wikipedia:Signs of AI writing / WP:AIBIAS / WP:LLMBIAS` (`WP:AIBIAS`)
- Axis: `claim_support` · Decision: `out_of_scope`
- What it is: Systematic skew in which facts get selected or how subjects are framed.
- Parseable signal: Distributional, not a single span.
- Detection recipe: Corpus-level: requires a comparison set. Abstain per document (P9/P10).
- Probe: `Selection skew across a set of biographies.`
- False-positive risk: Cannot be determined from one text.

### X_negative_controls

#### X01 — Perfect grammar

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Human skilled writers exist.
- Parseable signal: Grammaticality.
- Detection recipe: Never score (P5).
- Probe: `A flawlessly edited paragraph.`
- False-positive risk: Would punish competent writers.

#### X02 — Mixed casual/formal register

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Technical people, youth, playfulness, neurodivergence, multiple editors.
- Parseable signal: Register shifts.
- Detection recipe: Never score (P5).
- Probe: `The API is, like, super janky.`
- False-positive risk: High false-positive risk.

#### X03 — "Bland" or "robotic" prose

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Subjective judgement.
- Parseable signal: Tone.
- Detection recipe: Never score (P5).
- Probe: `Flat descriptive prose.`
- False-positive risk: Subjective.

#### X04 — "Fancy"/academic/formal prose

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Only specific words are overused, not all formal prose.
- Parseable signal: Latinate vocabulary.
- Detection recipe: Never score (P5).
- Probe: `The methodology facilitates utilisation.`
- False-positive risk: Wikipedia explicitly says the correlation does not extend.

#### X05 — Transition words in isolation

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: "Additionally" alone is accepted by style guides.
- Parseable signal: Sentence-initial transition.
- Detection recipe: Never score alone (P5); Wikipedia says only a few are overused and in clusters.
- Probe: `Additionally, the results were recorded.`
- False-positive risk: Common in human essays.

#### X06 — Unsourced content

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: 570,000+ Wikipedia articles predate LLMs; modern LLMs often include citations.
- Parseable signal: Missing citations.
- Detection recipe: Never score as an AI sign (P5). Note: still a claim-support problem, different axis.
- Probe: `A paragraph with no citation.`
- False-positive risk: Would conflate constructs.

#### X07 — Bizarre wikitext

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Browser extensions and VisualEditor cause it.
- Parseable signal: Markup artifacts.
- Detection recipe: Never score (P5).
- Probe: `Misplaced italic markup.`
- False-positive risk: Wrong attribution.

#### X08 — Perfect grammar / correct wikitext as "AI proof"

- Source: `Wikipedia:Signs of AI writing / WP:AISIGNS "Ineffective indicators"` (`Ineffective indicators`)
- Axis: `negative_control` · Decision: `negative_control`
- What it is: Competence is normal.
- Parseable signal: Well-formedness.
- Detection recipe: Never score (P5).
- Probe: `Valid complex template.`
- False-positive risk: Punishes competence.

## What this registry is NOT

- Not a detector, not an accuracy claim, not a validated corpus. Accuracy stays `null / untested`.
- The `authorship_triage` and `negative_control` records are deliberately **not** constructs of this app. Adopting them as features would conflate the axes.
- `process_provenance` and citation-resolution records need evidence outside the text: declare abstention, never score zero.
- Wikipedia's own caveats apply: descriptive, not prescriptive; "potential signs of a problem, not the problem itself"; G15 says stylistic signs are not sufficient.
- No code, graph, site or deploy was changed to produce this registry.
