// What is represented in the graph, and what is deliberately excluded, with
// reasons. Exclusions are stated rather than silently omitted.
MATCH (d:Document) WITH count(d) AS n_docs
MATCH (q:Query) WITH n_docs, count(q) AS n_queries
MATCH (a:Audit) WITH n_docs, n_queries, count(a) AS n_audits
MATCH (r:Run) WITH n_docs, n_queries, n_audits, count(r) AS n_runs
UNWIND [
  'REPRESENTED: accuracy/value audits and their measured findings',
  'REPRESENTED: 5 executed user-journey runs (findings, answers, revisions, improvement checks)',
  'REPRESENTED: named Cypher queries and row counts',
  'REPRESENTED: project docs and spec records, as hashes',
  'REPRESENTED: verification and repeatability evidence',
  'EXCLUDED: build.py / run.py / diagnose.py (machinery, not anti-slop knowledge)',
  'EXCLUDED: test_*.py, diagram_*.py, make_zip.py, assets (machinery)',
  'EXCLUDED: raw draft text and raw published-page text (privacy/retention; hashes only)',
  'EXCLUDED: live capture of a real user draft at runtime (would mutate the judge-inspectable bundle and break hash reproducibility)',
  'NOTE: Document.sha256 for regenerated evidence files is a build-time snapshot; verify.py and test_repeat.py rewrite verification.json and repeatability.json after each build'
] AS line
RETURN line AS coverage, n_docs, n_queries, n_audits, n_runs
ORDER BY coverage;
