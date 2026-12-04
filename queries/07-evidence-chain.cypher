MATCH (m:Method)-[:EVIDENCED_BY]->(s:Source)
RETURN m.id AS method, m.name AS name, s.id AS source, s.source_class AS source_class,
       s.provenance AS provenance, s.url AS url
ORDER BY method, source;