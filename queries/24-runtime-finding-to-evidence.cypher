// An executed run finding, joined all the way to the evidence that justifies
// its fix. This is the connected path a flat result row cannot provide.
MATCH (rf:RunFinding)-[:APPLIES_GUIDANCE]->(gr:GuidanceRule)-[:APPLIES_TO]->(c:Construct)
MATCH (m:Method)-[:USES_GUIDANCE]->(gr)
MATCH (m)-[:MEASURES]->(c)
OPTIONAL MATCH (m)-[:LIMITED_BY]->(l:Limit)
OPTIONAL MATCH (m)-[:EVIDENCED_BY]->(s:Source)
RETURN rf.run AS run, rf.kind AS kind, rf.span AS span,
       gr.id AS guidance, c.id AS construct, m.id AS method,
       collect(DISTINCT l.id) AS limits, collect(DISTINCT s.id) AS source
ORDER BY run, kind, span
LIMIT 25;
