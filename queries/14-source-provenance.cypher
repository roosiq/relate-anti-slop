MATCH (s:Source)
RETURN s.provenance AS provenance, s.source_class AS source_class, count(*) AS n
ORDER BY provenance, source_class;