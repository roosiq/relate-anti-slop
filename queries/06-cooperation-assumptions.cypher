MATCH (m:Method)-[:REQUIRES]->(a:Assumption)
RETURN m.id AS method, m.name AS name, collect(a.text) AS assumptions
ORDER BY method;