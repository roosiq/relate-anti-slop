MATCH (m:Method)-[:ABSTAINS_ON]->(o:OutOfScope)
RETURN m.id AS method, m.name AS name, o.name AS abstains_on, o.reason AS reason
ORDER BY method, abstains_on;