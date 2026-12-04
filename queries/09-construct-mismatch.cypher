MATCH (e:Example)-[:HAS_FINDING]->(f:Finding)-[:ON_CONSTRUCT]->(c:Construct)
WHERE f.status = 'hard_gap'
RETURN e.axis AS example_axis, c.name AS finding_construct, count(*) AS n
ORDER BY example_axis, finding_construct;