MATCH (m:Method)
WHERE m.executable = false
RETURN m.id AS id, m.name AS name, m.stage AS stage
ORDER BY id;