// Rule-to-gap coverage: the executable rules bound to the reconciliation
// methods, and the declared Pattern each rule derives from. Read-only.
MATCH (m:Method {family:'gap_reconciliation'})-[br:BINDS_RULE]->(r:DetectorRule)
OPTIONAL MATCH (r)-[d:DERIVES_FROM]->(p:Pattern)
RETURN m.id AS method, m.status AS status, r.id AS rule,
       p.id AS pattern, p.in_scope AS decision, d.fidelity AS fidelity
ORDER BY method, rule, pattern;
