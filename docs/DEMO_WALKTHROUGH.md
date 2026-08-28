# TVS Credit Sentinel — Case Study Demo & Walkthrough Script

## 1. Executive Summary & Problem Context
When evaluating individual credit applications in isolation, fraud syndicates exploit identity dispersion—using distinct synthetic names, clean bank bureau scores, and modest loan amounts—while sharing underlying operational infrastructure (emulator device farms, recycled burner mobiles, mule bank accounts, and collusive dealer networks).

**TVS Credit Sentinel** introduces **Swarm Intelligence Graph Analytics** to expose these hidden networks in real-time ($<2$ ms inference) before loan disbursement.

---

## 2. Step-by-Step Live Demo Scenario: "Rahul Kumar" (`APP-DEMO-001`)

### Step 1: The Tabular Underwriting Illusion
1. Open the **Sentinel Dashboard** at `http://localhost:3000`.
2. Navigate to **Applications** and inspect `APP-DEMO-001` (Applicant: *Rahul Kumar*).
3. **Observation**:
   - Monthly Income: ₹45,000 (Salaried)
   - Requested Loan: ₹1,20,000 (Two-Wheeler Loan, 24-month tenure)
   - Debt-To-Income (DTI): Healthy (~16%)
   - Bureau Profile: No past delinquencies
   - *Traditional rule-based credit scoring would immediately APPROVE this application.*

### Step 2: Running Unified Graph & ML Evaluation
1. Click **"Run Unified Evaluation"** or **"Run Killer Demo Evaluation"**.
2. **Sentinel Results**:
   - **Composite Risk Score**: **77 / 100**
   - **Risk Level**: **HIGH**
   - **Recommended Action**: **REVIEW / DECLINE**
   - **Triggered Signals**:
     - `SHARED_DEVICE`: Shared with 5 peer applications (+26 pts)
     - `SHARED_MOBILE`: Recycled across 5 applications (+18 pts)
     - `SHARED_BANK_ACCOUNT`: Mule disbursement account (+18 pts)
     - `HIGH_RISK_DEALER`: Dealer `DLR-RING-DEMO-01` flagged in high-risk tier (+15 pts)
     - `ML Fraud Probability`: **77.0%**

### Step 3: Visual Subgraph Exploration
1. Click **"View in Graph Explorer"**.
2. **Visual Observation**:
   - Central Application node `APP-DEMO-001` expands into its 2-hop neighborhood (13 nodes, 32 edges).
   - See direct links to Device `DEV-RING-DEMO-01` branching to 4 other simultaneous applications.
   - See Bank Account `ACC-MULE-001` linking multiple applicants to the same withdrawal point.
   - Click on nodes in the canvas to inspect entity properties in the **Entity Inspector Sidebar**.

### Step 4: Alert Queue & Investigator Triage
1. Navigate to the **Alert Queue** tab (`http://localhost:3000`).
2. Notice that Sentinel has automatically spawned a high-severity alert:
   - **Alert ID**: `ALT-APP-DEMO-001`
   - **Severity**: `HIGH`
   - **Risk Score**: `77`
   - **Reason**: Multi-vector graph collision detected across device, mobile, account, and dealer.
3. Investigator actions: Click **"Confirm Fraud"** to block syndicate members across the entire portfolio or **"Dismiss"** with logged audit notes.

---

## 3. The 7 Injected Fraud Ring Archetypes

| Ring ID | Pattern Name | Topology Description | Exposure Protected |
|---|---|---|---|
| `FR-DEMO-001` | **Killer Demo Syndicate** | Multi-vector collusion across shared device, mobile, mule account, and rogue dealer. | ₹6,00,000.00 |
| `FR-000001` | **Shared Device Farm** | Emulator collisions generating high velocity bursts across 5 borrower identities. | ₹22,50,000.00 |
| `FR-000002` | **Money Mule Account Ring** | Multiple distinct borrowers funneling disbursements to a single bank account. | ₹18,00,000.00 |
| `FR-000003` | **Rogue Dealer Collusion** | High concentration of inflated/ghost applications submitted through a single flagged dealer. | ₹19,84,000.00 |
| `FR-000004` | **Serial Guarantor Nexus** | Single guarantor backing high-risk applicants in a star network topology. | ₹15,00,000.00 |
| `FR-000005` | **Dense Geographic Cluster** | Abnormally high velocity application spike concentrated within a single pincode. | ₹16,00,000.00 |
| `FR-000006` | **Omni-Fraud Mixed Ring** | Complex syndicate combining shared devices, recycled burner numbers, and mule accounts. | ₹15,00,000.00 |
| **TOTAL** | | **7 Active Syndicates Tracked** | **₹1,12,34,000.00** |

---

## 4. Public Benchmark Datasets (IEEE-CIS & LendingClub)

Sentinel provides built-in adapters for standard public fraud datasets:
- **IEEE-CIS / Vesta Fraud Graph**: 150 transactions converted into canonical graph entities, extracting 12 collusive clusters (34 member entities) with **100% anomaly detection sensitivity**.
- **LendingClub P2P Loans**: 150 loan applications converted into underwriting networks, extracting 3 default clusters (32 member entities).

To execute the public benchmark verification:
```bash
bash scripts/verify-public-dataset.sh
```

To run the full end-to-end multi-store verification suite:
```bash
bash scripts/verify-full-system.sh
```
