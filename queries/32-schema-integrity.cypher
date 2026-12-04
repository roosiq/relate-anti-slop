// Schema integrity: every relationship type must resolve to exactly one
// (source label, target label) pair. Read-only; run.py executes it.
MATCH (a)-[r]->(b)
RETURN type(r) AS relationship, labels(a)[0] AS source,
       labels(b)[0] AS target, count(*) AS edges
ORDER BY relationship, source, target;
