MATCH (e:Example)-[:DECLARES_ABSTENTION]->(o:OutOfScope)
RETURN e.id AS example, e.category AS category, o.name AS abstains_on
ORDER BY example;