# Demo — anti-slop (Relate by Neo4j Hackathon)

**Video:** `demo/anti-slop-demo.mp4` — 80 seconds, H.264, 1280×720, no audio.
Every line in it is real output captured on 2026-12-04; nothing is mocked.
This file is the full transcript behind the eight frames.

> **Counts in this transcript were captured at an earlier build.** The current
> store is **816 nodes / 880 relationships**, 32 named queries and 93 hashed
> documents. The numbers below are kept exactly as captured, not rewritten.

## 1 — The persistent store is inspectable

```bash
$ relate -d anti-slop.rl --json -c "MATCH (n) RETURN count(n) AS nodes"
[
  {
    "nodes": 782
  }
]
```

```bash
$ relate -d anti-slop.rl --json -c "MATCH ()-[r]->() RETURN count(r) AS rels"
[
  {
    "rels": 789
  }
]
```

`store/` is the directory store (build target); `anti-slop.rl` is the
single-file clone and returns identical rows.

## 2 — 125 executable rules live in the graph

```bash
$ relate -d anti-slop.rl --json -c \
    "MATCH (m:Method)-[:USES_RULE]->(r:DetectorRule) RETURN count(r) AS rules"
[
  {
    "rules": 125
  }
]
```

`queries/29-detector-rules.cypher` loads all 125 rows read-only at runtime.
`diagnose.py` contains no hardcoded detection lexicon.

## 3 — Connected path: finding → construct → guidance → limits

```bash
$ relate -d anti-slop.rl --json --max-rows 1000 \
    < queries/24-runtime-finding-to-evidence.cypher
```

13 rows; first three:

```json
[
  {
    "run": "R1",
    "kind": "deadline",
    "span": "<unstated>",
    "guidance": "G2",
    "construct": "C8",
    "method": "M16",
    "limits": [
      "L21",
      "L20"
    ],
    "source": [
      "S225",
      "S224"
    ]
  },
  {
    "run": "R1",
    "kind": "owner",
    "span": "we",
    "guidance": "G1",
    "construct": "C8",
    "method": "M16",
    "limits": [
      "L21",
      "L20"
    ],
    "source": [
      "S225",
      "S224"
    ]
  },
  {
    "run": "R1",
    "kind": "quantity",
    "span": "some",
    "guidance": "G3",
    "construct": "C8",
    "method": "M16",
    "limits": [
      "L21",
      "L20"
    ],
    "source": [
      "S225",
      "S224"
    ]
  }
]
```

The video shows these three rows. The full result is in
`results/24-runtime-finding-to-evidence.json`.

## 4 — The CLI queries the store on every draft

```bash
$ python3 diagnose.py --mode published --text "Our platform boosts productivity by 300%."
```

```
# Published-copy diagnosis

In plain words: this looks for sentences that promise something the copy does not back up. It does not say who wrote the text, whether it is true, or whether it achieved anything.

Intent: not supplied — tell the reader what to decide or do.

## Published-copy claims

1. [unsupported] `boosts productivity by 300%` — What measurement contract backs this figure? (rule: claim:unsupported, needs an answer)

## Published-copy fixes (ranked)

Summary: 1 claim shape(s) to check, in this order.

1. [unsupported] What measurement contract backs this figure?
   Fix: Attach the measurement contract at the point of the figure, or remove the figure.
   Why: A bare percentage or multiplier invites the reader to infer a broader population.
   A good answer: Population, uncertainty interval, exclusions and abstention rules in reader language.
   Do not invent — ask for the evidence.

## Not assessed

- **ABSTAIN** (not covered): whether the text achieved anything useful (`value_created`). That needs a resolved outcome, not the words on the page. No score is given and none is invented.
- Not covered here: how much the text looks like AI writing (`slop_likeness`) or who wrote it (`authorship_probability`). This check only looks at whether a claim has support.
- A separate check covers unclear duties and missing details (`reader_burden`); use the default mode for that.

## Graph context

In plain words: the reasons behind each suggestion are kept in a graph you can inspect. Change a rule there and the answer here changes. Nothing is hardcoded in the script.
Source: `anti-slop.rl` — a saved graph, read only at runtime.
- This check looks at claims in published copy (`C9`) using the published-copy check (`M17`).
- Its known limits and its evidence sources are recorded beside it: ['L23', 'L22'] / ['S050', 'S046', 'S019', 'S001'].
- 5 ranked fixes are stored as rules in the graph.
- **ABSTAIN** (not covered): whether the text achieved anything. 0 checks measure it.
```

## 5 — Falsification: delete one rule node and the finding disappears

The target rule is `DR039` (`\bdelve into\b`), the only rule that fires on
the probe text. With the full store:

```
1. [inflation] `delve into` — What does the product actually do, in plain words? (rule: claim:inflation, needs an answer)
```

```bash
$ cp -r store ./store-copy
$ relate -d ./store-copy --json -c \
    "MATCH (r:DetectorRule {id:'DR039'}) DETACH DELETE r"
$ python3 diagnose.py --graph ./store-copy --mode published \
    --text "We delve into the details."
```

```
# Published-copy diagnosis

In plain words: this looks for sentences that promise something the copy does not back up. It does not say who wrote the text, whether it is true, or whether it achieved anything.

Intent: not supplied — tell the reader what to decide or do.

## Published-copy claims

Nothing flagged. No unsupported claim shapes found.

## Published-copy fixes (ranked)

No fixes needed: no unsupported claim shapes detected.

## Not assessed

- **ABSTAIN** (not covered): whether the text achieved anything useful (`value_created`). That needs a resolved outcome, not the words on the page. No score is given and none is invented.
- Not covered here: how much the text looks like AI writing (`slop_likeness`) or who wrote it (`authorship_probability`). This check only looks at whether a claim has support.
- A separate check covers unclear duties and missing details (`reader_burden`); use the default mode for that.

## Graph context

In plain words: the reasons behind each suggestion are kept in a graph you can inspect. Change a rule there and the answer here changes. Nothing is hardcoded in the script.
Source: `store-copy` — a saved graph, read only at runtime.
- This check looks at claims in published copy (`C9`) using the published-copy check (`M17`).
- Its known limits and its evidence sources are recorded beside it: ['L23', 'L22'] / ['S050', 'S046', 'S019', 'S001'].
- 5 ranked fixes are stored as rules in the graph.
- **ABSTAIN** (not covered): whether the text achieved anything. 0 checks measure it.
```

This is the regression that `test_graph_resident_rules.py::GR6` asserts.
`research/graph-rules-baseline.json` proves the CLI output is otherwise
byte-identical to before the rules moved into the graph.

## 6 — Honest limits and reproducibility

```bash
$ python3 verify.py
{
  "total": 58,
  "passed": 58,
  "failed": []
}
```

```bash
$ python3 test_repeat.py
{
  "graph_version": "anti-slop-method-graph-v0.8",
  "relate_version": "Relate v1.5.0",
  "n_runs": 10,
  "stability_out_of_N": {
    "graph": 10,
    "info": 10,
    "parquet": 10,
    "results": 10
  },
  "findings_per_run": [
    22,
    22,
    22,
    22,
    22,
    22,
    22,
    22,
    22,
    22
  ],
  "single_file_bundle_matches_directory": true,
  "negative_control_no_method_for_C4": [],
  "negative_control_passes": true
}
```

`value_created` is `ABSTAIN` (0 measuring methods).
`accuracy_vs_resolved_outcomes` and `value_created_correlation` remain
`null / untested`. No human-resolved validation corpus exists.

## 7 — Reproduce from a clean checkout

```bash
python3 build.py
python3 run.py
rm -f anti-slop.rl && relate clone ./store ./anti-slop.rl
python3 diagnose.py --mode published --text "..."
python3 diagnose.py --mode style --text "..."
relate -d anti-slop.rl --json --max-rows 1000 < queries/29-detector-rules.cypher
python3 verify.py && python3 test_repeat.py
```

Prerequisites: Python 3 standard library and `relate` v1.5.0 on `PATH`.
No account, signup, server, network call, API key or model is used at runtime.

---

**Status:** the video and transcript satisfy the demo requirement. The public
GitHub repository exists at https://github.com/roosiq/relate-anti-slop. No
Devpost submission has been made; that remains an explicit owner decision.
