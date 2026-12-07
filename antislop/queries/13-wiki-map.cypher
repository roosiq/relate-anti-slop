MATCH (m:Method)-[:DOCUMENTED_IN]->(w:WikiPage)
RETURN w.file AS wiki_page, collect(m.name) AS methods
ORDER BY wiki_page;