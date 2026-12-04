MATCH (m:Method)-[:MEASURES]->(c:Construct {id: 'C8'})
OPTIONAL MATCH (m)-[:LIMITED_BY]->(l:Limit)
OPTIONAL MATCH (c)-[:PART_OF]->(parent:Construct)
RETURN m.id AS method, m.name AS name, c.name AS construct,
       collect(DISTINCT l.id) AS limits, collect(DISTINCT parent.id) AS part_of
ORDER BY method;
