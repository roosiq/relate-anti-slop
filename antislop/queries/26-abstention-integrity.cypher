// Graph-level gate: ANY node carrying an abstention must never carry a numeric
// value. Label-agnostic by design so new abstaining node families are covered.
// verify.py asserts every row here has value == null and abstains == true.
MATCH (n)
WHERE n.abstains = true
RETURN labels(n)[0] AS label, n.id AS id, n.metric AS metric,
       n.value AS value, n.abstains AS abstains, n.status AS status
ORDER BY label, id;
