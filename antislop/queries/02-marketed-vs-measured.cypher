MATCH (m:Method)-[:MEASURES]->(actual:Construct)
MATCH (m)-[:MARKETED_AS]->(sold:Construct)
WHERE actual.id <> sold.id
RETURN m.id AS method, m.name AS name, actual.name AS measures,
       sold.name AS sold_as, m.family AS family
ORDER BY method;