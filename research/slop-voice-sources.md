# How people talk about slop — source notes, 2026-12-04

Grounding for the public copy voice. Owner direction: "This is meant to unslop
the content. Look at how people are talking about slop content and use similar
language." These are **descriptions of usage**, not claims about detection
accuracy or authorship.

## The word and its register

- **"slop" / "AI slop" / "slop content."** Wikipedia, *AI slop*: "AI slop,
  also known as slop content or simply slop, is digital content made with
  generative artificial intelligence that is perceived as lacking in effort,
  quality, or meaning". The article says the term is pejorative, like "spam",
  began as in-group slang on 4chan, Hacker News and YouTube, and that *slop*
  was 2025 Word of the Year for both Merriam-Webster and the American Dialect
  Society. https://en.wikipedia.org/wiki/AI_slop
- **Word of the Year, public vote.** Macquarie Dictionary chose "AI slop" for
  2025: "low-quality content created by generative AI, often containing
  errors, and not requested by the user". Euronews: "Generic, soulless and
  mind-numbingly ubiquitous"; the committee: "AI generated slop, which lacks
  meaningful content or use", and "wade through the AI slop".
  https://www.euronews.com/2025/11/26/ai-slop-macquarie-dictionarys-word-of-the-year-is-a-sad-reflection-of-modern-anxieties
- **What it feels like.** Ranger of the Realms, *On Slop*: "fluent, confident,
  generic output. The words flow. The structure makes sense. And it's utterly
  forgettable. Pattern-matching without a soul." Also "someone with taste was
  in control", "whether a particular line sounds formulaic", "I have final
  cut". https://rangeroftherealms.com/notes/on-slop/
- **"AI tells".** gounslop's measured list calls the recurring habits "AI
  tells": bold labels everywhere, bullet lists for everything, em dashes,
  "it's important to note", stacked hedges, "Here are some…", abstract helper
  verbs, generic qualifiers, "a summary nobody asked for". It also names the
  older cluster "delve", "tapestry", "testament", "pivotal role" as 2023 tells.
  https://gounslop.com/signs-of-ai-writing
- **"filler" / "digital clutter".** Wikipedia quotes definitions of AI slop as
  "digital clutter" and "filler content prioritizing speed and quantity over
  substance and quality", and "shoddy or unwanted AI content".
- **"workslop".** HBR (2025) and BetterUp use "workslop" for AI-generated
  workplace filler. Already cited on the site's Sources list.
- **The verb "unslop".** In-group usage: gounslop.com, the "unslop my content"
  skill in this workspace, and anti-AI-slop writing prompts that "humanize"
  output. It is the natural name for what a person does to a draft.

## What our tool can honestly be said to catch

Checked against the graph's `DetectorRule` nodes (125 rules, read 2026-12-04),
not against general AI-writing lore. The published-copy lane flags:

- inflated buzzwords it actually lists: `leverage`, `synergies`, `seamless`,
  `game-changing`, `reimagine`, `unlock`, `transform`, `revolutionary`,
  `best-in-class`, `cutting-edge`, `world-class`, `empower`, `supercharge`,
  `delve into`, `embark on`, `effortless`, `robust` (style lane too);
- numbers with no measurement behind them (`boosts productivity by 300%`,
  `up to 3x`, `40% faster`);
- vague assertions ("a wide range of"), absolutes (`100%`, `guaranteed`,
  `always`), slogan fragments ("Ready to reimagine work?");
- the style lane flags jargon, long sentences, passive phrasing and hidden
  verbs, and offers a plainer version built from fixed word swaps only.

It does **not** flag `it's important to note`, `tapestry`, `pivotal`, `vibrant`,
`testament`, `underscore`, `in conclusion`, or the rule of three. Those words
are fine in the copy as *descriptions of the problem*, but the copy must not
imply the tool catches them. It also does not detect AI, decide authorship,
judge truth, or measure accuracy — those abstentions stay in the limits table.

## Editorial rule for this change

Use the vernacular as the **reader's description of their problem**: slop,
filler, generic, soulless, reads like a bot wrote it, cut the slop, keep the
facts, you keep final cut. Do not use "evidence", "claim shapes", "abstains
on", "null / untested", "verified facts" or "measurement contract" in public
prose. Those belong in the internal contract and the limits table. Never turn
slop vocabulary into an authorship verdict.
