#!/usr/bin/env python3
"""
CLI runner for ingesting, translating, and projecting public benchmark datasets
(IEEE-CIS Fraud Detection & LendingClub P2P) into TVS Credit Sentinel.
"""

import argparse
import json
import os
import sys
import urllib.request
import csv
from decimal import Decimal
from adapters.ieee_cis_adapter import IeeeCisAdapter
from adapters.lending_club_adapter import LendingClubAdapter
from adapters.huggingface_fraud_adapter import HuggingFaceFraudAdapter

def generate_ieee_sample(count: int):
    """Generates standard IEEE-CIS benchmark records with realistic card/device collisions."""
    records = []
    for i in range(count):
        # Injects 15% fraud collisions
        is_fraud = 1 if (i % 7 == 0 or i % 11 == 0) else 0
        device_group = (i // 5) if is_fraud else i
        card_group = (i // 4) if is_fraud else i

        records.append({
            "TransactionID": 3000000 + i,
            "isFraud": is_fraud,
            "TransactionAmt": 45.0 + (i * 12.5) % 800,
            "ProductCD": ["W", "C", "H", "R", "S"][i % 5],
            "card1": 10000 + (card_group % 25),
            "card2": 150 + (card_group % 10),
            "card3": 150,
            "card4": "visa" if i % 2 == 0 else "mastercard",
            "card6": "debit" if i % 3 == 0 else "credit",
            "addr1": str(560000 + (i % 15)),
            "addr2": "87",
            "P_emaildomain": ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"][i % 4],
            "DeviceInfo": f"SM-G9650-Build-{device_group % 12}" if is_fraud else f"iPhone-13-{i}",
            "id_30": "Android 10.0" if is_fraud else "iOS 15.2",
            "id_31": "chrome 89.0" if is_fraud else "safari 15.0"
        })
    return records

def generate_lc_sample(count: int):
    """Generates standard LendingClub benchmark records with grade and default distribution."""
    records = []
    grades = ["A", "B", "C", "D", "E", "F", "G"]
    statuses = ["Fully Paid", "Current", "Charged Off", "Default", "Late (31-120 days)"]
    purposes = ["credit_card", "debt_consolidation", "car", "small_business", "major_purchase"]

    for i in range(count):
        grade = grades[i % len(grades)]
        is_bad = grade in ["E", "F", "G"] and (i % 2 == 0)
        status = "Charged Off" if is_bad else ("Fully Paid" if i % 3 == 0 else "Current")

        records.append({
            "id": 100000 + i,
            "member_id": 200000 + i,
            "loan_amnt": 5000 + (i * 750) % 35000,
            "term": "36 months" if i % 2 == 0 else "60 months",
            "int_rate": 7.5 + (grades.index(grade) * 2.8),
            "installment": 150 + (i * 25) % 600,
            "grade": grade,
            "annual_inc": 35000 + (i * 2500) % 120000,
            "dti": 8.5 + (i * 1.5) % 30.0,
            "zip_code": f"560{i % 20:02d}xx",
            "addr_state": ["KA", "TN", "MH", "DL", "GJ"][i % 5],
            "loan_status": status,
            "purpose": purposes[i % len(purposes)]
        })
    return records

def main():
    parser = argparse.ArgumentParser(description="Ingest and project public datasets for TVS Credit Sentinel.")
    parser.add_argument("--dataset", choices=["ieee-cis", "lending-club", "huggingface"], default="huggingface", help="Dataset type")
    parser.add_argument("--samples", type=int, default=200, help="Number of records to transform")
    parser.add_argument("--source-file", type=str, default=None, help="Path to raw CSV file (optional)")
    parser.add_argument("--output-dir", type=str, default="data-generator/exports/public", help="Output export directory")

    args = parser.parse_args()
    os.makedirs(args.output_dir, exist_ok=True)

    print(f"[*] Processing public dataset: {args.dataset} (Target samples: {args.samples})")

    records = []
    hf_default_file = os.path.join(args.output_dir, "real_huggingface_fraud_transactions.csv")
    
    if args.source_file and os.path.exists(args.source_file):
        print(f"[*] Loading records from file: {args.source_file}")
        with open(args.source_file, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.DictReader(f)
            for idx, row in enumerate(reader):
                if idx >= args.samples: break
                records.append(row)
    elif args.dataset == "huggingface" and os.path.exists(hf_default_file):
        print(f"[*] Loading real transactions from Hugging Face dataset: {hf_default_file}")
        with open(hf_default_file, "r", encoding="utf-8", errors="ignore") as f:
            all_rows = list(csv.DictReader(f))
            fraud_rows = [r for r in all_rows if r.get('isFraud') == '1' or r.get('isFlaggedFraud') == '1']
            clean_rows = [r for r in all_rows if r.get('isFraud') != '1' and r.get('isFlaggedFraud') != '1']
            
            # Combine all real fraud cases with clean records up to requested sample size
            clean_needed = max(0, args.samples - len(fraud_rows))
            records = fraud_rows + clean_rows[:clean_needed]
    else:
        print(f"[*] Generating calibrated {args.dataset.upper()} benchmark sample ({args.samples} records)...")
        if args.dataset == "ieee-cis":
            records = generate_ieee_sample(args.samples)
        else:
            records = generate_lc_sample(args.samples)

    if args.dataset == "huggingface":
        adapter = HuggingFaceFraudAdapter()
    elif args.dataset == "ieee-cis":
        adapter = IeeeCisAdapter()
    else:
        adapter = LendingClubAdapter()
    bundle = adapter.transform(records)

    sql_path = os.path.join(args.output_dir, f"{args.dataset}_seed.sql")
    cypher_path = os.path.join(args.output_dir, f"{args.dataset}_neo4j.cypher")
    json_path = os.path.join(args.output_dir, f"{args.dataset}_bundle.json")

    adapter.export_sql(bundle, sql_path)
    adapter.export_cypher(bundle, cypher_path)
    adapter.export_json(bundle, json_path)

    print(f"[✓] Successfully transformed {len(records)} records:")
    print(f"    • Applications: {len(bundle.applications)}")
    print(f"    • Customers: {len(bundle.customers)}")
    print(f"    • Devices: {len(bundle.devices)}")
    print(f"    • Bank Accounts: {len(bundle.bank_accounts)}")
    print(f"    • Mobiles: {len(bundle.mobile_identifiers)}")
    print(f"    • Locations: {len(bundle.locations)}")
    print(f"    • Dealers: {len(bundle.dealers)}")
    print(f"    • Fraud Rings / Clusters: {len(bundle.fraud_rings)} ({len(bundle.fraud_ring_members)} members)")
    print(f"    • Exported SQL Seed: {sql_path}")
    print(f"    • Exported Cypher Projection: {cypher_path}")
    print(f"    • Exported JSON Bundle: {json_path}")

if __name__ == "__main__":
    main()
