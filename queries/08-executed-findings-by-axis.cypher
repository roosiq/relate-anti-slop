MATCH (e:Example)-[:HAS_FINDING]->(f:Finding)-[:PRODUCED_BY]->(m:Method)
RETURN e.axis AS example_axis, f.axis AS finding_axis, f.status AS status,
       count(*) AS n
ORDER BY example_axis, finding_axis, status;