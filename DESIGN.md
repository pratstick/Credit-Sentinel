# TVS Credit Sentinel

## Real-Time Graph Intelligence for Proactive Lending Fraud Detection

> **Challenge selected:** TVS Credit e.P.I.C. 8 — IT Case Study  
> **Chosen problem:** **(e) Swarm Intelligence Lending Network**  
> **Primary goal:** Detect hidden relationships and emerging fraud ecosystems across lending entities before fraud becomes a portfolio-level loss.

---

## 1. Executive Summary

TVS Credit's case study asks teams to create an AI-driven collective-intelligence platform that can continuously learn and identify hidden relationships across:

- Loan applications
- Device fingerprints
- Dealer networks
- Bank accounts
- Mobile numbers
- Locations
- Guarantors
- Payment behaviours

The proposed solution is **TVS Credit Sentinel**: a real-time fraud-intelligence platform that combines:

1. **Rule-based risk signals**
2. **Graph-based relationship intelligence**
3. **Machine-learning anomaly/risk scoring**
4. **Explainable risk decisions**
5. **Real-time alerts**
6. **Investigator-facing network visualisation**

The core product idea is:

> Traditional lending asks **"Is this borrower risky?"**  
> Sentinel asks **"Is this borrower connected to a risky ecosystem?"**

This makes the solution especially suited to coordinated fraud, synthetic relationships, repeat-device applications, suspicious dealer clusters, mule accounts, and rapidly forming fraud rings.

---

## 2. Why This Problem Was Chosen

### Recommended problem ranking

| Problem | Online-only feasibility | System-design depth | Demo potential | Recommended |
|---|---:|---:|---:|---:|
| **E — Swarm Intelligence Lending Network** | Excellent | Excellent | Excellent | **#1** |
| D — Alternative Data Credit Engine | Excellent | Excellent | Excellent | #2 |
| G — Merchant & Product Risk Engine | Excellent | Very Good | Excellent | #3 |
| B — Machine-Generated Trust | Excellent | Excellent | Very Good | #4 |
| A — Collections Early Warning | Excellent | Very Good | Good | #5 |
| F — Financial Resilience Score | Excellent | Very Good | Very Good | #6 |
| C — Smart Lending Decision Hub | Good | Excellent | Excellent | #7 |

### Why E is the preferred choice

The case explicitly describes hidden relationships across many entity types. That naturally maps to a **graph problem**, rather than a standalone classification model.

It also supports an end-to-end engineering demo without requiring access to TVS Credit's proprietary production data. The prototype can use:

- Publicly available information for domain assumptions
- Public datasets where appropriate
- Synthetic lending data
- Programmatically generated fraud rings
- Simulated real-time events
- Open-source graph/ML technologies

The project therefore remains **fully online** and does not depend on physically visiting a retailer.

The case says a retailer visit *may* be required to understand the existing process; it is not specified as a mandatory Round 2 deliverable. Round 2 explicitly asks for a solution/framework/proof of concept and optionally prototype screens/wireframes, while Round 3 requires a working/live demo and code walkthrough.

---

# 3. Product Vision

## Product name

**TVS Credit Sentinel**

### Tagline

**From Credit Scoring to Credit Network Intelligence**

### One-line pitch

> A real-time graph-based lending intelligence platform that discovers hidden borrower, device, dealer, account and location relationships and converts them into explainable fraud-risk signals before coordinated fraud scales.

---

# 4. Problem Definition

Traditional credit-risk systems usually focus heavily on the individual application:

```text
Applicant
   |
   +--> Credit history
   +--> Income
   +--> Repayment history
   +--> Bureau score
   |
   +--> Risk score
   |
   +--> Decision
```

A coordinated fraud network can bypass this because several applicants may look individually plausible.

Example:

```text
Applicant A ---- Device D17 ---- Applicant B
      |                              |
   Mobile M1                      Dealer X
      |                              |
   Bank A1 ---------------------- Applicant C
```

Each applicant may have an acceptable individual score.

The network, however, may be suspicious.

Sentinel therefore adds **relationship intelligence** on top of normal borrower-level signals.

---

# 5. Core Use Cases

## UC-1: New application risk evaluation

A new loan application arrives.

Sentinel:

1. Validates the application.
2. Resolves entities.
3. Checks direct risk signals.
4. Traverses the applicant's graph neighbourhood.
5. Calculates graph-derived features.
6. Runs fraud rules.
7. Runs ML/anomaly scoring.
8. Produces a unified risk score.
9. Explains the top reasons.
10. Returns an action:
   - Approve
   - Review
   - Decline

---

## UC-2: Emerging fraud-ring detection

Sentinel periodically analyses the graph to identify:

- Dense communities
- Shared devices
- Reused accounts
- Repeated guarantors
- Abnormal dealer clusters
- Geographic concentrations
- Rapid application bursts

Potential networks become investigation alerts.

---

## UC-3: Investigator investigation

An investigator opens an alert and sees:

```text
Fraud Ring #FR-001

23 applicants
4 shared devices
7 mobile identifiers
3 bank accounts
2 dealers
1 geographic cluster

Estimated exposure: ₹18.4 lakh
```

The investigator can expand the network and inspect why the cluster was flagged.

---

## UC-4: Explainable application decision

For every risk decision:

```text
Risk Score: 87/100
Decision: REVIEW

Reasons:
+26 shared device with multiple applicants
+18 suspicious mobile reuse
+15 linked high-risk dealer
+12 dense local network
+10 common guarantor
+06 abnormal application velocity
```

The actual weights and thresholds must be derived from experiments and configuration rather than fabricated for presentation.

---

# 6. Target Architecture

```text
                         ┌────────────────────────────┐
                         │       Data Sources         │
                         │                            │
                         │ Loan applications          │
                         │ Device fingerprints        │
                         │ Mobile numbers             │
                         │ Bank accounts              │
                         │ Dealer information         │
                         │ Locations                  │
                         │ Guarantors                 │
                         │ Payment behaviour         │
                         └─────────────┬──────────────┘
                                       |
                                       v
                         ┌────────────────────────────┐
                         │      API / Ingestion Layer  │
                         │                            │
                         │ REST APIs                  │
                         │ Validation                 │
                         │ Deduplication              │
                         │ Entity resolution          │
                         │ Event publishing           │
                         └─────────────┬──────────────┘
                                       |
                        ┌──────────────┴───────────────┐
                        |                              |
                        v                              v
              ┌──────────────────┐          ┌──────────────────┐
              │   PostgreSQL     │          │      Neo4j       │
              │                  │          │                  │
              │ applications     │          │ Customer         │
              │ loans            │          │ Device           │
              │ payments         │          │ Mobile           │
              │ decisions        │          │ Bank Account     │
              │ alerts           │          │ Dealer           │
              │ audit logs       │          │ Location         │
              └────────┬─────────┘          │ Guarantor        │
                       |                    └────────┬─────────┘
                       |                             |
                       └──────────────┬──────────────┘
                                      v
                         ┌────────────────────────────┐
                         │   Risk Intelligence Layer  │
                         │                            │
                         │ Rule Engine                │
                         │ Graph Features             │
                         │ Community Detection        │
                         │ Link Analysis              │
                         │ Anomaly Detection          │
                         │ ML Risk Model              │
                         └─────────────┬──────────────┘
                                       |
                                       v
                         ┌────────────────────────────┐
                         │       Risk Engine           │
                         │                            │
                         │ Risk score 0–100           │
                         │ Risk classification        │
                         │ Fraud ring association     │
                         │ Explanation                │
                         │ Recommended action         │
                         └─────────────┬──────────────┘
                                       |
                       ┌───────────────┴────────────────┐
                       v                                v
              ┌───────────────────┐          ┌───────────────────┐
              │ Risk Decision API │          │ Alert / Event Bus │
              └─────────┬─────────┘          └─────────┬─────────┘
                        |                              |
                        v                              v
              ┌───────────────────┐          ┌───────────────────┐
              │ Web Dashboard     │          │ Investigator Queue│
              └───────────────────┘          └───────────────────┘
```

---

# 7. Recommended Technology Stack

## Frontend

- Next.js / React
- TypeScript
- Tailwind CSS
- Graph visualisation library such as Cytoscape.js or React Flow
- Responsive desktop-first investigation console

## Backend

- Java 21+
- Spring Boot
- Spring Web
- Spring Data JPA
- Spring Security where required
- REST APIs
- Kafka-compatible event abstraction where streaming is demonstrated

## Transaction database

**PostgreSQL**

Use it for:

- Customers
- Applications
- Loans
- Payments
- Risk decisions
- Alerts
- Audit logs
- Configuration

## Graph database

**Neo4j**

Use it for:

- Entity relationships
- Graph traversal
- Relationship pattern queries
- Fraud-ring investigation
- Connected components/community analysis

## ML / analytics service

**Python + FastAPI**

Recommended libraries:

- pandas
- NumPy
- scikit-learn
- XGBoost or LightGBM
- NetworkX
- Pydantic

The ML service does not need to be a separate production deployment in the first MVP. It can begin as a local service/module and be split later if justified.

## Cache

**Redis**

Use where useful for:

- Recent risk decisions
- Hot entity features
- Short-lived investigation results
- Idempotency keys
- Rate-limiting support

## Infrastructure

- Docker / Docker Compose
- GitHub
- Managed PostgreSQL if desired
- Neo4j AuraDB or local Neo4j
- Cloud deployment for final demo if practical

---

# 8. Why Two Databases?

## PostgreSQL

The relational database remains the system of record for transactional entities.

Typical queries:

```sql
SELECT * FROM loan_application WHERE application_id = ?;
```

```sql
SELECT * FROM payment
WHERE customer_id = ?
ORDER BY payment_date DESC;
```

## Neo4j

Graph queries answer relationship-heavy questions:

> "Show suspicious paths connecting this applicant to risky entities within 2–3 hops."

Example conceptual model:

```text
(Customer)
   |
   +--USES------>(Device)
   |
   +--OWNS------>(Mobile)
   |
   +--USES------>(BankAccount)
   |
   +--APPLIED--->(Loan)
   |
   +--VISITED--->(Dealer)
   |
   +--LOCATED--->(Location)
   |
   +--GUARANTOR->(Customer)
```

The key design argument is not "graphs are fashionable"; it is that the dominant fraud-investigation workload is relationship traversal and pattern discovery.

---

# 9. Graph Data Model

## Nodes

```text
Customer
Application
Loan
Device
Mobile
BankAccount
Dealer
Location
Guarantor
Payment
```

## Relationships

```text
CUSTOMER -[SUBMITTED]-> APPLICATION
CUSTOMER -[HAS_LOAN]-> LOAN
CUSTOMER -[USES]-> DEVICE
CUSTOMER -[OWNS]-> MOBILE
CUSTOMER -[USES]-> BANK_ACCOUNT
CUSTOMER -[APPLIED_AT]-> DEALER
CUSTOMER -[LOCATED_AT]-> LOCATION
CUSTOMER -[GUARANTOR_FOR]-> CUSTOMER
LOAN -[HAS_PAYMENT]-> PAYMENT
APPLICATION -[FOR]-> LOAN
DEVICE -[USED_BY]-> CUSTOMER
DEALER -[FACILITATED]-> APPLICATION
BANK_ACCOUNT -[ASSOCIATED_WITH]-> CUSTOMER
```

Avoid unnecessarily storing duplicate edges if a more canonical relationship can represent the same fact.

---

# 10. PostgreSQL Schema — MVP

## customer

```text
customer_id
full_name
date_of_birth
phone_hash
created_at
```

## application

```text
application_id
customer_id
dealer_id
loan_type
requested_amount
application_status
created_at
```

## loan

```text
loan_id
application_id
principal_amount
interest_rate
tenure
disbursement_date
status
```

## payment

```text
payment_id
loan_id
amount
due_date
paid_date
status
```

## device

```text
device_id
device_fingerprint_hash
first_seen_at
last_seen_at
```

## dealer

```text
dealer_id
dealer_name
location_id
created_at
```

## risk_decision

```text
decision_id
application_id
risk_score
risk_level
decision
model_version
created_at
```

## alert

```text
alert_id
alert_type
severity
entity_id
status
risk_score
created_at
assigned_to
```

## audit_log

```text
audit_id
entity_type
entity_id
action
actor
metadata
created_at
```

The exact schema may evolve during implementation.

---

# 11. Fraud Intelligence Pipeline

## Stage 1 — Ingestion

Input:

```json
{
  "applicationId": "APP-10482",
  "customerId": "CUS-8271",
  "deviceId": "DEV-883",
  "mobileId": "MOB-7821",
  "bankAccountId": "ACC-29",
  "dealerId": "DEALER-57",
  "locationId": "LOC-12",
  "requestedAmount": 120000
}
```

---

## Stage 2 — Validation

Validate:

- Required fields
- Data types
- Identifier formats
- Duplicate application IDs
- Timestamp consistency
- Amount ranges

Reject malformed events.

---

## Stage 3 — Entity resolution

Normalize identifiers.

Examples:

```text
phone number
device fingerprint
bank account identifier
dealer identifier
location
```

Use consistent canonical IDs so that the graph does not create false duplicates.

Sensitive identifiers should be tokenized/hashed in the demonstration dataset.

---

# 12. Risk Engine

The recommended architecture is a hybrid engine:

```text
                 New application
                        |
             ┌──────────┼───────────┐
             v          v           v
          Rules      Graph ML     Behaviour
             |          |           |
             └──────────┼───────────┘
                        v
                 Feature vector
                        |
                        v
                    ML model
                        |
                        v
                 Risk score 0–100
                        |
                        v
              Explainability layer
                        |
                        v
              Approve / Review / Decline
```

---

# 13. Layer 1 — Rules

Initial examples:

```text
same device used by > N customers
same mobile identifier linked to > N applications
same bank account associated with multiple unrelated identities
high application velocity
dealer connected to abnormal number of suspicious applications
customer connected to previously flagged entities
```

Rules should be configurable.

Do not hard-code business thresholds throughout the codebase.

Example:

```yaml
rules:
  sharedDevice:
    threshold: 5
    score: 26

  sharedMobile:
    threshold: 3
    score: 18

  suspiciousDealer:
    score: 15
```

These numbers are placeholders until validated experimentally.

---

# 14. Layer 2 — Graph Features

Candidate features:

```text
degree centrality
number of unique neighbours
shared-device count
shared-mobile count
shared-bank-account count
high-risk-neighbour count
distance to known fraud
dealer risk ratio
network density
application velocity
connected-component size
community membership
```

Potential graph risk signals:

```text
Applicant -> Device -> Other applicants
Applicant -> Dealer -> suspicious applications
Applicant -> Bank Account -> multiple identities
Applicant -> Guarantor -> high-risk customers
Applicant -> Location -> anomalous cluster
```

---

# 15. Layer 3 — Machine Learning

### MVP recommendation

Start with:

- XGBoost / LightGBM for supervised classification when labelled synthetic data exists
- Isolation Forest for anomaly detection
- NetworkX for graph feature generation

Do not start with a complex GNN unless the basic pipeline is already working.

A GNN can be a future extension, not an MVP requirement.

---

# 16. Explainable Risk Score

The final model should output:

```text
risk_score
risk_level
decision
top_risk_factors
connected_entities
model_version
timestamp
```

Example:

```json
{
  "riskScore": 87,
  "riskLevel": "HIGH",
  "decision": "REVIEW",
  "riskFactors": [
    {
      "factor": "SHARED_DEVICE",
      "contribution": 26
    },
    {
      "factor": "SHARED_MOBILE",
      "contribution": 18
    },
    {
      "factor": "HIGH_RISK_DEALER",
      "contribution": 15
    }
  ]
}
```

Important:

> Never claim model accuracy, precision, recall, or latency numbers until those measurements are actually produced by the implementation.

---

# 17. Synthetic Data Strategy

Because proprietary TVS customer data is unavailable, create a synthetic lending ecosystem.

Example target scale for demonstration:

```text
100,000 customers
40,000 devices
70,000 mobile identifiers
50,000 bank accounts
2,000 dealers
10,000 locations
200,000 applications
500,000 payments/transactions
```

The first MVP can use a much smaller subset.

The objective is not realistic absolute population size; it is a realistic relationship structure.

---

# 18. Inject Known Fraud Rings

Synthetic generation should create known ground truth.

Example:

```text
Fraud Ring FR-001

35 applicants
4 devices
7 mobile identifiers
3 bank accounts
2 dealers
1 geographic cluster
```

Store the ground-truth ring label separately.

This lets the team evaluate the model honestly.

For example:

```text
Actual fraud rings:       20
Detected fraud rings:    measured
Precision:               measured
Recall:                  measured
False positive rate:     measured
```

The values belong in the presentation only after running the experiment.

---

# 19. Real-Time Architecture

The case asks for proactive detection, so the final system should demonstrate event-driven processing.

```text
Loan application
      |
      v
API Gateway
      |
      v
Event stream / queue
      |
      +-------> PostgreSQL
      |
      +-------> Graph updater
                     |
                     v
                Feature service
                     |
                     v
                 Risk engine
                     |
              ┌──────┴───────┐
              v              v
         Risk decision     Alert
              |              |
              v              v
         Loan workflow   Investigator
```

---

# 20. Synchronous vs Asynchronous Processing

Do not perform every expensive graph analysis inside the request path.

## Synchronous

Use for:

- Basic validation
- Direct rule checks
- Cached graph features
- Immediate risk decision

Target architecture can aim for low-latency decisioning, but the exact target must be measured.

## Asynchronous

Use for:

- Deep graph traversal
- Community detection
- Periodic network analysis
- Fraud-ring discovery
- Heavy ML jobs
- Backfills

This gives the system a credible scalability story.

---

# 21. APIs

## Create application

```http
POST /api/v1/applications
```

## Evaluate application

```http
POST /api/v1/risk/evaluate
```

Request:

```json
{
  "applicationId": "APP-10482"
}
```

Response:

```json
{
  "applicationId": "APP-10482",
  "riskScore": 87,
  "riskLevel": "HIGH",
  "decision": "REVIEW",
  "ringIds": ["FR-001"],
  "riskFactors": []
}
```

## Get application risk

```http
GET /api/v1/applications/{applicationId}/risk
```

## Get graph neighbourhood

```http
GET /api/v1/entities/{entityType}/{entityId}/network?depth=2
```

## Get alerts

```http
GET /api/v1/alerts
```

## Get alert details

```http
GET /api/v1/alerts/{alertId}
```

## Get fraud ring

```http
GET /api/v1/fraud-rings/{ringId}
```

## Explain decision

```http
GET /api/v1/applications/{applicationId}/explanation
```

The exact API design may evolve during implementation.

---

# 22. Frontend Screens

Only build the screens that demonstrate the core value.

## Screen 1 — Executive dashboard

Show:

```text
Applications today
High-risk applications
Active fraud rings
Amount at risk
Risk trend
Top suspicious dealers
Top connected entities
```

---

## Screen 2 — Application investigation

```text
Application #10482

Risk Score: 87/100
Decision: REVIEW

Top signals:
██████████ Shared device
████████   Suspicious dealer
███████    Reused account
█████      Geographic cluster
```

Actions:

```text
[Investigate Network]
[View Explanation]
[Assign Investigation]
```

---

## Screen 3 — Network graph

Interactive graph.

Example:

```text
             Dealer 57
             /   |   \
            /    |    \
         A104   A9182  A10123
           |      |      |
        DEV883  DEV883  DEV883
           |      |      |
         Bank1  Bank2   Bank3
```

Users should be able to:

- Expand nodes
- Collapse branches
- Click entities
- View entity details
- Highlight suspicious edges
- Filter relationship types
- Jump to related applications

---

## Screen 4 — Investigation queue

Example:

```text
Alert #4812
Possible coordinated fraud ring

23 connected applicants
4 shared devices
2 dealers
₹18.4L exposure

Severity: HIGH

[Investigate]
```

---

# 23. Killer Demo Flow

The final live demo should be story-driven.

### Step 1 — Show an apparently normal application

```text
Applicant: Rahul Kumar
Loan: ₹1,20,000
Credit score: 746
Initial risk: LOW
```

### Step 2 — Submit it

The backend receives the event.

### Step 3 — Sentinel discovers relationships

```text
Shared device
Shared mobile
Common dealer
Shared account relationship
Geographic concentration
```

### Step 4 — Risk score changes

```text
Traditional / direct risk: low
Network fraud risk: high

Final: 87/100
Action: REVIEW
```

### Step 5 — Click "Investigate Network"

Graph expands into a fraud ecosystem.

### Step 6 — Show explanation

```text
+ Shared device
+ Reused mobile
+ High-risk dealer connection
+ Common guarantor
+ Application velocity
```

### Step 7 — Create alert

```text
Potential fraud ring detected.
```

### Step 8 — Investigator workflow

Assign the alert and show its status changing.

This produces a complete product story instead of a model notebook.

---

# 24. System-Design Discussion

The solution must be explainable as a system-design interview.

## Scalability

Potential architecture:

```text
Load Balancer
       |
  ┌────┼────┐
Risk-1 Risk-2 Risk-3
```

Scale API/risk workers horizontally.

Separate:

- Ingestion
- Risk evaluation
- Graph processing
- Batch analytics
- Alerting

---

## Availability

Use:

- Multiple backend instances
- Managed databases where appropriate
- Retry policies
- Idempotent event processing
- Dead-letter queues
- Graceful degradation

If graph analysis is unavailable, basic rule-based checks can still operate where the architecture supports it.

---

## Consistency

Financial transaction data requires stronger consistency.

Risk analytics can tolerate asynchronous propagation depending on the workflow.

Explain the distinction between:

```text
transactional source of truth
vs.
analytical fraud graph
```

---

## Idempotency

Every event should have an idempotency key.

Example:

```text
event_id = UUID
```

Repeated delivery must not create duplicate relationships or duplicate financial records.

---

## Failure handling

Examples:

```text
Graph database unavailable
    -> use cached/direct risk signals
    -> queue graph update
    -> retry

ML service unavailable
    -> fallback risk rules
    -> record degraded mode

Kafka/event stream unavailable
    -> transactional outbox / retry mechanism
```

The exact implementation can use a simpler fallback for MVP, but the architecture should demonstrate the production approach.

---

# 25. Security and Privacy

Even for a synthetic prototype, design as if the system handles sensitive financial information.

Requirements:

- Encrypt data in transit
- Avoid storing raw sensitive identifiers unnecessarily
- Hash/tokenize identifiers in demo data
- Role-based access for investigators
- Audit important actions
- Do not expose bank/phone information unnecessarily
- Do not use real customer data
- Keep secrets in environment variables
- Never commit credentials

Potential roles:

```text
RISK_ANALYST
INVESTIGATOR
ADMIN
VIEWER
```

---

# 26. Observability

Track:

```text
API latency
risk-engine latency
event-processing lag
graph query latency
model inference latency
error rate
alert generation rate
fraud-ring detection metrics
```

Useful logs:

```text
application_received
risk_evaluation_started
risk_evaluation_completed
alert_created
investigation_assigned
```

Use correlation IDs:

```text
X-Request-ID
```

---

# 27. Testing Strategy

## Unit tests

Test:

- Rule calculations
- Risk aggregation
- Feature generation
- Input validation
- Decision thresholds

## Integration tests

Test:

```text
API -> PostgreSQL
API -> Neo4j
API -> ML service
Event -> risk engine
```

## ML tests

Evaluate:

- Precision
- Recall
- F1
- ROC-AUC where appropriate
- False-positive rate
- Fraud-ring discovery quality

The exact metrics depend on the generated dataset.

## End-to-end test

Test:

```text
Create application
    -> ingest event
    -> update graph
    -> evaluate risk
    -> generate explanation
    -> create alert
    -> investigator views network
```

---

# 28. MVP vs Future Scope

## MVP

Must contain:

- Synthetic data generator
- Customer/application ingestion
- PostgreSQL persistence
- Neo4j graph
- Basic fraud rules
- Graph feature generation
- ML/anomaly score
- Explainable risk result
- REST API
- Investigation dashboard
- Interactive graph
- Demonstrable fraud-ring scenario

## Phase 2

Add:

- Streaming events
- Redis caching
- Kafka
- Advanced entity resolution
- Community detection
- Dealer risk scoring
- More sophisticated anomaly detection
- Alert prioritisation

## Future

Potential extensions:

- Graph neural networks
- Online learning
- Model drift detection
- Counterfactual explanations
- Cross-product fraud intelligence
- External bureau/API integrations
- Stronger real-time feature stores
- Federated/consented intelligence where applicable

Do not make future scope a dependency for the Round 3 demo.

---

# 29. Online-Only Research Plan

No physical retailer visit should be required for implementation.

## Research sources

Use:

- TVS Credit case study
- Public TVS Credit product/process information
- Public financial-fraud research
- Public technical documentation
- Public datasets
- Open-source documentation
- Academic papers where useful

## Prototype data

Use:

- Synthetic data
- Public datasets
- Simulated events

Do not claim access to proprietary TVS Credit data.

Do not invent undocumented internal TVS workflows.

---

# 30. Project Structure

Recommended repository:

```text
tvs-credit-sentinel/
│
├── README.md
├── docker-compose.yml
├── .env.example
│
├── frontend/
│   ├── app/
│   ├── components/
│   ├── lib/
│   └── types/
│
├── backend/
│   ├── src/main/java/
│   │   └── com/tvs/sentinel/
│   │       ├── application/
│   │       ├── risk/
│   │       ├── alert/
│   │       ├── graph/
│   │       ├── fraud/
│   │       └── common/
│   └── src/test/
│
├── ml-service/
│   ├── app/
│   ├── models/
│   ├── features/
│   └── tests/
│
├── data-generator/
│   ├── customers/
│   ├── applications/
│   ├── fraud-rings/
│   └── payments/
│
├── database/
│   ├── postgres/
│   └── neo4j/
│
├── docs/
│   ├── architecture/
│   ├── api/
│   ├── ml/
│   └── demo/
│
└── scripts/
```

---

# 31. Implementation Roadmap

## Phase 0 — Research

- Parse case requirements
- Lock problem E
- Define domain entities
- Define assumptions
- Identify public technical references
- Avoid proprietary-data claims

## Phase 1 — Foundations

- Repository
- Docker
- PostgreSQL
- Neo4j
- Spring Boot
- FastAPI
- React/Next.js

## Phase 2 — Data

- Synthetic customer generator
- Synthetic application generator
- Device/mobile/account/dealer relationships
- Known fraud-ring generator
- Ground-truth labels

## Phase 3 — Fraud engine

- Rules
- Graph features
- Baseline ML model
- Unified risk score
- Explanations

## Phase 4 — APIs

- Application API
- Risk API
- Graph API
- Alert API
- Fraud-ring API

## Phase 5 — Frontend

- Executive dashboard
- Application investigation
- Graph explorer
- Alert queue

## Phase 6 — Streaming

- Event bus
- Async processing
- Retry/error handling
- Idempotency

## Phase 7 — Evaluation

- Precision/recall
- False positives
- Latency
- Fraud-ring discovery

## Phase 8 — Demo hardening

- Seed deterministic demo data
- Create repeatable fraud scenario
- Add loading/error states
- Prepare fallback mode
- Verify live deployment
- Record backup demo

---

# 32. Architecture Decision Principles

1. **Build one excellent core flow rather than seven disconnected features.**
2. **Graph intelligence is the differentiator.**
3. **AI must support the fraud story, not exist for decoration.**
4. **Explainability is mandatory for lending decisions.**
5. **Synthetic data must have known ground truth.**
6. **No fabricated performance metrics.**
7. **No fabricated access to TVS proprietary systems/data.**
8. **The system must be demoable completely online.**
9. **Keep MVP complexity controlled.**
10. **Every major architecture component must have a reason to exist.**

---

# 33. Presentation Narrative

Suggested presentation storyline:

### Slide 1
**The problem: Fraud is no longer individual — it is interconnected.**

### Slide 2
Traditional borrower-level risk misses coordinated relationships.

### Slide 3
**Our insight: model the lending ecosystem as a graph.**

### Slide 4
System architecture.

### Slide 5
How Sentinel detects risk.

### Slide 6
Synthetic fraud-ring example.

### Slide 7
Live UI / application investigation.

### Slide 8
Graph intelligence.

### Slide 9
Explainable decision.

### Slide 10
Scalability, reliability and security.

### Slide 11
Measured experimental results.

### Slide 12
Business impact and future roadmap.

---

# 34. Business Impact

Potential business outcomes:

- Earlier detection of coordinated fraud
- Reduced fraudulent disbursements
- Better investigator prioritisation
- Lower manual investigation workload
- Detection of emerging dealer/network risk
- Explainable risk decisions
- Improved portfolio protection
- Better visibility across disconnected lending signals

Do not put unsupported financial savings figures into the presentation unless a transparent assumptions model is shown.

---

# 35. Important Constraints

The case study states that:

- TVS Credit serves customers across multiple socio-economic segments.
- It has already implemented digital processes including mobile applications, analytics models, third-party APIs, bureau scores, digital twins, chatbots, voice bots, WhatsApp and SMS bots.
- The challenge encourages open APIs, data integration, mobile/responsive applications, AI/ML and blockchain.
- Round 2 requires a solution/framework/proof of concept and may include prototype screens/wireframes.
- Round 3 requires a working/live demo and code walkthrough.
- Submissions are reviewed for plagiarism and AI-generated content, with original work, relevant research and critical thinking carrying greater weight.

Therefore, the implementation and presentation should clearly show original architecture decisions, experiments, trade-offs and measured results.

---

# 36. Definition of Done

The project is ready for the competition when:

- [ ] The full application runs online or locally with one documented command.
- [ ] Synthetic data can be generated deterministically.
- [ ] A known fraud ring exists in the dataset.
- [ ] Sentinel detects the ring.
- [ ] A normal-looking applicant can be shown as risky because of network relationships.
- [ ] The risk score has a human-readable explanation.
- [ ] The graph can be explored in the UI.
- [ ] Alerts can be generated.
- [ ] API documentation exists.
- [ ] Tests cover the critical fraud flow.
- [ ] Measured ML metrics exist.
- [ ] Measured system latency exists where claimed.
- [ ] No proprietary TVS data is falsely represented.
- [ ] No credentials/secrets are committed.
- [ ] A backup demo dataset is available.
- [ ] The complete demo can be performed without visiting a physical location.

---

# 37. Core Message

## TVS Credit Sentinel

**Don't score borrowers in isolation.  
Understand the network around them.**

```text
Individual Signals
       +
Relationships
       +
Behaviour
       +
Graph Intelligence
       +
ML
       =
Explainable Proactive Fraud Detection
```

---

## Source Basis

This design is based primarily on the TVS Credit e.P.I.C. 8 IT Case Study, especially the description of problem **(e) Swarm Intelligence Lending Network**, the permitted technology directions, and the Round 2/Round 3 deliverables.
