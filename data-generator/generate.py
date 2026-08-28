#!/usr/bin/env python3
"""
TVS Credit Sentinel - Synthetic Data Generator CLI
Generates deterministic synthetic lending data and injected fraud rings.
"""
import argparse
import os
import sys
from pathlib import Path

# Add parent directory to path so generator module can be imported
sys.path.insert(0, str(Path(__file__).resolve().parent))

from generator.engine import SyntheticDataGenerator
from generator.exporter import DatasetExporter


def parse_args():
    parser = argparse.ArgumentParser(description="TVS Credit Sentinel Synthetic Data Generator")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic random seed (default: 42)")
    parser.add_argument("--scale", choices=["small", "medium", "large"], default="small", help="Dataset scale tier")
    parser.add_argument("--output-dir", type=str, default="data-generator/output", help="Directory for generated files")
    parser.add_argument("--format", choices=["sql", "csv", "json", "all"], default="all", help="Output format")
    parser.add_argument("--db-url", type=str, default=None, help="PostgreSQL connection URL to directly seed database")
    return parser.parse_args()


def print_summary(dataset):
    print("=" * 60)
    print("       TVS CREDIT SENTINEL - SYNTHETIC DATASET SUMMARY       ")
    print("=" * 60)
    print(f" Locations               : {len(dataset.locations):,}")
    print(f" Dealers                 : {len(dataset.dealers):,}")
    print(f" Customers               : {len(dataset.customers):,}")
    print(f" Devices                 : {len(dataset.devices):,}")
    print(f" Mobile Identifiers      : {len(dataset.mobile_identifiers):,}")
    print(f" Bank Accounts           : {len(dataset.bank_accounts):,}")
    print(f" Applications            : {len(dataset.applications):,}")
    print(f" Active Loans            : {len(dataset.loans):,}")
    print(f" Payments                : {len(dataset.payments):,}")
    print(f" Fraud Rings             : {len(dataset.fraud_rings):,}")
    print(f" Fraud Ring Member Links : {len(dataset.fraud_ring_members):,}")
    total_exposure = sum(r.estimated_exposure for r in dataset.fraud_rings)
    print(f" Total Exposure at Risk  : ₹{total_exposure:,.2f}")
    print("-" * 60)
    print(" Ground Truth Fraud Patterns Injected:")
    for r in dataset.fraud_rings:
        members_count = sum(1 for m in dataset.fraud_ring_members if m.ring_id == r.ring_id)
        print(f"   • [{r.ring_id}] {r.ring_name} ({r.pattern_type}) - {members_count} linked entities (₹{r.estimated_exposure:,.2f})")
    print("=" * 60)


def main():
    args = parse_args()
    print(f"Generating synthetic dataset (Seed: {args.seed}, Scale: {args.scale})...")

    generator = SyntheticDataGenerator(seed=args.seed)
    dataset = generator.generate(scale=args.scale)

    print_summary(dataset)

    exporter = DatasetExporter(dataset)
    output_dir = os.path.abspath(args.output_dir)
    os.makedirs(output_dir, exist_ok=True)

    if args.format in ("sql", "all"):
        sql_path = os.path.join(output_dir, "seed_data.sql")
        sql_content = exporter.generate_sql()
        with open(sql_path, "w", encoding="utf-8") as f:
            f.write(sql_content)
        print(f"✓ SQL seed script written to: {sql_path}")

    if args.format in ("csv", "all"):
        csv_dir = os.path.join(output_dir, "csv")
        csv_files = exporter.export_csv(csv_dir)
        print(f"✓ CSV files written ({len(csv_files)} tables) to: {csv_dir}")

    if args.format in ("json", "all"):
        json_path = os.path.join(output_dir, "dataset.json")
        exporter.export_json(json_path)
        print(f"✓ JSON dataset written to: {json_path}")

    if args.db_url:
        print(f"Connecting to database at {args.db_url}...")
        try:
            import psycopg2
            conn = psycopg2.connect(args.db_url)
            cur = conn.cursor()
            sql_content = exporter.generate_sql()
            cur.execute(sql_content)
            conn.commit()
            cur.close()
            conn.close()
            print("✓ Database seeded successfully via direct PostgreSQL connection.")
        except Exception as e:
            print(f"Direct DB seed failed: {e}", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()

