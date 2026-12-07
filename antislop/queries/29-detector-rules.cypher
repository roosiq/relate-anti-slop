MATCH (m:Method)-[:USES_RULE]->(r:DetectorRule)
RETURN r.id AS id, r.kind AS kind, r.axis AS axis, r.family AS family,
       r.role AS role, r.regex AS regex, r.replacement AS replacement,
       r.rank AS rank, r.method_id AS method_id, r.source AS source
ORDER BY r.id;
