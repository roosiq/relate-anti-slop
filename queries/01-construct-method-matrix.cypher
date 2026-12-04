MATCH (c:Construct)<-[r:MEASURES]-(m:Method)
RETURN c.name AS construct, m.id AS method, m.name AS method_name,
       r.claim_strength AS claim_strength, m.executable AS executable
ORDER BY construct, method;