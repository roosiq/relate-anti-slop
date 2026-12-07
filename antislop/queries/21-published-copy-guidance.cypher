MATCH (m:Method {id: 'M17'})-[:USES_GUIDANCE]->(g:GuidanceRule)
WHERE g.axis = 'published_copy'
RETURN g.kind AS kind, g.axis AS axis, g.rank AS rank, g.fix AS fix,
       g.why AS why, g.good_answer AS good_answer
ORDER BY g.rank;
