// Phase 3 sanity queries.  These are read-only and intentionally omit fraud-ring
// ground truth so that later feature and model work cannot use target labels.

// Expected node counts after importing the small seed (seed 42):
MATCH (node)
RETURN labels(node)[0] AS label, count(*) AS count
ORDER BY label;

// Every application is a complete seven-node transactional subgraph.
MATCH (customer:Customer)-[:SUBMITTED]->(application:Application)
OPTIONAL MATCH (application)-[:USES_DEVICE]->(device:Device)
OPTIONAL MATCH (application)-[:OWNS_MOBILE]->(mobile:Mobile)
OPTIONAL MATCH (application)-[:DISBURSED_TO]->(account:BankAccount)
OPTIONAL MATCH (application)-[:FACILITATED_BY]->(dealer:Dealer)
OPTIONAL MATCH (application)-[:LOCATED_AT]->(location:Location)
RETURN count(application) AS applications,
       count(device) AS devices,
       count(mobile) AS mobiles,
       count(account) AS bankAccounts,
       count(dealer) AS dealers,
       count(location) AS locations;

// The deterministic killer-demo applicant must be connected to another customer
// through its shared device in three hops.
MATCH (customer:Customer {customerId: 'CUS-DEMO-001'})
      -[:SUBMITTED]->(:Application)-[:USES_DEVICE]->(device:Device)
      <-[:USES_DEVICE]-(:Application)<-[:SUBMITTED]-(peer:Customer)
WHERE peer.customerId <> customer.customerId
RETURN customer.customerId AS customerId, device.deviceId AS deviceId,
       collect(DISTINCT peer.customerId) AS peerCustomerIds;
