MATCH (p:PublishedPage)-[:HAS_CLAIM_FINDING]->(f:ClaimFinding)-[:CLAIM_ON_CONSTRUCT]->(c:Construct)
OPTIONAL MATCH (p)-[:EVALUATED_BY]->(m:Method)
RETURN p.slug AS page, p.sha256 AS sha256, f.kind AS kind, f.span AS span,
       c.name AS construct, m.id AS method
ORDER BY page, f.kind, f.span;
