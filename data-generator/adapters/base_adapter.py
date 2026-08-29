from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Any
import json
import hashlib

@dataclass
class DatasetBundle:
    customers: List[Dict[str, Any]] = field(default_factory=list)
    dealers: List[Dict[str, Any]] = field(default_factory=list)
    devices: List[Dict[str, Any]] = field(default_factory=list)
    bank_accounts: List[Dict[str, Any]] = field(default_factory=list)
    mobile_identifiers: List[Dict[str, Any]] = field(default_factory=list)
    locations: List[Dict[str, Any]] = field(default_factory=list)
    applications: List[Dict[str, Any]] = field(default_factory=list)
    loans: List[Dict[str, Any]] = field(default_factory=list)
    payments: List[Dict[str, Any]] = field(default_factory=list)
    fraud_rings: List[Dict[str, Any]] = field(default_factory=list)
    fraud_ring_members: List[Dict[str, Any]] = field(default_factory=list)

class BasePublicDatasetAdapter(ABC):
    @abstractmethod
    def transform(self, records: List[Dict[str, Any]]) -> DatasetBundle:
        """Transforms raw public records into Sentinel canonical relational & graph entities."""
        pass

    def hash_str(self, val: str) -> str:
        return hashlib.sha256(val.encode("utf-8")).hexdigest()

    def export_json(self, bundle: DatasetBundle, output_path: str) -> None:
        data = {
            "customers": bundle.customers,
            "dealers": bundle.dealers,
            "devices": bundle.devices,
            "bank_accounts": bundle.bank_accounts,
            "mobile_identifiers": bundle.mobile_identifiers,
            "locations": bundle.locations,
            "applications": bundle.applications,
            "loans": bundle.loans,
            "payments": bundle.payments,
            "fraud_rings": bundle.fraud_rings,
            "fraud_ring_members": bundle.fraud_ring_members,
        }
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def export_sql(self, bundle: DatasetBundle, output_path: str) -> None:
        statements: List[str] = [
            "-- Public Dataset Converted Seed Script for TVS Credit Sentinel",
            "SET client_encoding = 'UTF8';",
            "BEGIN;\n"
        ]

        def sql_val(v):
            if v is None: return "NULL"
            if isinstance(v, (int, float)): return str(v)
            if isinstance(v, bool): return "TRUE" if v else "FALSE"
            clean = str(v).replace("'", "''")
            return f"'{clean}'"

        for table, rows in [
            ("locations", bundle.locations),
            ("dealers", bundle.dealers),
            ("devices", bundle.devices),
            ("bank_accounts", bundle.bank_accounts),
            ("mobile_identifiers", bundle.mobile_identifiers),
            ("customers", bundle.customers),
            ("applications", bundle.applications),
            ("loans", bundle.loans),
            ("payments", bundle.payments),
            ("fraud_rings", bundle.fraud_rings),
            ("fraud_ring_members", bundle.fraud_ring_members),
        ]:
            if not rows: continue
            for row in rows:
                cols = list(row.keys())
                vals = [sql_val(row[c]) for c in cols]
                col_str = ", ".join([f'"{c}"' for c in cols])
                val_str = ", ".join(vals)
                if table == "fraud_ring_members":
                    conflict_spec = '("ring_id", "entity_type", "entity_id")'
                else:
                    conflict_spec = f'("{cols[0]}")'
                statements.append(
                    f'INSERT INTO public."{table}" ({col_str}) VALUES ({val_str}) '
                    f'ON CONFLICT {conflict_spec} DO NOTHING;'
                )

        statements.append("\nCOMMIT;\n")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(statements))

    def export_cypher(self, bundle: DatasetBundle, output_path: str) -> None:
        statements: List[str] = [
            "// Neo4j Canonical Projection for Public Dataset Ingestion",
            "// Constraints",
            "CREATE CONSTRAINT customer_id IF NOT EXISTS FOR (c:Customer) REQUIRE c.customerId IS UNIQUE;",
            "CREATE CONSTRAINT application_id IF NOT EXISTS FOR (a:Application) REQUIRE a.applicationId IS UNIQUE;",
            "CREATE CONSTRAINT device_id IF NOT EXISTS FOR (d:Device) REQUIRE d.deviceId IS UNIQUE;",
            "CREATE CONSTRAINT mobile_id IF NOT EXISTS FOR (m:Mobile) REQUIRE m.mobileId IS UNIQUE;",
            "CREATE CONSTRAINT account_id IF NOT EXISTS FOR (b:BankAccount) REQUIRE b.accountId IS UNIQUE;",
            "CREATE CONSTRAINT dealer_id IF NOT EXISTS FOR (dlr:Dealer) REQUIRE dlr.dealerId IS UNIQUE;",
            "CREATE CONSTRAINT location_id IF NOT EXISTS FOR (l:Location) REQUIRE l.locationId IS UNIQUE;\n"
        ]

        # Locations
        for loc in bundle.locations:
            statements.append(f"MERGE (l:Location {{locationId: '{loc['location_id']}'}}) SET l.pincode = '{loc.get('pincode','')}', l.state = '{loc.get('state','')}';")

        # Dealers
        for dlr in bundle.dealers:
            statements.append(f"MERGE (d:Dealer {{dealerId: '{dlr['dealer_id']}'}}) SET d.dealerName = '{dlr.get('dealer_name','')}', d.riskTier = '{dlr.get('risk_tier','LOW')}';")

        # Devices
        for dev in bundle.devices:
            statements.append(f"MERGE (d:Device {{deviceId: '{dev['device_id']}'}}) SET d.deviceModel = '{dev.get('device_model','')}', d.deviceType = '{dev.get('device_type','')}';")

        # Mobiles
        for mob in bundle.mobile_identifiers:
            statements.append(f"MERGE (m:Mobile {{mobileId: '{mob['mobile_id']}'}}) SET m.mobileNumber = '{mob.get('mobile_number','')}';")

        # BankAccounts
        for acc in bundle.bank_accounts:
            statements.append(f"MERGE (b:BankAccount {{accountId: '{acc['account_id']}'}}) SET b.accountNumber = '{acc.get('account_number','')}', b.bankName = '{acc.get('bank_name','')}';")

        # Customers
        for cust in bundle.customers:
            statements.append(f"MERGE (c:Customer {{customerId: '{cust['customer_id']}'}}) SET c.firstName = '{cust.get('first_name','')}', c.lastName = '{cust.get('last_name','')}';")

        # Applications and Relationships
        for app in bundle.applications:
            app_id = app['application_id']
            statements.append(f"MERGE (a:Application {{applicationId: '{app_id}'}}) SET a.loanType = '{app.get('loan_type','')}', a.requestedAmount = {app.get('requested_amount', 0)}, a.applicationStatus = '{app.get('application_status','PENDING')}';")
            if app.get('customer_id'):
                statements.append(f"MATCH (c:Customer {{customerId: '{app['customer_id']}'}}), (a:Application {{applicationId: '{app_id}'}}) MERGE (c)-[:SUBMITTED]->(a);")
            if app.get('device_id'):
                statements.append(f"MATCH (a:Application {{applicationId: '{app_id}'}}), (d:Device {{deviceId: '{app['device_id']}'}}) MERGE (a)-[:USES_DEVICE]->(d);")
            if app.get('mobile_id'):
                statements.append(f"MATCH (a:Application {{applicationId: '{app_id}'}}), (m:Mobile {{mobileId: '{app['mobile_id']}'}}) MERGE (a)-[:OWNS_MOBILE]->(m);")
            if app.get('bank_account_id'):
                statements.append(f"MATCH (a:Application {{applicationId: '{app_id}'}}), (b:BankAccount {{accountId: '{app['bank_account_id']}'}}) MERGE (a)-[:DISBURSED_TO]->(b);")
            if app.get('dealer_id'):
                statements.append(f"MATCH (a:Application {{applicationId: '{app_id}'}}), (d:Dealer {{dealerId: '{app['dealer_id']}'}}) MERGE (a)-[:FACILITATED_BY]->(d);")
            if app.get('location_id'):
                statements.append(f"MATCH (a:Application {{applicationId: '{app_id}'}}), (l:Location {{locationId: '{app['location_id']}'}}) MERGE (a)-[:LOCATED_AT]->(l);")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(statements))
