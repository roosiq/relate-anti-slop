MATCH (c:Construct {id:'C1'})<-[:MEASURES]-(m:Method)
OPTIONAL MATCH (m)-[:LIMITED_BY]->(l:Limit)
RETURN m.name AS method, m.executable AS executable, collect(l.text) AS limits
ORDER BY method;