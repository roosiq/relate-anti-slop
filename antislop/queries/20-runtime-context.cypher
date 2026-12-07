MATCH (c:Construct {id: 'C8'})<-[:MEASURES]-(m:Method)
OPTIONAL MATCH (m)-[:LIMITED_BY]->(l:Limit)
OPTIONAL MATCH (m)-[:EVIDENCED_BY]->(s:Source)
RETURN c.name AS construct, m.id AS method, m.name AS method_name,
       collect(DISTINCT l.id) AS limits, collect(DISTINCT s.id) AS evidence
ORDER BY method;
