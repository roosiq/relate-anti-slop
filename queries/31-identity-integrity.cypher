// Identity integrity: uid is globally unique, id is unique within a label,
// and after the v1.0 id cleanup no id value is shared across labels.
MATCH (n)
RETURN count(n) AS nodes, count(DISTINCT n.uid) AS unique_uids,
       count(DISTINCT n.id) AS distinct_ids;
