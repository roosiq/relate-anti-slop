#!/usr/bin/env python3
"""Build research/pattern-registry.json and .md.

One record per isolated, individually detectable pattern. Sources are the
Wikipedia primary pages fetched 2026-12-04 (wikitext cached in /tmp), the site
self-audit, and measured app gaps. Reproducible: re-run to regenerate both
artifacts. No implementation is emitted.
"""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parent
WIKI = 'https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing'
GUIDE = 'https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup/Guide_and_resources'
SITE = 'https://citation-needed.r-k-cook.workers.dev/'

AXES = {
    'claim_support': 'Does the copy back up what it asserts? (our published lane, C9)',
    'readability': 'Is the writing easy to follow? (our style lane, C10)',
    'draft_obligations': 'What must the reader supply? (our ambiguity lane)',
    'content_framing': 'Is the page about the reader or about the tool?',
    'self_reference': 'Claims the tool makes about itself',
    'structural_gap': 'A missing capability or inconsistency in the app',
    'authorship_triage': 'Wikipedia-style LLM-likeness cues — NOT a construct of this app',
    'process_provenance': 'Needs evidence outside the text — explicit abstention',
    'negative_control': 'Wikipedia says this is ineffective; never score it',
}

STRATEGIES = [
    {'id': 'P1', 'name': 'Co-occurrence / density, not single words',
     'from': 'WP:AISIGNS "High density of AI vocabulary"',
     'recipe': 'One cue is coincidence. Score clusters per structural unit (per sentence/clause, not per token). Wikipedia: "where there is one, there are likely others".',
     'inspiration': 'Our lanes fire one finding per regex hit. A cluster gate over sentences is the missing layer.'},
    {'id': 'P2', 'name': 'Position in the sentence or document',
     'from': 'WP:AISIGNS (sentence-initial "Additionally", trailing -ing clauses, lead sentences, section titles)',
     'recipe': 'Attach an offset and a position role (sentence-initial / clause-final / heading / lead). The same word in a different position is a different signal.',
     'inspiration': 'Fixes the measured A01 gap: our figure rule only fires at sentence start.'},
    {'id': 'P3', 'name': 'Grammar-derived, not word-list',
     'from': 'deterministic-text-extraction skill; Wikipedia "Signs of human writing / Syntax"',
     'recipe': 'Detect POS/dependency shapes: sentence-final present-participle clause with no finite verb; coordinated triple of same POS; copula absent where a copular predicate is expected. One tag pattern must catch several surface realisations.',
     'inspiration': 'Avoids laundering a "bad words" table into a detector.'},
    {'id': 'P4', 'name': 'Presence detectors paired with absence detectors',
     'from': 'WP:HUMANSIGNS (simple is/has, plain verbs, qualifiers, superlatives)',
     'recipe': 'When measuring emptiness, also count concrete nouns, proper nouns, resolved dates, explicit actors and numerals. Keep them on a separate axis.',
     'inspiration': 'Our lanes are almost purely absence/flag detectors.'},
    {'id': 'P5', 'name': 'Named negative controls',
     'from': 'WP:AISIGNS "Ineffective indicators"',
     'recipe': 'Maintain an explicit rejected-pattern list (perfect grammar, mixed register, formal prose, isolated transitions, unsourced content). Never let them enter an aggregate.',
     'inspiration': 'Wikipedia AI-vocabulary terms belong here for our app, not in a lexicon.'},
    {'id': 'P6', 'name': 'Era drift / dated clusters',
     'from': 'WP:AISIGNS model-era breakdown (GPT-4 → GPT-6)',
     'recipe': 'Tag each cue set with an observed date window; treat it as time-bounded evidence, not a permanent rule. Wikipedia warns much of the list is outdated as of Aug 2026.',
     'inspiration': 'Any rule we adopt needs a date and a review condition.'},
    {'id': 'P7', 'name': 'Structural / markup irregularities',
     'from': 'WP:AISIGNS "Markup irregularities", G15 technical indicators',
     'recipe': 'Parse the document structure: heading levels, code fences, unused named references, placeholder tokens, utm parameters, oaicite/turn0search0 artifacts.',
     'inspiration': 'Objective signs G15 accepts; no style judgement needed.'},
    {'id': 'P8', 'name': 'Citation validation (external evidence)',
     'from': 'WP:AISIGNS "Citations"; G15 "non-existent or nonsensical references"',
     'recipe': 'Resolve URLs, DOIs, ISBN checksums. Requires network/authority outside the text.',
     'inspiration': 'Our app is offline: declare this an abstention, never a zero.'},
    {'id': 'P9', 'name': 'Process / provenance evidence',
     'from': 'WP:HUMANSIGNS (pre-2022-11-30 text, ability to explain editorial choices)',
     'recipe': 'Needs revision history or a person. Not recoverable from text.',
     'inspiration': 'Explicit abstention node, not a scored feature.'},
    {'id': 'P10', 'name': 'Descriptive, not prescriptive; ask, do not accuse',
     'from': 'WP:AISIGNS lead + caveats; cleanup guide "be vague about how it was determined" (WP:BEANS)',
     'recipe': 'Emit spans and questions, not verdicts. Never reveal the detection recipe to a subject. Never treat the sign as the problem itself.',
     'inspiration': 'Matches our "ask, never invent" rule; argues against a score output.'},
    {'id': 'P11', 'name': 'Cross-unit comparison (before / after, lane vs lane)',
     'from': 'Our measured app gaps A02/A05; intervention-delta design',
     'recipe': 'Re-run all deterministic parses on both artifacts; require the targeted finding gone and no other axis worse.',
     'inspiration': 'The proposed Fix Resolution gate from research/content-fix-architecture.md.'},
    {'id': 'P12', 'name': 'Document-level framing inventory',
     'from': 'Site self-audit S01/S08/S10',
     'recipe': 'Inventory section headings and classify each by subject (reader / tool internals / limits / sources). Count, do not score sentiment.',
     'inspiration': 'Detects an audit report wearing a landing page\'s clothes.'},
]

P = []
def rec(id, group, name, source, axis, definition, signal, detection, probe,
        fp_risk, in_scope, example=None, example_source=None, shortcut=None, notes=''):
    P.append({
        'id': id, 'group': group, 'name': name, 'source': source,
        'source_url': (WIKI + ('#' + shortcut.replace('WP:', '').replace('_', ' ') if shortcut else '')) if source.startswith('Wikipedia') else (SITE if source.startswith('Site') else 'local'),
        'shortcut': shortcut, 'axis': axis, 'definition': definition,
        'surface_signal': signal, 'detection_recipe': detection,
        'probe': probe, 'probe_kind': 'constructed',
        'example': example, 'example_source': example_source,
        'false_positive_risk': fp_risk, 'in_scope': in_scope, 'notes': notes,
    })

# ---- W: Wikipedia content patterns (every Content section) ----
W = [
 ('W01','Undue emphasis on significance, legacy and broader trends','WP:AILEGACY / WP:AITREND',
  'Statements that puff up a subject by claiming it represents or contributes to a broader topic.',
  'Clause linking subject to significance/legacy with no specific evidence.',
  'Structural: subject + copula/substitute verb + significance noun phrase + optional "broader" modifier. Detect the predicate class, not the literal adjectives.',
  'The institute was established in 1989, marking a pivotal moment in the evolution of regional statistics.',
  'Genuine historical significance is a legitimate claim.',
  'propose'),
 ('W02','Claims a topic has shaped discussions about related topics','WP:ITSHAPESDISCUSSIONS',
  'Vague claim that a topic influenced debate without naming the debate or a source.',
  'Verb "shaped/has shaped" + "conversations/discussions/debate about" + related topic.',
  'Structural: reporting verb with discourse noun as object and no attributed source in the clause.',
  'The case has shaped discussions about privacy law.',
  'Real, sourced intellectual-history claims.',
  'propose'),
 ('W03','Undue emphasis on notability, attribution and media coverage','WP:OVERATTRIBUTION / WP:AIATTR',
  'Padding a biography with lists of outlets that covered the subject.',
  'Plural media-outlet nouns + "cited/featured/profiled in", often in a dedicated paragraph.',
  'Structural: coordinated NP list of outlet classes with a passive reporting verb and no specific article.',
  'The work has been featured in independent coverage, national media outlets and trade publications.',
  'Legitimate notability sections on real biographies.',
  'propose'),
 ('W04','Identification by primary or tertiary sources','WP:AIDENTIFY',
  'Claims sourced to databases, records or professional profiles rather than independent secondary sources.',
  '"Databases/records/listings identify X as…", "his professional profile lists".',
  'Structural: source-class NP as subject of an identification verb; flag source class, not the noun list.',
  'Records identify the subject as the founder of the company.',
  'Primary sources are appropriate for some verifiable facts.',
  'propose'),
 ('W05','Undue emphasis on online presence','WP:AIASSOCIATION (section)',
  'Asserting an "active digital presence" or "social media presence" instead of verifiable facts.',
  'Presence noun + vague positive modifier.',
  'Structural: existence predicate over an abstract presence noun with no measurable referent.',
  'The organisation maintains an active digital presence.',
  'Legitimate for articles about online communities.',
  'propose'),
 ('W06','Superficial analyses','WP:SUPERFICIAL',
  'Trailing "-ing" participle clauses that add unattributed commentary about significance or impact.',
  'Sentence-final present-participle clause with no finite verb and no attribution.',
  'POS/grammar: detect VBG clause attached after a comma or at sentence end, with no finite verb inside the clause and no reporting verb. This is the grammar-derived replacement for the word list "highlighting/underscoring/fostering".',
  'The census recorded 56,998 inhabitants, creating a lively community within its borders.',
  'Legitimate participial clauses describing a real consequence.',
  'adopt'),
 ('W07','Vague expression of connection or association','WP:AICONNECT / WP:AIASSOCIATION',
  'Alluding to a relationship instead of stating it ("associated with" rather than "was CEO of").',
  'Passive/oblique association verb between two named entities.',
  'Structural: entity + be/get + associated/connected/related + entity, where a specific relation verb is available but absent. Compare against a relation whitelist of explicit verbs.',
  'In 2017 John Doe was associated with leadership of ExampleCorp.',
  'Genuine loose associations are sometimes correct.',
  'adopt'),
 ('W08','Vague attributions and overgeneralization of opinions','WP:AIWEASEL',
  'Attributing a claim to an unnamed authority ("Experts argue", "Industry reports") or exaggerating source count.',
  'Indefinite plural human/authority subject + reporting verb + proposition; or "several sources" with few citations.',
  'Structural: indefinite plural NP as subject of a reporting/assertion verb, with citation count below the claimed breadth. Detect the subject class, not the phrases.',
  'Experts argue the approach improves retention.',
  'Legitimate summaries of genuinely widespread consensus.',
  'adopt'),
 ('W09','Outline-like conclusions about challenges and future prospects','WP:FACESCHALLENGES',
  'Rigid "Despite its…, X faces challenges…" / "Future Outlook" formula at article end.',
  'Concessive opener + challenges noun + vaguely positive closing section.',
  'Structural: document-final section heading from a closed set plus a concessive clause in its first sentence. Wikipedia notes: "This sign is about the rigid formula, not simply the mention of challenges".',
  'Despite its success, the programme faces several challenges and future prospects remain promising.',
  'Real challenges sections are valid.',
  'propose'),
 ('W10','"Awards and recognition" section','WP:AISIGNS section',
  'A formulaic awards section inserted regardless of whether the subject has notable awards.',
  'Heading + list of awards with little prose.',
  'Structural: heading match + list density; compare claimed awards against citations present.',
  '== Awards and recognition ==',
  'Many real articles legitimately list awards.',
  'propose'),
 ('W11','Canned emphasis on notability/attribution/media coverage (2025–2026)','WP:AIVOCAB era note',
  'Newer models repeat notability/emphasis patterns instead of the older "delve/tapestry" vocabulary.',
  'Cluster of emphasis verbs in one paragraph.',
  'Cluster gate (P1) over emphasis predicates per paragraph; era-tagged (P6).',
  'The report emphasises the significance, highlighting its enduring relevance.',
  'Legitimate emphasis.',
  'propose'),
 ('W12','Biases in content','WP:AIBIAS / WP:LLMBIAS',
  'Systematic skew in which facts get selected or how subjects are framed.',
  'Distributional, not a single span.',
  'Corpus-level: requires a comparison set. Abstain per document (P9/P10).',
  'Selection skew across a set of biographies.',
  'Cannot be determined from one text.',
  'out_of_scope'),
]
for i,(id,name,sc,df,sg,dt,pr,fp,ins) in enumerate(W):
    rec(id,'W_content',name,'Wikipedia:Signs of AI writing / '+sc,'claim_support',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS section '+sc,shortcut=sc.split(' / ')[0])

# ---- L: language and grammar ----
L = [
 ('L01','High density of "AI vocabulary" words','WP:AIVOCAB / WP:AIWORDS / WP:AILEXICON',
  'authorship_triage','Cluster of words statistically overused by LLMs; era-specific.',
  'Multiple marked lexical items co-occurring in one edit.',
  'Cluster gate (P1) per sentence; tag era (P6). Wikipedia: one or two is coincidence, "lots of them, lots of times" is the tell.',
  'Additionally, the intricate tapestry underscores a pivotal and vibrant landscape.',
  'Human writers use these words; LLMs trained on human text. Wikipedia says the list is outdated as of Aug 2026.',
  'negative_control'),
 ('L02','Avoidance of basic copulatives','WP:AINOCOPULA / WP:AIREPRESENTS',
  'authorship_triage','Replacing "is/are/has" with "serves as/stands as/boasts/features".',
  'Copula absent where a copular predicate is expected; a substitute verb present.',
  'Structural: detect a subject + non-copular verb + predicate nominative where BE would be grammatical. Do not enumerate the substitute verbs.',
  'Gallery 825 serves as the exhibition space.',
  'Legitimate stylistic variation; Wikipedia notes lead paragraphs skew the data.',
  'propose'),
 ('L03','Negative parallelism: "not just X, but also Y"','WP:AIPARALLEL',
  'content_framing','Contrast frame that reads as correcting a misconception.',
  'Correlative negation + additive coordination.',
  'Grammar: detect "not [only/just] X, but [also] Y" coordination with two same-type constituents. One pattern catches all surface variants.',
  'It is not just a tool, but also a framework for thinking.',
  'Common in human copywriting and legitimate contrasts.',
  'adopt'),
 ('L04','Negative parallelism: "not X, but Y"','WP:AIPARALLEL',
  'content_framing','Same contrast frame without "just".',
  'Negation + adversative coordination.',
  'Grammar: X coordinated with Y under negation + but.',
  'A flag is about the words, not a verdict about the writer.',
  'Legitimate clarifications.',
  'adopt'),
 ('L05','Negative parallelism: "Y rather than X"','WP:AIPARALLEL',
  'content_framing','Preference/contrast frame.',
  'Adversative preposition replacing a direct statement.',
  'Grammar: rather-than coordination.',
  'It should be presented as an estimate rather than a guarantee.',
  'Legitimate distinctions.',
  'adopt'),
 ('L06','Leads treating list titles or broad titles as proper nouns','WP:AISIGNS section',
  'authorship_triage','"Refers to" used as though the article were about a term.',
  'Lead sentence with "refers to" instead of a copula.',
  'Position-based (P2): lead sentence + metalinguistic verb.',
  'The term refers to a class of methods.',
  'Correct for articles genuinely about terms.',
  'out_of_scope'),
 ('L07','Rule of three','WP:RO3',
  'content_framing','Triads of adjectives, nouns or short phrases used as stylistic flourish.',
  'Three coordinated constituents of the same POS in one clause.',
  'Grammar: detect comma + comma + conjunction with three same-type constituents. Wikipedia notes it is stronger in contexts where flourish is unlikely (edit summaries).',
  'It is not a verdict about the writer, the truth, or the result.',
  'Extremely common in human writing; weak alone.',
  'adopt'),
 ('L08','Overuse of em dashes','WP:AIDASH',
  'authorship_triage','Spaced em dashes in places a comma or colon would do.',
  'Em dash surrounded by spaces.',
  'Position + punctuation density per sentence (P1/P2). Wikipedia dates this 2022–Sept 2026 as a historical indicator.',
  'The tool — which is offline — asks questions.',
  'Legitimate typography; dated.',
  'negative_control'),
 ('L09','Lexical diversity / elegant variation','WP:AIELEVAR',
  'authorship_triage','Avoiding repetition by swapping synonyms unnaturally.',
  'Multiple near-synonyms referring to the same entity.',
  'Requires coreference; Wikipedia lists it under historical indicators. Drop or declare abstention.',
  'The author, the writer, and the scribe all describe the same person.',
  'Legitimate style.',
  'out_of_scope'),
 ('PL10','Model-specific idiosyncrasies','WP:AISIGNS "Differences between LLMs"',
  'authorship_triage','Grok overuses "causal/empirical/correlate"; other models differ.',
  'Model-shaped lexical clusters.',
  'Era/model tagged (P6); not transferable across models.',
  'The empirical correlate underscores a causal pattern.',
  'Model changes invalidate the list.',
  'negative_control'),
]
for id,name,sc,ax,df,sg,dt,pr,fp,ins in L:
    rec(id,'L_language',name,'Wikipedia:Signs of AI writing / '+sc,ax,df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut=sc.split(' / ')[0])

# ---- F: style / formatting ----
F = [
 ('F01','Title case in section headings','WP:AITITLECASE','Sentence-case headings replaced with title case.','Heading capitalisation pattern.','Structural: count words in heading with initial capitals beyond the first.','How To Use The Tool','Proper nouns, titles.','adopt'),
 ('F02','Overuse of boldface / asterisk misuse','WP:AIBOLD','Whole phrases bolded in prose; literal ** markers.','Inline emphasis density.','Structural: emphasis markup per sentence; detect stray asterisk tokens.','**Standard Rotary Saws**: Typically used for drywall.','Legitimate emphasis.','adopt'),
 ('F03','Inline-header vertical lists','WP:AIBOLD','Bullet lists where each item starts with a bold label.','List item = bold label + colon + text.','Structural: list ratio and per-item label pattern.','- **Construction and Renovation**: used for cutting.','Legitimate glossaries.','adopt'),
 ('F04','Incorrect heading levels','WP:AISIGNS "Style"','Level-1 heading containing the article title, or multiple level-1 headings.','Heading-level sequence.','Structural: heading-level histogram.','# Article Title inside the body','Some documents legitimately start at H1.','adopt'),
 ('F05','Emoji in headings or list entries','WP:AIEMOJI','Decorative emoji at the start of a heading/list item.','Unicode emoji at token position 0 of a heading.','Structural: position-based (P2).','## ✨ Getting started','Legitimate in some brand voices.','adopt'),
 ('F06','Curly quotation marks and apostrophes','WP:AICURLY','Smart quotes instead of straight ones.','Unicode quotation characters.','Character-class check.','“seamless” experience','Correct typography in many publications.','negative_control'),
 ('F07','Markdown / code fences','WP:AISIGNS "Markup irregularities"; G15 technical indicator','```wikitext fences, oaicite / turn0search0 / attributionIndex artifacts.','Fence tokens or model-specific citation keys.','Literal token scan of structural artifacts (P7). G15 accepts these as objective signs.','```wikitext\n...\n```','Rare false positives.','adopt'),
 ('F08','Bizarre wikitext','WP:AISIGNS "Ineffective indicators"','Random-seeming markup errors.','Misplaced tags.','Wikipedia says this is NOT an effective indicator (browser extensions / VisualEditor).','Catch-22 i\'\'s a satirical novel.','High false-positive rate.','negative_control'),
 ('F09','Correct wikitext','WP:AISIGNS "Ineffective indicators"','Well-formed complex markup.','Valid templates.','Wikipedia: "getting the formatting correct … is normal". Never score.','{{cite journal|...}}','Would punish competent humans.','negative_control'),
 ('F10','Markup irregularities (general)','WP:AISIGNS "Markup irregularities" / WP:AIMARKDOWN','Markdown fences, misplaced HTML, hallucinated templates, model-specific citation keys.','Structural artifact tokens.','P7: parse document structure for fence tokens, heading-level anomalies, undefined refs and oaicite/turn0search0/attributionIndex keys. G15 accepts the technical subset as objective signs.',
  '```wiki\n...\n``` plus <ref name="turn0search0"/>','Human editors also produce malformed markup.','adopt'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in F:
    rec(id,'F_style',name,'Wikipedia:Signs of AI writing / '+sc,'authorship_triage',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut=sc.split(' / ')[0].split(';')[0])

# ---- C: chatbot artifacts ----
C = [
 ('C01','Collaborative communication','WP:CERTAINLY / WP:COLLABCOMM','Chatbot correspondence pasted into article text ("I hope this helps", "Certainly!").','Second-person address or assistant closing phrase.','Structural: 2nd-person pronoun + offer/closing in non-dialogue prose; position (P2) in article body.','Here is a Wikipedia-style article on the subject. I hope this helps!','Legitimate in help pages.','adopt'),
 ('C02','Hedging disclaimers about source availability','WP:AIDISCLAIMER','"While specific details are limited…", "based on available information".','Epistemic hedge about sources at paragraph start.','Position (P2) + hedge clause; Wikipedia dates sub-variants by era (P6).','While specific details are scarce, based on available information the subject should be treated as notable.','Legitimate academic hedging.','adopt'),
 ('C03','Phrasal templates and placeholder text','WP:AIPLACEHOLDER','Unfilled template slots in prose.','Bracketed placeholder or "insert X here".','Structural token patterns: [Date], [Birth Date], URL placeholders. G15 accepts unfilled placeholders.','Smith was born on [Birth Date].','Human-made article templates also use placeholders (G15 footnote).','adopt'),
 ('C04','Date placeholders','WP:AIPLACEHOLDER','Literal date placeholders.','Bracketed date token.','Character pattern.','[Insert year]','Templates.','adopt'),
 ('C05','URL placeholders','WP:AIPLACEHOLDER','example.com / [URL] in citations.','Placeholder domain token.','Literal domain + bracket pattern.','https://example.com/source','Documentation examples.','adopt'),
 ('C06','Knowledge-cutoff statements','WP:AICUTOFF','"Up to my last training update…".','First-person model statement.','Historical indicator (2022–2023); low value now.','Up to my last knowledge update, I cannot confirm.','Almost no false positives.','adopt'),
 ('C07','Prompt refusal / "as an AI language model"','WP:AISIGNS "Prompt refusal"','Apology + self-identification + alternative offer.','First-person model self-reference.','Literal self-identification; Wikipedia notes outright refusals are now rare.','As an AI language model, I cannot add content, but I can help draft a bibliography.','Quoted examples in discussions.','adopt'),
 ('C08','Section summaries','WP:CONCLUSION / WP:INCONCLUSION','"In summary / In conclusion / Overall" restating the section.','Paragraph-final summary opener.','Position (P2) + opener; Wikipedia dates it as historical (older models).','In summary, the pathway ensures rigorous research.','Legitimate conclusions.','propose'),
 ('C09','Abrupt cut offs','WP:AISIGNS "Abrupt cut offs"','Text stops mid-sentence at a generation limit.','Document ends without terminal punctuation.','Structural: final token lacks sentence-final punctuation.','Final important tip: the ~~~~ at the very end is Wikipedia markup that automatically','Truncated human notes.','adopt'),
 ('PC10','Submission statements in AfC drafts','WP:AISIGNS "Submission statements"','Instructions to a reviewer left inside a draft.','Imperative addressed to a reviewer at document start/end.','Position (P2) + 2nd-person imperative.','Delete this section before submission.','Legitimate editorial notes.','propose'),
 ('C11','Pre-placed maintenance templates','WP:AIDECLINE','Maintenance tags added before any editor would need them.','Template token in a brand-new document.','Structural: template presence + document age (needs provenance).','{{citation needed}} on a brand-new page','Legitimate tagging.','out_of_scope'),
 ('C12','Canned user pages','WP:AIUSERPAGE','Boilerplate user-page text with placeholder interests.','Template-like self-description.','Structural: list of "I enjoy …" items with placeholders.','I enjoy contributing to articles about sports history, technology tools, and biographies.','Genuine user pages.','propose'),
 ('C13','Permissions gaming','WP:AISIGNS "Permissions gaming"','Attempts to work around permission/COI rules via canned instructions.','Procedural instruction text inside article/draft.','Requires platform policy knowledge outside text.','Declare COI on Talk page and in the edit summary before saving.','Legitimate COI disclosure.','out_of_scope'),
 ('C14','Promotional and advertisement-like language (2023-2025)','WP:AIPUFFERY / WP:AIPEACOCK','Older LLMs wrote press-release or travel-guide prose ("boasts a", "vibrant", "nestled", "in the heart of", "diverse array").','Cluster of promotional adjectives and place-description phrases.','Cluster gate (P1) over promotional adjective class per sentence; era-tagged (P6) as a historical indicator. Wikipedia notes these models tended to AVOID obvious superlatives.',
  'Nestled in the heart of the region, the town boasts a vibrant and diverse array of cultural offerings.','Legitimate travel writing; dated to older models.','propose'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in C:
    rec(id,'C_chatbot',name,'Wikipedia:Signs of AI writing / '+sc,'authorship_triage',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut=sc.split(' / ')[0])

# ---- R: references ----
R = [
 ('R01','Broken / dead-on-arrival external links','WP:AIFICTREF','Several citations with URLs that never existed.','URL in citation.','Requires HTTP resolution (P8). Wikipedia: consult Wayback, do not take one example as definitive. Offline app → abstention.','https://nonexistent-journal.example/article','Geoblocks, link rot, typos.','out_of_scope'),
 ('R02','Invalid DOI / ISBN checksums','WP:AIFICTREF','Unresolvable DOI or ISBN with invalid checksum.','Identifier token.','Checksum computation is deterministic and offline; DOI resolution is not.','ISBN 9999999999999','Publisher errors.','propose'),
 ('R03','DOIs pointing to unrelated articles','WP:AIFICTREF','Valid-looking DOI assigned to a different paper.','DOI + surrounding claim topic.','Requires external metadata (P8) → abstention.','doi:10.xxxx/beetle in a computer-science article','Cross-discipline references.','out_of_scope'),
 ('R04','Book citations without page numbers or URLs','WP:AISIGNS "Citations"','Book citation with no locator.','Citation structure.','Structural: book citation node with missing page/url field.','Smith, J. (2020). A Book.','Some books need no locator.','adopt'),
 ('R05','Incorrect or unconventional reference use','WP:AICITESTYLE','Ref tags placed oddly, or reused incorrectly.','Reference markup.','Structural parse of ref placement (P7).','<ref name="x"/> with no definition','Valid shorthand.','adopt'),
 ('R06','utm_source parameters','WP:UTMSOURCE','Tracking parameters in citation URLs.','utm_* query key.','Literal query-parameter scan (P7).','https://example.com/?utm_source=chatgpt','Legitimate campaign links.','adopt'),
 ('R07','Links to searches','WP:AISIGNS "Links to searches"','A search-results URL presented as a source.','Search-engine query URL.','URL host + path pattern.','https://www.google.com/search?q=...','Legitimate search links.','adopt'),
 ('R08','Named references declared but unused','WP:AISIGNS "Citations"','A named ref defined in the references section but never cited in the body.','Ref definition with zero inbound uses.','Structural: count definition vs use (P7).','<ref name="unused">…</ref>','Ref used in a transcluded template.','adopt'),
 ('R09','Outdated access-date parameters','WP:AISIGNS "Outdated access-date"','access-date far from publication or in the future.','Date field.','Date comparison; deterministic.','access-date=2020-01-01 on a 2025 source','Legitimate archival access.','propose'),
 ('R10','Overemphasis on presence/reliability of citations','WP:AISIGNS "Edit summaries"','Edit summary boasting "added verified sources".','Reporting verb + "sources/references".','Position (P2): edit-summary field only.','Added sourced information with independent secondary sources.','Accurate summaries.','propose'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in R:
    rec(id,'R_references',name,'Wikipedia:Signs of AI writing / '+sc,'claim_support',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut=sc.split(' / ')[0])

# ---- E: comments / edit summaries / misc ----
E = [
 ('E01','Comment-specific indicators','WP:AICOMMENT','Chatbot-style phrasing in discussion comments.','Second-person, assurance, canned structure.','Position (P2): comment body only.','You\'re absolutely right! Let me know if you need more.','Polite human replies.','propose'),
 ('E02','Canned assurance of policy adherence','WP:AISIGNS "Edit summaries"','"Ensured the content adheres to Wikipedia guidelines".','Procedural assurance verb + guideline noun.','Position (P2): edit summary.','Ensured that the article complies with neutrality and verifiability.','Accurate summaries.','propose'),
 ('E03','"Preserved / retained / avoided" procedural statements','WP:AISIGNS "Edit summaries"','Copy-edit summary claiming information was preserved.','Procedural participle in summary.','Position (P2) + verb class.','Preserved the original citations while improving flow.','Accurate summaries.','propose'),
 ('E04','Overemphasis on parameter/template names','WP:AISIGNS "Edit summaries"','Summary naming template parameters instead of the change.','Parameter-name tokens in summary.','Position (P2) + identifier pattern.','Updated |title= and |url= parameters.','Legitimate technical summaries.','propose'),
 ('E05','Reference to AfC review','WP:AISIGNS "Edit summaries"','Summary mentioning Articles for Creation review.','AfC token in summary.','Position (P2).','Submitted via AfC after review.','Legitimate.','propose'),
 ('E06','Pronounced shift in writing style','WP:AISIGNS "Miscellaneous"','A large style discontinuity inside one document.','Variance of structural features across segments.','Corpus/segment comparison (P11); Wikipedia notes mixed registers can be human.','Formal prose followed by casual asides.','Multiple human editors, youth, neurodivergence.','negative_control'),
 ('E07','"Submission statements" in AfC drafts','WP:AISIGNS "Miscellaneous"','Reviewer instructions left in a draft.','Imperative to reviewer.','Position (P2).','Delete this section before submission.','Legitimate notes.','propose'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in E:
    rec(id,'E_comments',name,'Wikipedia:Signs of AI writing / '+sc,'authorship_triage',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut=sc.split(' / ')[0])

# ---- H: signs of HUMAN writing (presence detectors) ----
H = [
 ('H01','Text predates ChatGPT launch','WP:HUMANSIGNS','Pre-2022-11-30 text cannot be LLM-generated.','Revision timestamp.','Needs revision history (P9) → explicit abstention offline.','An edit from 2019.','Early beta LLMs existed.','out_of_scope'),
 ('H02','Ability to explain editorial choices','WP:HUMANSIGNS','An editor can explain a mistake as a human error.','Dialogue, not text.','Needs a person (P9) → abstention.','I mistyped the URL; here is the correct link.','Cannot be assessed from a document.','out_of_scope'),
 ('H03','Simple is/has phrases','WP:HUMANSIGNS / WP:AISYNTAX','"there is a", "it has a" are more common in human Wikipedia prose.','BE/HAVE as main verb.','Presence detector (P4): count copular clauses per sentence. Pair with L02.','There is a small museum in the town.','Wikipedia notes lead paragraphs skew the data.','adopt'),
 ('H04','Plain verbs over stiff synonyms','WP:HUMANSIGNS','wrote vs authored, used vs utilized, died vs passed away.','Short common verb vs Latinate synonym.','Presence detector (P4): verb-class ratio, not a word list.','She wrote the report.','Formal registers.','adopt'),
 ('H05','Qualifiers, intensifiers and wordy constructions','WP:HUMANSIGNS','"very", "perhaps", "tends to", "as a result of", "in order to".','Hedge/intensifier tokens.','Presence detector (P4); Wikipedia cites Reinhart et al. PNAS 2025.','It perhaps tends to improve slightly.','Could be padding too.','adopt'),
 ('H06','Superlative or definitive statements','WP:HUMANSIGNS','"one of the best", "is the only", "was the first".','Superlative/definitive construction.','Presence detector (P4). Note our published lane flags some of these as invented certainty — keep axes separate.','It was the first such device.','Puffery (W01) overlaps.','adopt'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in H:
    rec(id,'H_human_signs',name,'Wikipedia:Signs of AI writing / '+sc,'readability',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS / '+sc,shortcut=sc.split(' / ')[0])

# ---- X: ineffective indicators (explicit negative controls) ----
X = [
 ('X01','Perfect grammar','WP:AISIGNS "Ineffective indicators"','Human skilled writers exist.','Grammaticality.','Never score (P5).','A flawlessly edited paragraph.','Would punish competent writers.','negative_control'),
 ('X02','Mixed casual/formal register','WP:AISIGNS "Ineffective indicators"','Technical people, youth, playfulness, neurodivergence, multiple editors.','Register shifts.','Never score (P5).','The API is, like, super janky.','High false-positive risk.','negative_control'),
 ('X03','"Bland" or "robotic" prose','WP:AISIGNS "Ineffective indicators"','Subjective judgement.','Tone.','Never score (P5).','Flat descriptive prose.','Subjective.','negative_control'),
 ('X04','"Fancy"/academic/formal prose','WP:AISIGNS "Ineffective indicators"','Only specific words are overused, not all formal prose.','Latinate vocabulary.','Never score (P5).','The methodology facilitates utilisation.','Wikipedia explicitly says the correlation does not extend.','negative_control'),
 ('X05','Transition words in isolation','WP:AISIGNS "Ineffective indicators"','"Additionally" alone is accepted by style guides.','Sentence-initial transition.','Never score alone (P5); Wikipedia says only a few are overused and in clusters.','Additionally, the results were recorded.','Common in human essays.','negative_control'),
 ('X06','Unsourced content','WP:AISIGNS "Ineffective indicators"','570,000+ Wikipedia articles predate LLMs; modern LLMs often include citations.','Missing citations.','Never score as an AI sign (P5). Note: still a claim-support problem, different axis.','A paragraph with no citation.','Would conflate constructs.','negative_control'),
 ('X07','Bizarre wikitext','WP:AISIGNS "Ineffective indicators"','Browser extensions and VisualEditor cause it.','Markup artifacts.','Never score (P5).','Misplaced italic markup.','Wrong attribution.','negative_control'),
 ('X08','Perfect grammar / correct wikitext as "AI proof"','WP:AISIGNS "Ineffective indicators"','Competence is normal.','Well-formedness.','Never score (P5).','Valid complex template.','Punishes competence.','negative_control'),
]
for id,name,sc,df,sg,dt,pr,fp,ins in X:
    rec(id,'X_negative_controls',name,'Wikipedia:Signs of AI writing / '+sc,'negative_control',df,sg,dt,pr,fp,ins,
        example=pr,example_source='WP:AISIGNS',shortcut='Ineffective indicators')

# ---- S: site self-audit problems (each isolated) ----
S = [
 ('S01','Audit-report framing','content_framing','The page is structured as a judge\'s audit, not a reader\'s landing page.','Six sections about the tool; none about the reader.','P12: classify each H2 by subject; flag if ≥3 are tool-internal and 0 are reader-problem.','What it finds / What it does not do / Why a saved file helps / What we know, and what we do not','Some technical documentation is legitimately internal.','adopt'),
 ('S02','No worked example','content_framing','Abstract category cards but no real bad sentence → flag → question → improved sentence.','Absence of a before/after pair.','Structural: count sequences of (input sentence, flagged span, question, revised sentence). Missing → finding.','Six category cards with tiny code snippets.','A short landing page may not need one.','adopt'),
 ('S03','Unsupported capability claim about itself','self_reference','Hero promises a capability the product does not deliver.','Capability verb + unbounded object.','P11: compare capability claim against a measured behaviour probe. Our measured 3/8 contradicts "points to words that promise something".','points to words that promise something the page does not back up','Genuine capability claims are fine.','adopt'),
 ('S04','Headline stat hides its population','self_reference','"6 of 6" presented as coverage; measured 3/8 on natural sentences.','Numeral in a stat element with no adjacent population/denominator.','Structural: stat element + check for adjacent population phrase + compare against a declared probe set.','6 of 6 test sentences with a bare number were flagged','Legitimate if population is stated.','adopt'),
 ('S05','Disclaimer density / negation-heavy copy','content_framing','Most sentences describe what the tool does not do.','Negated clauses / total clauses above a predeclared threshold.','Per-unit normalisation (P1/P4): ratio per sentence, not token density. Threshold declared before the run.','It never says… and never says… / What it does not do / Not covered ×3','Honest disclaimers are necessary for a prototype.','adopt'),
 ('S06','Negative parallelism + rule of three in own prose','content_framing','The anti-slop page uses Wikipedia\'s documented tells.','L03/L04/L07 patterns in the site body.','Apply L03/L04/L07 detectors to the site\'s own text (self-audit).','It is not a verdict about the writer, the truth, or the result.','Legitimate clarification.','adopt'),
 ('S07','"0 findings" reported as clean copy','structural_gap','Detector silence was used as evidence of quality.','A claim derived from the absence of detector output.','P10: never infer quality from detector silence. Require a separate framing/presence inventory.','Nothing flagged. No unsupported claim shapes found.','Silence can be correct.','adopt'),
 ('S08','Implementation internals in public copy','content_framing','"Why a saved file helps", graph, records, example runs.','Proper nouns of internal components in public headings/body.','P12: heading/body inventory for internal system names.','Why a saved file helps','Technical audiences may want it.','adopt'),
 ('S09','No way to use the product from the page','content_framing','"Run it" requires a checkout and CLI; no interaction on the page.','Absence of an input/output affordance.','Structural: presence of a text input + submit control. Missing → finding.','python3 diagnose.py --mode published --text "..."','A docs page need not have one.','adopt'),
 ('S10','Self-reference instead of reader-reference','content_framing','The page describes the tool, not the reader\'s text.','Ratio of tool-subject to reader-subject sentences.','Pronoun/subject classification per sentence; per-unit (P1).','The check reads a page … The tool reads that file …','About pages are legitimately self-referential.','adopt'),
]
for id,nm,ax,df,sg,dt,pr,fp,ins in S:
    rec(id,'S_site_audit','Site self-audit: '+nm,'Site self-audit 2026-12-04',ax,df,sg,dt,pr,fp,ins,
        example=pr,example_source='Live site prose / site/src/index.html')

# ---- A: app measured gaps ----
A = [
 ('A01','Figure rule requires sentence-initial claim verb','structural_gap','The unsupported-figure regex only fires when a claim verb starts the sentence; measured 3/8 on natural sentences.','Regex anchored with (?:^|(?<=[.!?])\\s+)(?:improv|boost|increas|reduc|…).','Grammar-derived replacement (P3): detect a numeral+%/x anywhere in a clause with a change verb, regardless of position. Add the 8-sentence probe as a RED baseline.','Our platform boosts productivity by 300%.','Over-firing on legitimate figures.','adopt'),
 ('A02','Cross-lane disagreement','structural_gap','Ambiguity lane flags an evidence gap the published lane misses on the same sentence.','Two lanes on one string produce divergent finding sets.','P11: re-run all lanes on every input and reconcile; report conflicting findings as a first-class object.','Same input: published 0, ambiguity 1 [evidence].','Lanes measure different constructs; disagreement can be correct.','adopt'),
 ('A03','Wikipedia claim-support tier unflagged','structural_gap','"Industry experts argue…" and "-ing" analyses fire no rule in any lane.','Absence of W06/W08 detectors.','Implement W06 (POS pattern) and W08 (indefinite authority subject) with a RED test and a disclosed probe set.','Industry experts argue our platform boosts productivity by 300%.','Human writers also use these.','propose'),
 ('A04','No Fix / FixOutcome objects','structural_gap','Measured: Fix 0; GuidanceRule 14, ImprovementCheck 5, Revision 3.','Graph label inventory.','Schema + store-backed RED test asserting the families exist and are non-empty.','MATCH (n:Fix) RETURN count(n) → 0','None.','adopt'),
 ('A05','Lanes parse independently','structural_gap','No re-parse across axes; style proof never checks claim/ambiguity regressions.','Single-axis output.','P11: one resolver re-parses all axes on before and after.','Style swaps words, then stops.','None.','adopt'),
 ('A06','No persisted intervention delta','structural_gap','Only ambiguity mode has an in-memory improvement_verified; nothing is persisted.','Absence of a delta/proof node.','Hash-only FixOutcome with before/after digests, delta and verdict.','improvement_verified printed, never stored.','None.','adopt'),
]
for id,nm,ax,df,sg,dt,pr,fp,ins in A:
    rec(id,'A_app_gaps','App gap: '+nm,'Measured on this host, 2026-12-04',ax,df,sg,dt,pr,fp,ins,
        example=pr,example_source='research/content-fix-worked-example.txt')

# ---- validation ----
ids = [p['id'] for p in P]
assert len(ids) == len(set(ids)), 'duplicate ids'
for p in P:
    assert p['axis'] in AXES, f"unknown axis {p['axis']} on {p['id']}"
    assert p['in_scope'] in ('adopt','propose','negative_control','out_of_scope','open_decision')
    assert p['detection_recipe'] and p['surface_signal'] and p['probe']

registry = {
    'meta': {
        'title': 'Atomic pattern registry — content problems and detectable patterns',
        'created': '2026-12-04',
        'status': 'research / detection-ready spec; no implementation emitted',
        'source_primary': WIKI,
        'source_guide': GUIDE,
        'source_site': SITE,
        'source_research': ['research/wikipedia-ai-writing-patterns.md','research/unslop-skill-audit.md','research/content-fix-architecture.md','research/content-fix-worked-example.txt'],
        'wikipedia_revision': '1389425302 (2026-12-03 16:58 UTC)',
        'total_patterns': len(P),
        'in_scope_counts': dict(Counter(p['in_scope'] for p in P)),
        'group_counts': dict(Counter(p['group'] for p in P)),
        'probe_kind': 'constructed — a minimal trigger string, NOT a collected corpus example',
        'prototype_run': 'research/parsing-probe-run.txt',
        'prototype_results': {
            'live_site_prose': '54 sentences; 5 rule-of-three hits, 0 other structural hits',
            'worked_example': 'W06 trailing participle + W08 vague authority + A01 numeral all fire (current published lane: 0 findings)',
            'clean_control': '0 hits',
            'A01_structural_vs_current': '8/8 natural figure sentences vs 3/8 for the current sentence-initial-verb rule',
        },
        'prototype_limit': 'Structural regex approximations, NOT a POS tagger, NOT validated. No accuracy claim.',
        'honesty': 'A pattern is not ground truth. Wikipedia marks its list descriptive, not prescriptive; authorship-triage cues are not a construct of this app.',
    },
    'axes': AXES,
    'parsing_strategies': STRATEGIES,
    'patterns': P,
}
(OUT / 'pattern-registry.json').write_text(json.dumps(registry, indent=2, ensure_ascii=False) + '\n')

# ---- markdown rendering ----
m = ['# Atomic pattern registry', '',
     f'**{len(P)} isolated patterns. Status: {registry["meta"]["status"]}.**', '',
     'Each record is one individually detectable unit. `probe` is a constructed minimal trigger, not a collected corpus example. ',
     'Wikipedia primary page: ' + WIKI + ' (rev 1389425302, 2026-12-03). Guide: ' + GUIDE + '.', '',
     '## Axes', '']
for k,v in AXES.items(): m.append(f'- **`{k}`** — {v}')
m += ['', '## Parsing strategies (the "full list of options" for how to detect)', '']
for s in STRATEGIES:
    m += [f'### {s["id"]} — {s["name"]}', '', f'- From: {s["from"]}', f'- Recipe: {s["recipe"]}', f'- Inspiration for our app: {s["inspiration"]}', '']
m += ['## In-scope summary', '']
for k,v in sorted(registry['meta']['in_scope_counts'].items()): m.append(f'- `{k}`: {v}')
m += ['', '## Group summary', '']
for k,v in sorted(registry['meta']['group_counts'].items()): m.append(f'- `{k}`: {v}')
m += ['', '## Patterns', '']
for g in sorted(set(p['group'] for p in P)):
    m += [f'### {g}', '']
    for p in [x for x in P if x['group']==g]:
        m += [f'#### {p["id"]} — {p["name"]}', '',
              f'- Source: `{p["source"]}`' + (f' (`{p["shortcut"]}`)' if p['shortcut'] else ''),
              f'- Axis: `{p["axis"]}` · Decision: `{p["in_scope"]}`',
              f'- What it is: {p["definition"]}',
              f'- Parseable signal: {p["surface_signal"]}',
              f'- Detection recipe: {p["detection_recipe"]}',
              f'- Probe: `{p["probe"]}`',
              f'- False-positive risk: {p["false_positive_risk"]}', '']
m += ['## What this registry is NOT', '',
      '- Not a detector, not an accuracy claim, not a validated corpus. Accuracy stays `null / untested`.',
      '- The `authorship_triage` and `negative_control` records are deliberately **not** constructs of this app. Adopting them as features would conflate the axes.',
      '- `process_provenance` and citation-resolution records need evidence outside the text: declare abstention, never score zero.',
      '- Wikipedia\'s own caveats apply: descriptive, not prescriptive; "potential signs of a problem, not the problem itself"; G15 says stylistic signs are not sufficient.',
      '- No code, graph, site or deploy was changed to produce this registry.', '']
(OUT / 'pattern-registry.md').write_text('\n'.join(m))

print(json.dumps({
  'patterns': len(P),
  'groups': registry['meta']['group_counts'],
  'in_scope': registry['meta']['in_scope_counts'],
  'axes': len(AXES), 'parsing_strategies': len(STRATEGIES),
  'json_bytes': (OUT/'pattern-registry.json').stat().st_size,
  'md_bytes': (OUT/'pattern-registry.md').stat().st_size,
}, indent=2))
