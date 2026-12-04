MATCH (n)
RETURN labels(n) AS labels, count(n) AS n
ORDER BY labels;