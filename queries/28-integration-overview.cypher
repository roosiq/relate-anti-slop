// Connected path: a declared pattern, the construct it sits on, and the
// Wikipedia precedent it cites. Read-only; used to prove the integration layer.
MATCH (p:Pattern)-[:ON_AXIS]->(a:Axis)
OPTIONAL MATCH (p)-[:CITED_PRECEDENT]->(pr:Precedent)
RETURN p.id AS pattern, p.axis AS axis, p.in_scope AS decision,
       a.id AS axis_id, pr.id AS precedent
ORDER BY p.id;
