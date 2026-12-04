MATCH (m:Method)-[:LIMITED_BY]->(l:Limit)
WHERE l.id IN ['L11','L12','L13','L14','L15','L16','L17','L18','L19']
OPTIONAL MATCH (m)-[:EVIDENCED_BY]->(s:Source)
RETURN l.id AS limit, l.text AS verified_limitation, m.id AS method,
       collect(DISTINCT s.id) AS evidence_sources
ORDER BY limit, method;
