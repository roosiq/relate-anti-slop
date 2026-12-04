MATCH (c:Construct)
WHERE NOT (c)<-[:MEASURES]-()
RETURN c.id AS id, c.name AS name, c.question AS question
ORDER BY id;