MATCH (m:Method {id: 'M16'})-[:USES_GUIDANCE]->(g:GuidanceRule)
WHERE g.axis = 'ambiguity'
RETURN g.kind AS kind, g.rank AS rank, g.fix AS fix, g.why AS why,
       g.good_answer AS good_answer
ORDER BY g.rank;
