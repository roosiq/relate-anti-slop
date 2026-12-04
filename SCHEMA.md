# anti-slop labeled property graph — schema contract

Version 1.0 (2026-12-04). This document is the declared schema for the Relate
store. `build.py` is the executable form of this contract; `queries/31` and
`queries/32` are the read-only integrity surfaces.

## Identity

- Identity is the composite **`(label, id)`**. `id` is a label-scoped code, not
  a global key. Never issue an unlabelled `MATCH (n {id:'...'})`: use a label,
  or the global `uid`.
- **`uid`** is `label:id`, present on every node and globally unique. A
  uniqueness constraint on `uid` and an index on `id` are declared for every
  label at build time (`FAMILY_LABEL` in `build.py`).
- `build.py` fails the build on any duplicate `(label,id)` or duplicate `uid`.
- Cross-label `id` collisions were removed at the source: WikiPage ids are
  `WPxx`, Audit ids are `AUD1/AUD2`, and the two colliding Pattern ids are
  `PC10`/`PL10`.

## Node families

One label per family (`FAMILY_LABEL`): Construct, Limit, Assumption,
OutOfScope, Method, Source, ResearchStream, WikiPage, Example, Finding,
GuidanceRule, PublishedPage, ClaimFinding, Document, Query, Audit,
AuditFinding, Run, RunFinding, RunAnswer, Revision, ImprovementCheck, Pattern,
Precedent, Detector, Deployment, DetectorRule, Axis. All Method nodes share
one property set; the four gap-reconciliation methods are identified by
`family = 'gap_reconciliation'`, not by a different key set.

## Relationship types — one domain/range each

| Type | Source | Target | Meaning |
|---|---|---|---|
| `MEASURES`, `MARKETED_AS` | Method | Construct | declared vs actual construct |
| `LIMITED_BY` | Method | Limit | declared limit |
| `REQUIRES` | Method | Assumption | precondition |
| `ABSTAINS_ON` | Method | OutOfScope | method abstains on a scope |
| `CONSTRUCT_ABSTAINS_ON` | Construct | OutOfScope | construct abstains on a scope |
| `AUDIT_ABSTAINS_FOR` | Audit | Construct | audit abstains for a construct |
| `DECLARES_ABSTENTION` | Example | OutOfScope | example-level abstention |
| `EVIDENCED_BY` | Method | Source | evidence source |
| `DOCUMENTED_IN` | Method | WikiPage | wiki documentation |
| `DOCUMENTED_IN_DOC` | Method | Document | hashed document evidence |
| `AUDIT_DOCUMENTED_IN` | Audit | Document | audit source document |
| `REPORTED_BY` | Source | ResearchStream | research stream |
| `HAS_FINDING` | Example | Finding | example finding |
| `HAS_AUDIT_FINDING` | Audit | AuditFinding | audit measurement |
| `HAS_RUN_FINDING` | Run | RunFinding | executed run finding |
| `PRODUCED_BY` | Finding | Method | producing method |
| `ON_CONSTRUCT` | Finding | Construct | finding construct |
| `CLAIM_ON_CONSTRUCT` | ClaimFinding | Construct | published-claim construct |
| `ON_AXIS` | Pattern | Axis | declared pattern axis |
| `MAPS_TO` | Axis | Construct | axis→construct mapping |
| `CITED_PRECEDENT` | Pattern | Precedent | Wikipedia precedent |
| `DERIVES_FROM` | DetectorRule | Pattern | rule provenance |
| `GUARDED_BY` | DetectorRule | Pattern | negative-control guard |
| `USES_RULE` | Method | DetectorRule | runtime-loaded rule (exactly 125) |
| `BINDS_RULE` | Method | DetectorRule | governance provenance binding |
| `ADDRESSES` | Method | Pattern | gap reconciliation |
| `USES_METHOD` | Query | Method | query interrogates method |
| `EXECUTED_WITH_METHOD` | Run | Method | run used method |
| `USES_GUIDANCE`, `APPLIES_TO` | Method/GuidanceRule | GuidanceRule/Construct | ranked fixes |
| `IMPLEMENTS` | Detector | Method | implemented boundary |
| `PUBLISHES`, `EVALUATED_BY` | Deployment/PublishedPage | Document/Method | publication/evaluation |
| `INTERROGATES`, `APPLIES_GUIDANCE`, `ANSWERED_WITH`, `FILLS`, `REVISED_AS`, `CHECKED_BY`, `RECORDED_IN`, `ANSWERED_WITH` | various | various | system-of-record execution edges |

The reciprocal `EVIDENCES` (Document→Audit) duplicate was removed: traverse
`AUDIT_DOCUMENTED_IN` in either direction instead.

**Migration from v0.9**: `ABSTAINS_ON` previously also covered Construct→OutOfScope
and Audit→Construct (now `CONSTRUCT_ABSTAINS_ON`, `AUDIT_ABSTAINS_FOR`);
`DOCUMENTED_IN` also covered Document targets (now `DOCUMENTED_IN_DOC`,
`AUDIT_DOCUMENTED_IN`); `HAS_FINDING` also covered audit/run findings (now
`HAS_AUDIT_FINDING`, `HAS_RUN_FINDING`); `USES_METHOD` also covered runs (now
`EXECUTED_WITH_METHOD`); `ON_CONSTRUCT` also covered ClaimFinding (now
`CLAIM_ON_CONSTRUCT`). `USES_RULE` and `BINDS_RULE` stay separate on purpose:
merging them would make query 29 return 132 rows and break the runtime rule
count invariant.

## Derived properties (do not treat as authoritative)

`Query.row_count`, `Query.build_id`, `Document.build_id` and the scalar foreign
keys (`DetectorRule.method_id`, `Finding.doc`, `Finding.sid`,
`ClaimFinding.page`, `AuditFinding.audit`, `RunFinding.run`, `RunAnswer.run`,
`Revision.run`, `ImprovementCheck.run`) are **derived** from the corresponding
relationships and are documented here as such. `build.py` asserts zero drift
between each scalar key and its edge. Prefer the relationship in new queries.

## Abstentions

Any node with `abstains: true` must carry **no numeric `value`**. `queries/26`
is label-agnostic (`MATCH (n) WHERE n.abstains = true`) and covers AuditFinding
abstentions plus the `M22` resolved-outcome method. `M22` declares
`graph_sourced: false` explicitly. Accuracy and value created stay
`null / untested`; no held-out human review exists.

## Determinism and typing

No wall-clock timestamps: declared dates use ISO-8601 (`YYYY-MM-DD` or full
`YYYY-MM-DDTHH:MM:SSZ`), `build_id` is a content-derived SHA-256 prefix, and
`Precedent.revision` is an integer. This preserves 10/10 repeatability.

## Constraints

- Hash-only: no raw draft or published-page text in any node property.
- Runtime store is read-only; the canonical bundle is immutable at runtime.
- Constructs stay separate; negative controls are never scored as constructs.
- `C7 value_created` abstains via `O6`; no accuracy or value score is emitted.
