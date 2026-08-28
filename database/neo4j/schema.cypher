// TVS Credit Sentinel — Phase 3 canonical graph schema
// Safe to run repeatedly on Neo4j 5 Community.

CREATE CONSTRAINT customer_id_unique IF NOT EXISTS
FOR (node:Customer) REQUIRE node.customerId IS UNIQUE;
CREATE CONSTRAINT application_id_unique IF NOT EXISTS
FOR (node:Application) REQUIRE node.applicationId IS UNIQUE;
CREATE CONSTRAINT device_id_unique IF NOT EXISTS
FOR (node:Device) REQUIRE node.deviceId IS UNIQUE;
CREATE CONSTRAINT mobile_id_unique IF NOT EXISTS
FOR (node:Mobile) REQUIRE node.mobileId IS UNIQUE;
CREATE CONSTRAINT bank_account_id_unique IF NOT EXISTS
FOR (node:BankAccount) REQUIRE node.accountId IS UNIQUE;
CREATE CONSTRAINT dealer_id_unique IF NOT EXISTS
FOR (node:Dealer) REQUIRE node.dealerId IS UNIQUE;
CREATE CONSTRAINT location_id_unique IF NOT EXISTS
FOR (node:Location) REQUIRE node.locationId IS UNIQUE;

CREATE INDEX application_created_at IF NOT EXISTS
FOR (node:Application) ON (node.createdAt);
CREATE INDEX device_fingerprint_hash IF NOT EXISTS
FOR (node:Device) ON (node.fingerprintHash);
CREATE INDEX dealer_code IF NOT EXISTS
FOR (node:Dealer) ON (node.dealerCode);
CREATE INDEX location_pincode IF NOT EXISTS
FOR (node:Location) ON (node.pincode);
