MATCH (m:Method)
WHERE NOT (m)-[:EVIDENCED_BY]->()
RETURN m.id AS id, m.name AS name, m.executable AS executable, m.family AS family
ORDER BY id;