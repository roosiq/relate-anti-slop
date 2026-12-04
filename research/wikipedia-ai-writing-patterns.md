# Wikipedia's documented patterns of AI-generated text

**As of 2026-12-04.** Fetched from the MediaWiki API (`action=parse`), so the
quotes below are matched against the rendered page body, not search snippets.
Quotes are verbatim with only whitespace normalized around italic/link markup;
all 16 quoted strings were machine-checked against the fetched page bodies.
Research only — no code, graph, or site was changed.

---

## Plain answer

Wikipedia does not have a list of "AI patterns" as policy. It has an **unreviewed
advice page** written by a volunteer cleanup project, and it repeatedly says the
list is descriptive, probabilistic, and unsafe to use as a detector. The one
place Wikipedia does act on AI text — speedy-deletion criterion **G15** — accepts
only three *objective* signs (chatbot leftovers, fake references, model-specific
markup) and explicitly says the stylistic signs are **not sufficient**.

So the useful thing to take from Wikipedia is not a word list. It is the framing:
the stylistic markers are a triage cue, and the real check is **whether the cited
sources actually support the text**. That is already the construct this project's
published-copy lane measures.

---

## What kind of document this is [VERIFIED]

`Wikipedia:Signs of AI writing` (shortcuts `WP:AISIGNS`, `WP:AITELLS`,
`WP:LLMSIGNS`) is tagged as "an advice page from WikiProject AI Cleanup. This
page is not an encyclopedia article or a Wikipedia policy, as it has not been
reviewed by the community." Its lead says it is "a list of writing and formatting
conventions typical of AI chatbots such as ChatGPT, with real examples taken
from Wikipedia articles, drafts, comments, and other content", and warns it is
"a field guide to help detect undisclosed AI-generated content *on Wikipedia*":
some signs may not apply in a non-Wikipedia context, and the guide is less
useful for non-informational writing.

Two verbatim caveats from the page body:

> "Moreover, this list is descriptive, not prescriptive; it consists of
> observations, not rules."

> "The patterns listed here are also only potential signs of a problem, not the
> problem itself." … "Please do not merely treat these signs as the problems to
> be fixed; that could just make detection harder."

The guide adds that "Although it is much more time-consuming than looking for
AI signs, often the most reliable way to determine whether content is
AI-generated is to check whether the sources support the text".

**G15 (actual policy).** `Wikipedia:Speedy deletion` §G15, "Unambiguously
LLM-generated pages", applies when a revision exhibits any of three signs:
(1) communication intended for the user ("Here is your Wikipedia article on…",
knowledge-cutoff disclaimers, "as a large language model", unfilled
placeholders); (2) non-existent or nonsensical references (dead-on-arrival
links, invalid ISBN checksums, unresolvable/unrelated DOIs, citations dated
before the event); (3) technical indicators (`oaicite`, `attributionIndex`,
`turn0search0`, ```wikitext Markdown fences). Then:

> "While there are other common signs of LLM writing, those are not sufficient
> for applying this criterion."

---

## Source register [VERIFIED]

| Source | URL | Revision / timestamp | Role |
|---|---|---|---|
| Signs of AI writing | https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing | rev `1389425302`, 2026-12-03 16:58 UTC | taxonomy + caveats (advice, not policy) |
| WikiProject AI Cleanup / Guide and resources | https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup/Guide_and_resources | rev `1389448029`, 2026-12-03 19:57 UTC | editor workflow, detection advice |
| Speedy deletion (G15) | https://en.wikipedia.org/wiki/Wikipedia:Speedy_deletion | rev `1387562070`, 2026-11-24 15:17 UTC | the only policy-grade criterion |
| WikiProject AI Cleanup | https://en.wikipedia.org/wiki/Wikipedia:WikiProject_AI_Cleanup | fetched 2026-12-04 | project scope |

The essay is **live and volatile** — edited the day before this research. It
states: "As of October 2026, the most common signs of newly AI-generated text
on Wikipedia … are Markdown, AI edit summaries, hedging disclaimers about
source availability and usage, vague expression of connection or association,
and undue emphasis on identification by primary sources."

---

## The pattern taxonomy [VERIFIED, from section headings of WP:AISIGNS]

### Content / meaning
- **Undue emphasis on significance, legacy and broader trends** — "stands/serves as", "is a testament/reminder", "a crucial/pivotal/vital/significant/key role", "underscores/highlights its importance", "reflects broader", "symbolizing its ongoing/enduring", "setting the stage for", "evolving landscape", "indelible mark", "deeply rooted".
- **Superficial analyses** — trailing "-ing" participle phrases: "highlighting/underscoring/emphasizing…", "ensuring…", "reflecting/symbolizing…", "contributing to…", "fostering…", "valuable insights", "align/resonate with". The page notes these are usually synthesis or unattributed opinions on Wikipedia.
- **Vague expression of connection or association** — "in connection with", "associated with", "connected with" instead of stating the actual relationship.
- **Vague attributions and overgeneralization** (weasel wording) — "Industry reports", "Observers have cited", "Experts argue", "Some critics argue", exaggerating the number of sources, implying non-exhaustive lists.
- **Outline-like conclusions about challenges and future prospects** — rigid "Despite its…, X faces several challenges…" / "Future Outlook" sections.
- **"Awards and recognition" section**, undue emphasis on notability/attribution/media coverage, identification by primary/tertiary sources, and online presence.

### Language / grammar
- **High density of "AI vocabulary" words** — the page's current watch list: *Additionally* (especially sentence-initial), *align with*, *boasts*, *bolstered*, *crucial*, *deep dive*, *delve*, *emphasizing*, *enduring*, *enhance*, *fostering*, *garner*, *highlight* (verb), *interplay*, *intricate/intricacies*, *landscape* (abstract noun), *meticulous(ly)*, *pivotal*, *robust*, *showcase*, *tapestry* (abstract noun), *testament*, *underscore* (verb), *valuable*, *vibrant*. It says one or two may be coincidence, but "an edit (post-2022) introducing lots of them, lots of times, is one of the strongest tells".
  - It also breaks the list into **model eras**: 2023–mid-2024 (GPT-4) *delve, tapestry, pivotal, testament, vibrant*; mid-2024–mid-2025 (GPT-4o) *align with, showcasing, fostering*; mid-2025–mid-2026 (GPT-5) *emphasizing, enhance, highlighting, showcasing*; mid-2026+ (GPT-6) *challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally*.
- **Avoidance of basic copulatives** — "serves as/stands as/marks/functions as/represents", "boasts/features/maintains/offers" instead of "is/are/has".
- **Negative parallelisms** — "not just X, but also Y", "not X, but Y", "Y rather than X".
- **Leads treating Wikipedia lists or broad article titles as proper nouns**, **rule of three** ("X, Y, and Z" flourishes), and **pronounced shift in writing style**.

### Style / formatting
Title case instead of sentence case in headings, overuse of boldface, inline-header vertical lists, wrong heading levels, emoji at the start of headings, curly quotes instead of straight ones.

### Chatbot artifacts
Collaborative communication ("I hope this helps", "Of course!", "Certainly!", "You're absolutely right!", "Would you like…", "let me know", "here is a…"), hedging disclaimers about source availability, phrasal templates and placeholder text (date placeholders, URL placeholders), abrupt cut-offs, "submission statements" in AfC drafts, pre-placed maintenance templates, canned user pages.

### Citations (the objective tier)
Broken external links, invalid DOI/ISBN checksums, DOIs that lead to unrelated articles, book citations without page numbers or URLs, incorrect or unconventional reference use, `utm_source` parameters, named references declared but unused, `oaicite`/`turn0search0` markup.

### Comments, edit summaries, misc
Canned assurance of policy adherence, "preserved/retained" procedural statements, overemphasis on citation presence, canned edit summaries, differences between LLMs, and biases in content.

---

## What Wikipedia says NOT to do [VERIFIED]

- "Do not solely rely on artificial intelligence content detection tools … While they perform better than random chance, these tools have non-trivial error rates." A high detector score is **not** valid grounds for G15.
- "Do not rely too much on your own judgment. Humans are notoriously bad at distinguishing human and LLM-generated text." It cites a 2025 study finding human ability no better than chance, and another finding "recognition rate of 57 % for AI texts and 64 % for human-generated texts".
- The guide says these methods "are probabilistic, meaning editors should remain wary of false positives and alternative explanations", that detectors should "never be used as the sole evidence when accusing someone of AI usage", and that "As of August 2026, a lot of what is documented at WP:AISIGNS has unfortunately become outdated for the most recent models".
- On cleanup: "Many editors who use LLMs do so in good-faith"; be wary of biting newcomers, prefer questions over accusations, and "It's usually best to be vague about how the content was determined to be LLM-generated" because telling editors the signs leads to superficial masking (`WP:BEANS`).

---

## External studies the page cites (handles verified against arXiv) [VERIFIED]

| Handle | Title |
|---|---|
| arXiv:2412.11385 | Juzek & Ward, "Why Does ChatGPT 'Delve' So Much? Exploring the Sources of Lexical Overrepresentation in Large Language Models" (ACL/COLING 2025) |
| doi:10.1126/sciadv.adt3813 | Kobak et al., "Delving into LLM-assisted writing in biomedical publications through excess vocabulary", *Science Advances* 11(27), 2025 |
| doi:10.1073/pnas.2422455122 | Reinhart et al., "Do LLMs write like humans? Variation in grammatical and rhetorical styles", *PNAS* 122(8), 2025 |
| arXiv:2501.15654 | Russell et al., "People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text" (ACL 2025) |
| arXiv:2405.07940 | Dugan et al., "RAID: A Shared Benchmark for Robust Evaluation of Machine-Generated Text Detectors" (ACL 2024) |
| arXiv:2506.23517 | Dik et al., "Assessing GPTZero's Accuracy in Identifying AI vs. Human-Written Essays" (2025) |
| arXiv:2409.01754 | Yakura et al., "Empirical evidence of Large Language Model's influence on human spoken communication" (2024) |
| arXiv:2508.01930 | Juzek & Ward, "Word Overuse and Alignment in Large Language Models" (2025) |
| doi:10.1186/s41077-025-00396-6 | Cheng et al., "Ability of AI detection tools and humans to accurately identify different forms of AI-generated written content", *Advances in Simulation* 10(1), 2025 |

The six arXiv IDs above were resolved against the arXiv API; all six returned
the expected titles. DOI/publisher pages were not individually opened.

---

## Relevance to this project [INFERRED — proposal only, no code changed]

**Construct separation matters.** Wikipedia's target is *undisclosed
LLM-generated content on Wikipedia* — an authorship-adjacent, Wikipedia-specific
editorial judgement. This project's lanes measure different things: published-copy
claim support (`C9`), missing details in a draft, and plain-language readability
(`C10`). A word list that flags "delve" does not measure any of those. Adding it
as an "AI detector" would conflate the constructs the project deliberately keeps
apart, and Wikipedia itself says such cues are probabilistic triage, not ground
truth.

**Measured overlap [VERIFIED].** I ran 37 of Wikipedia's watch-terms through the
current `claim_audit()` and `style_audit()` on this host. **10 were flagged**, all
of them hype/inflation words already in the claim lexicon (`leverage`, `seamless`,
`game-changing`, `unlock`, `transform`, `revolutionary`, `best-in-class`,
`cutting-edge`, `world-class`) plus `robust` in the style glossary. The other 27
— including `delve`, `tapestry`, `underscore`, `pivotal`, `Additionally`,
`Moreover`, `In conclusion` — were not flagged. That is expected: they are
stylistic overuse markers, not unsupported claims or readability failures.

**The genuinely transferable part** is the *claim-support* tier, which Wikipedia
calls the deeper problem: vague attributions ("Experts argue"), superficial
unattributed analysis, and hallucinated citations. Those map onto this project's
published-copy lane, and the guide's "most reliable" check — whether sources
support the text — is the same idea as asking for the measurement contract. Any
adoption would be new `GuidanceRule` patterns with a RED test and a disclosed
probe set, **not** a claim of detecting AI authorship.

**Validation bar, unchanged.** Wikipedia's markers are declared editorial
observations, not resolved outcomes. Per this project's standing rules, treating
them as detector features would require a provenance-backed resolved corpus,
held-out source-diverse calibration and ≥2,000 provenance-backed samples. No such
corpus exists here; accuracy and value created remain `null / untested`.

---

## Gaps and honest limits

- **[VERIFIED] The page is volatile** (edited 2026-12-03) and self-dated "As of October 2026". Its word-era table is explicitly approximate.
- **[VERIFIED] One weak citation.** The "Mid-2026 and on (GPT-6)" word list cites a commercial blog (`intellectualead.com/chatgpt-writing-review/`), while the essay's own hidden editorial comment says words should only be added when "corroborated by at least one reliable, non-pop-science external source". The page also carries a maintenance box: "There are no examples given for 2026 AI vocabulary."
- **[INFERRED] Wikipedia-specific.** The essay says the guide is less useful for non-informational writing and that some signs may not apply off Wikipedia. Marketing copy is a different genre from encyclopedia articles.
- **Not verified:** I did not open each example revision diff, nor the individual DOI/publisher pages, nor the talk-page debates. I verified the taxonomy, the caveats, the G15 text, the revision metadata, and the arXiv handles.
- **Not a systematic literature sweep.** This is a targeted reading of Wikipedia's own primary pages plus the handles they cite.
- **[OPEN DECISION]** Whether to adopt any of these patterns as new guidance rules in `diagnose.py`. No change was made pending that decision.
