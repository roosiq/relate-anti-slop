MATCH (c:Construct {id: 'C7'})
OPTIONAL MATCH (m:Method)-[:MEASURES]->(c)
OPTIONAL MATCH (c)-[:CONSTRUCT_ABSTAINS_ON]->(o:OutOfScope)
WITH c, count(DISTINCT m.id) AS n_methods, collect(DISTINCT o.reason) AS abstention_reasons
RETURN c.id AS construct, c.name AS name, n_methods, abstention_reasons,
       CASE WHEN n_methods = 0 THEN 'ABSTAIN' ELSE 'MEASURED' END AS verdict
ORDER BY construct;
