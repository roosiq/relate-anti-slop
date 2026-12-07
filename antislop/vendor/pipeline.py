#!/usr/bin/env python3
"""Reader-burden-as-dangling-edges: deterministic extractor + Relate store.

Mechanism: every unit of reader burden is a `Slot` node (an obligation the
writer created) that has no satisfying `FILLED_BY` edge. A document is parsed
into `Sentence` nodes; each sentence `NEEDS` slots. A missing edge is a hard
gap; an edge to a `Fill {quality:'vague'}` (e.g. "we", "soon") is a soft gap.
Findings are read back from Relate with Cypher, not recomputed from Python.

v0.2 separates the constructs. Slots carry an `axis`:
  - `burden` — unstated obligations (owner, deadline, evidence, referent,
    quantity). Only these are reported as reader burden.
  - `slop`  — surface register proxy (jargon/style). Reported separately;
    NOT counted as reader burden.
Constructs that cannot be read from the text at all (factual errors,
unreviewed output, social/reputational cost, task mismatch) are declared as
explicit `ABSTAINS_ON` nodes on the example, never scored as zero.

Fixtures are the real examples collected 2026-12-02 in
/orig-host/reader-burden/wiki/35-workplace-slop-complaints.md plus the curated
reader_burden_challenge.v1.jsonl examples. Rules are pure functions of the
input: no models, randomness, timestamps, or network.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

RULES_VERSION = "reader-burden-axes-v0.2"
RELATE = os.environ.get("RELATE_BIN", "relate")
HERE = Path(__file__).resolve().parent

# --------------------------------------------------------------------------
# Deterministic rules (mirrored in spirit from /orig-host/antemuse/worker/
# corporate-scorer.js; simplified on purpose and documented as a proxy).
# --------------------------------------------------------------------------

ACTION_VERBS = [
    "review", "approve", "decide", "ship", "launch", "send", "publish", "measure",
    "assign", "own", "deliver", "build", "create", "update", "fix", "validate",
    "verify", "coordinate", "escalate", "implement", "complete", "define",
    "document", "test", "write", "call", "handle", "improve", "increase",
    "reduce", "align", "leverage", "accelerate", "socialize", "sync", "connect",
]
CONCRETE_OWNERS = {
    "legal", "finance", "marketing", "sales", "ops", "operations", "engineering",
    "product", "design", "support", "security", "priya", "sam", "jordan", "marisol",
    "marcus", "ryan", "sarah", "alex", "morgan", "solutions",
}
WEAK_OWNERS = {"we", "i", "us", "team", "teams", "everyone", "folks", "stakeholders", "you"}
VAGUE_QUANTIFIERS = ["several", "many", "some", "various", "numerous", "multiple", "a number of"]
JARGON = [
    "leverage", "synergies", "synergy", "alignment", "aligned", "transformation roadmap",
    "time-to-value", "unlock", "unlocking", "operational efficiencies", "move the needle",
    "proof point", "socialize", "key deliverables", "going forward", "value", "ecosystem",
    "robust", "partner motion", "operating model", "accelerate",
]
VAGUE_TIMING = re.compile(r"\b(?:soon|asap|near-term|shortly|timely|quickly|eventually|going forward|in the near term)\b", re.I)
EXPLICIT_DATE = re.compile(
    r"\b(?:by|before|on|until|from|starting|after)?\s*"
    r"(?:monday|tuesday|wednesday|thursday|friday|eod|end of day|q[1-4]|"
    r"\d{1,2}/\d{1,2}|\d{4}-\d{2}-\d{2}|(?:jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec)\.?\s+\d{1,2}|"
    r"today|tomorrow|this week|next week|friday\s+\d{4}-\d{2}-\d{2})\b",
    re.I,
)
DEMONSTRATIVE_START = re.compile(r"^\s*(?:this|that|it|they|these|those)\b", re.I)
NUMERIC_CLAIM = re.compile(r"\b\d+(?:\.\d+)?%|\b(?:increase|decrease|improve|reduce)\w*\s+(?:by|to|of)?\s*\d+(?:\.\d+)?%?", re.I)
# Categories that cannot be resolved from the text of the artifact at all.
# They are declared as explicit abstentions on the example, never scored.
OUT_OF_SCOPE = {
    "factual_error": "needs a factuality verifier and domain knowledge",
    "unreviewed_process": "needs edit/send-time metadata outside the document",
    "social_cost": "a relational/reputational outcome, not a text property",
    "task_mismatch": "needs the originating request or task definition",
}
WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?|\d+(?:\.\d+)?%?", re.I)
ACTION_LANGUAGE = re.compile(r"\b(?:should|must|need to|needs to|will|please|shall)\b", re.I)
CONTENT_WORD_STOP = set("the a an and or but if then to of for with without in on at by from as is are was were be been being we you they it this that these those will would should can could may might must our your their its into across i us he she them his her not no do does did have has had".split())


def sentences(text: str):
    """Split on . ! ? followed by whitespace, plus newlines. Deterministic."""
    # Normalise line endings and collapse runs of whitespace inside a sentence,
    # but preserve sentence boundaries.
    src = text.replace("\r\n", "\n").replace("\r", "\n")
    out, start = [], 0
    for m in re.finditer(r"[.!?](?=\s|$)|\n+", src):
        piece = src[start:m.end()]
        s = re.sub(r"\s+", " ", piece).strip()
        if s:
            out.append(s)
        start = m.end()
    tail = re.sub(r"\s+", " ", src[start:]).strip()
    if tail:
        out.append(tail)
    return out


def words(s: str):
    return [w.lower() for w in WORD_RE.findall(s)]


def explicit_action_verb(s: str) -> str:
    modal = re.search(
        r"\b(?:will|should|must|need to|needs to|please|to)\s+(?:\w+\s+){0,4}(" + "|".join(ACTION_VERBS) + r")\b",
        s, re.I,
    )
    if modal:
        return modal.group(1).lower()
    owned = re.match(r"^\s*(?:\w+)\s+(?:will\s+)?(" + "|".join(ACTION_VERBS) + r")\b", s, re.I)
    return owned.group(1).lower() if owned else ""


def analyze(doc: dict) -> dict:
    doc_id = doc["id"]
    source = doc.get("sourceMaterial", "") or ""
    source_words = {w for w in words(source) if w not in CONTENT_WORD_STOP and len(w) > 3}
    graph = {
        "documents": [{
            "id": doc_id, "axis": doc.get("axis", "unlabeled"),
            "category": doc.get("category", ""), "source": doc.get("source", ""),
            "verbatim": bool(doc.get("verbatim", False)),
        }],
        "sentences": [], "slots": [], "fills": [], "abstentions": [],
    }
    reason = OUT_OF_SCOPE.get(doc.get("category", ""))
    if reason:
        graph["abstentions"].append({
            "id": f"{doc_id}.abstain.{doc['category']}", "doc": doc_id,
            "category": doc["category"], "reason": reason,
        })

    for i, text in enumerate(sentences(doc["text"])):
        sid = f"{doc_id}.s{i}"
        graph["sentences"].append({"doc": doc_id, "sid": sid, "text": text})
        wl = words(text)
        slot_seq = 0

        def slot(kind, span, rule, fill_value=None, quality="concrete", axis="burden"):
            nonlocal slot_seq
            slot_seq += 1
            slot_id = f"{sid}.{kind}.{slot_seq}"
            graph["slots"].append({
                "id": slot_id, "doc": doc_id, "sid": sid,
                "kind": kind, "span": span, "rule": rule, "axis": axis,
            })
            if fill_value is not None:
                graph["fills"].append({
                    "slot": slot_id, "value": str(fill_value), "quality": quality,
                })

        has_action = bool(explicit_action_verb(text)) or bool(ACTION_LANGUAGE.search(text))

        # owner obligation
        if has_action:
            concrete = [w for w in wl if w in CONCRETE_OWNERS]
            weak = [w for w in wl if w in WEAK_OWNERS]
            # A capitalised proper name at the start also counts as concrete.
            proper = re.match(r"^([A-Z][a-z]{2,})\s+(?:will|owns?|published|approved|sent|wrote)\b", text)
            if proper:
                concrete.append(proper.group(1).lower())
            if concrete:
                slot("owner", " ".join(sorted(set(concrete))), "action:owner_explicit", concrete[0])
            elif weak:
                slot("owner", " ".join(sorted(set(weak))), "action:owner_weak", weak[0], "vague")
            else:
                slot("owner", "<unstated>", "action:owner_missing")

        # deadline obligation
        if has_action:
            date = EXPLICIT_DATE.search(text)
            vague = VAGUE_TIMING.search(text)
            if date:
                slot("deadline", date.group(0).strip(), "action:date_explicit", date.group(0).strip())
            elif vague:
                slot("deadline", vague.group(0), "action:date_vague", vague.group(0), "vague")
            else:
                slot("deadline", "<unstated>", "action:date_missing")

        # evidence obligation for numeric / outcome claims
        if NUMERIC_CLAIM.search(text):
            content = {w for w in wl if w not in CONTENT_WORD_STOP and len(w) > 3}
            overlap = sorted(content & source_words)
            if len(overlap) >= 2:
                slot("evidence", ",".join(overlap[:4]), "claim:token_overlap_proxy", ",".join(overlap[:4]))
            else:
                slot("evidence", "<unstated>", "claim:no_source_support")

        # referent obligation for demonstrative openings
        opening = DEMONSTRATIVE_START.search(text)
        if opening:
            slot("referent", opening.group(0).strip(), "reference:unresolved_opening")

        # quantity obligation for vague quantifiers
        for q in VAGUE_QUANTIFIERS:
            if re.search(r"\b" + re.escape(q) + r"\b", text, re.I):
                explicit_num = re.search(r"\b(?:three|four|five|six|two|\d+)\s+\w+", text, re.I)
                if explicit_num:
                    slot("quantity", q, "quantity:has_explicit_count", explicit_num.group(0))
                else:
                    slot("quantity", q, "quantity:unresolved")

        # Surface register proxy — DECLARED PROXY, not a burden construct.
        # A fixed surface-word table is admissible only as plumbing in a
        # repeatability test; it is kept on the `slop` axis and out of every
        # burden aggregate. Grammatical replacement would be POS/morphology.
        for term in JARGON:
            if re.search(r"\b" + re.escape(term) + r"\b", text, re.I):
                slot("gloss", term, "slop:surface_register_declared_proxy", axis="slop")

    return graph


# --------------------------------------------------------------------------
# Relate I/O
# --------------------------------------------------------------------------

BUILD_CYPHER = """UNWIND $g.documents AS d CREATE (:Document {id:d.id, axis:d.axis, category:d.category, source:d.source, verbatim:d.verbatim});
UNWIND $g.sentences AS s MATCH (d:Document {id:s.doc}) CREATE (n:Sentence {doc:s.doc, sid:s.sid, text:s.text}), (d)-[:HAS_SENTENCE]->(n);
UNWIND $g.slots AS k MATCH (n:Sentence {sid:k.sid}) CREATE (sl:Slot {id:k.id, doc:k.doc, sid:k.sid, kind:k.kind, span:k.span, rule:k.rule, axis:k.axis}), (n)-[:NEEDS]->(sl);
UNWIND $g.fills AS f MATCH (sl:Slot {id:f.slot}) CREATE (v:Fill {value:f.value, quality:f.quality}), (sl)-[:FILLED_BY]->(v);
UNWIND $g.abstentions AS a MATCH (d:Document {id:a.doc}) CREATE (o:OutOfScope {id:a.id, category:a.category, reason:a.reason}), (d)-[:ABSTAINS_ON]->(o);
"""

# Burden axis ONLY. Surface register / style is deliberately excluded.
DANGLING_CYPHER = """MATCH (n:Sentence)-[:NEEDS]->(sl:Slot)
WHERE sl.axis = 'burden' AND NOT (sl)-[:FILLED_BY]->()
RETURN sl.doc AS doc, sl.sid AS sid, sl.kind AS kind, sl.span AS span, sl.rule AS rule
ORDER BY doc, sid, kind, span, rule;
"""

# Slop-likeness axis: surface register proxy, reported separately.
SLOP_CYPHER = """MATCH (n:Sentence)-[:NEEDS]->(sl:Slot)
WHERE sl.axis = 'slop' AND NOT (sl)-[:FILLED_BY]->()
RETURN sl.doc AS doc, sl.sid AS sid, sl.kind AS kind, sl.span AS span, sl.rule AS rule
ORDER BY doc, sid, kind, span, rule;
"""

# Explicit abstentions: constructs that cannot be read from the text.
ABSTAIN_CYPHER = """MATCH (d:Document)-[:ABSTAINS_ON]->(o:OutOfScope)
RETURN d.id AS doc, d.axis AS axis, d.category AS category, o.reason AS reason
ORDER BY doc, category;
"""

EXAMPLES_CYPHER = """MATCH (d:Document)
RETURN d.id AS doc, d.axis AS axis, d.category AS category, d.source AS source, d.verbatim AS verbatim
ORDER BY doc;
"""

SOFT_CYPHER = """MATCH (n:Sentence)-[:NEEDS]->(sl:Slot)-[:FILLED_BY]->(f:Fill)
WHERE sl.axis = 'burden' AND f.quality = 'vague'
RETURN sl.doc AS doc, sl.sid AS sid, sl.kind AS kind, sl.span AS span, f.value AS value, f.quality AS quality, sl.rule AS rule
ORDER BY doc, sid, kind, span, rule;
"""

UNORDERED_CYPHER = """MATCH (n:Sentence)-[:NEEDS]->(sl:Slot)
WHERE sl.axis = 'burden' AND NOT (sl)-[:FILLED_BY]->()
RETURN sl.doc AS doc, sl.sid AS sid, sl.kind AS kind, sl.span AS span, sl.rule AS rule;
"""


def _relate(args, stdin=None, raw=False):
    proc = subprocess.run(
        [RELATE] + args, input=stdin, text=True, capture_output=True,
        cwd=str(HERE), timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"relate exit {proc.returncode}: {proc.stderr.strip()}\n{proc.stdout[:500]}")
    objs = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        objs.append(json.loads(line))
    if raw:
        return objs
    return [o.get("data", []) for o in objs]


def build_store(store: Path, graph: dict):
    gfile = store.parent / "graph.json"
    gfile.write_text(json.dumps(graph, sort_keys=True, separators=(",", ":")), encoding="utf-8")
    store.mkdir(parents=True, exist_ok=True)
    _relate([
        "-d", str(store), "--fetch-params", f"g=file://{gfile}", "--json", "query",
    ], stdin=BUILD_CYPHER)


def query_store(store: Path, cypher: str):
    out = _relate(["-d", str(store), "--json", "query"], stdin=cypher)
    return out[0] if out else []


def store_info(store: Path):
    objs = _relate(["info", "-d", str(store), "--json"], raw=True)
    return objs[0] if objs else {}


def canonical_findings(rows):
    return [
        {"doc": r["doc"], "sid": r["sid"], "kind": r["kind"], "span": r["span"], "rule": r["rule"]}
        for r in rows
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="fresh output directory")
    ap.add_argument("--fixtures", default=str(HERE / "fixtures.json"))
    args = ap.parse_args()

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    fixtures = json.loads(Path(args.fixtures).read_text(encoding="utf-8"))
    graphs = [analyze(d) for d in fixtures["documents"]]
    merged = {k: [item for g in graphs for item in g[k]]
              for k in ("documents", "sentences", "slots", "fills", "abstentions")}
    # Canonical ordering must not depend on fixture order.
    for key in merged:
        merged[key].sort(key=lambda x: json.dumps(x, sort_keys=True))

    # Expected gaps computed directly from the rule engine, split by axis.
    filled = {f["slot"] for f in merged["fills"]}
    keyfn = lambda x: (x["doc"], x["sid"], x["kind"], x["span"], x["rule"])
    def gaps(axis):
        rows = [
            {"doc": s["doc"], "sid": s["sid"], "kind": s["kind"], "span": s["span"], "rule": s["rule"]}
            for s in merged["slots"] if s["axis"] == axis and s["id"] not in filled
        ]
        rows.sort(key=keyfn)
        return rows
    expected_burden, expected_slop = gaps("burden"), gaps("slop")

    store = out / "store"
    build_store(store, merged)
    rows = query_store(store, DANGLING_CYPHER)
    slop_rows = query_store(store, SLOP_CYPHER)
    soft = query_store(store, SOFT_CYPHER)
    abstain = query_store(store, ABSTAIN_CYPHER)
    examples = query_store(store, EXAMPLES_CYPHER)
    info = store_info(store)

    # Per-example axis dissociation, computed from Relate query results.
    from collections import Counter
    nb = Counter(r["doc"] for r in rows)
    ns = Counter(r["doc"] for r in slop_rows)
    na = Counter(r["doc"] for r in abstain)
    summary = []
    for e in examples:
        summary.append({
            "doc": e["doc"], "axis": e["axis"], "category": e["category"],
            "burden_gaps": nb.get(e["doc"], 0), "slop_signals": ns.get(e["doc"], 0),
            "abstentions": na.get(e["doc"], 0),
        })
    by_axis = {}
    for e in summary:
        a = by_axis.setdefault(e["axis"], {"n": 0, "burden_gaps": 0, "slop_signals": 0,
                                          "abstentions": 0, "zero_burden": 0})
        a["n"] += 1
        a["burden_gaps"] += e["burden_gaps"]
        a["slop_signals"] += e["slop_signals"]
        a["abstentions"] += e["abstentions"]
        if e["burden_gaps"] == 0:
            a["zero_burden"] += 1

    (out / "findings.json").write_text(json.dumps(expected_burden, indent=2, sort_keys=True), encoding="utf-8")
    (out / "relate_findings.json").write_text(json.dumps(canonical_findings(rows), indent=2, sort_keys=True), encoding="utf-8")
    (out / "slop_signals.json").write_text(json.dumps(canonical_findings(slop_rows), indent=2, sort_keys=True), encoding="utf-8")
    (out / "soft_gaps.json").write_text(json.dumps(soft, indent=2, sort_keys=True), encoding="utf-8")
    (out / "abstentions.json").write_text(json.dumps(abstain, indent=2, sort_keys=True), encoding="utf-8")
    (out / "axis_summary.json").write_text(json.dumps({"per_example": summary, "by_axis": by_axis}, indent=2, sort_keys=True), encoding="utf-8")
    (out / "info.json").write_text(json.dumps(info, indent=2, sort_keys=True), encoding="utf-8")
    (out / "rules.json").write_text(json.dumps({"version": RULES_VERSION}, indent=2), encoding="utf-8")

    print(json.dumps({
        "rules_version": RULES_VERSION,
        "documents": len(merged["documents"]),
        "sentences": len(merged["sentences"]),
        "slots": len(merged["slots"]),
        "fills": len(merged["fills"]),
        "abstention_nodes": len(merged["abstentions"]),
        "burden_gaps_python": len(expected_burden),
        "burden_gaps_relate": len(rows),
        "slop_signals_python": len(expected_slop),
        "slop_signals_relate": len(slop_rows),
        "soft_gaps_relate": len(soft),
        "abstentions_relate": len(abstain),
        "burden_match": canonical_findings(rows) == expected_burden,
        "slop_match": canonical_findings(slop_rows) == expected_slop,
        "by_axis": by_axis,
        "info": info,
    }, indent=2))


if __name__ == "__main__":
    main()
