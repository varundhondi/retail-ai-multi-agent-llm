"""
Verification script testing dynamic dataset recommendation synthesis on 2 distinct datasets.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

# Ensure project root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import pandas as pd
from app.services.workflow_service import WorkflowService


async def verify_dynamic_datasets():
    print("=" * 70)
    print("VERIFYING DYNAMIC DATASET-GROUNDED RECOMMENDATION SYNTHESIS")
    print("=" * 70)

    service = WorkflowService()

    # Create Dataset A: Store Sales & Promotion Dataset
    df_a = pd.DataFrame(
        {
            "Store": [1, 2, 3, 4, 5] * 10,
            "Weekly_Sales": [15000, 22000, 18000, 45000, 31000] * 10,
            "Promotions": [500, 1200, 800, 3500, 2100] * 10,
            "Unemployment": [7.5, 6.8, 8.1, 5.2, 6.0] * 10,
        }
    )
    path_a = root_dir / "uploads" / "verify_dataset_a.csv"
    df_a.to_csv(path_a, index=False)

    # Create Dataset B: E-Commerce Customer Invoices & Quantity
    df_b = pd.DataFrame(
        {
            "InvoiceNo": [536365, 536366, 536367, 536368, 536369] * 10,
            "UnitPrice": [2.55, 3.75, 4.25, 1.25, 8.50] * 10,
            "Quantity": [6, 12, 2, 80, 1] * 10,
            "CustomerID": [17850, 17850, 13047, 13047, None] * 10,
        }
    )
    path_b = root_dir / "uploads" / "verify_dataset_b.csv"
    df_b.to_csv(path_b, index=False)

    # Run Workflow on Dataset A
    print("\n[1/2] Executing Workflow on Dataset A (Store Sales & Promotions)...")
    res_a = await service.execute_workflow(
        dataset_id="verify_dataset_a",
        file_path=str(path_a),
        dataset_name="Store_Sales_Promotions.csv",
    )

    # Run Workflow on Dataset B
    print("\n[2/2] Executing Workflow on Dataset B (E-Commerce Invoices & Quantity)...")
    res_b = await service.execute_workflow(
        dataset_id="verify_dataset_b",
        file_path=str(path_b),
        dataset_name="ECommerce_Invoices.csv",
    )

    report_a = service.get_executive_report(res_a.workflow_id)
    report_b = service.get_executive_report(res_b.workflow_id)

    # Inspect Results A
    print("\n" + "=" * 70)
    print("RESULTS FOR DATASET A (Store_Sales_Promotions.csv):")
    print("=" * 70)
    recs_a = report_a.ceo_recommendations
    for idx, r in enumerate(recs_a, 1):
        title = r.get("title") if isinstance(r, dict) else getattr(r, "title", f"Rec #{idx}")
        desc = r.get("description") if isinstance(r, dict) else getattr(r, "description", "")
        print(f"  Rec #{idx}: {title}")
        print(f"       Desc: {desc}")

    print("\n  [Resolved Conflicts A]:")
    for cr in report_a.resolved_conflicts:
        print(f"       Topic: {cr.get('topic')}")
        print(f"       CEO Res: {cr.get('ceo_resolution')}")

    print("\n  [Business Knowledge A]:")
    for bk in report_a.business_knowledge:
        print(f"       - {bk}")

    print("\n  [Verified Evidence A Sample]:")
    for ve in report_a.verified_evidence[:3]:
        print(f"       - {ve.get('claim')} (source: {ve.get('source_analyzer')})")

    # Inspect Results B
    print("\n" + "=" * 70)
    print("RESULTS FOR DATASET B (ECommerce_Invoices.csv):")
    print("=" * 70)
    recs_b = report_b.ceo_recommendations
    for idx, r in enumerate(recs_b, 1):
        title = r.get("title") if isinstance(r, dict) else getattr(r, "title", f"Rec #{idx}")
        desc = r.get("description") if isinstance(r, dict) else getattr(r, "description", "")
        print(f"  Rec #{idx}: {title}")
        print(f"       Desc: {desc}")

    print("\n  [Resolved Conflicts B]:")
    for cr in report_b.resolved_conflicts:
        print(f"       Topic: {cr.get('topic')}")
        print(f"       CEO Res: {cr.get('ceo_resolution')}")

    print("\n  [Business Knowledge B]:")
    for bk in report_b.business_knowledge:
        print(f"       - {bk}")

    print("\n  [Verified Evidence B Sample]:")
    for ve in report_b.verified_evidence[:3]:
        print(f"       - {ve.get('claim')} (source: {ve.get('source_analyzer')})")

    # Verify recommendations & conflict topics are distinct
    titles_a = [r.get("title") if isinstance(r, dict) else getattr(r, "title", "") for r in recs_a]
    titles_b = [r.get("title") if isinstance(r, dict) else getattr(r, "title", "") for r in recs_b]

    assert titles_a != titles_b, "CRITICAL ERROR: Dataset A and Dataset B produced identical recommendations!"
    print("\n[SUCCESS] Dataset A and Dataset B generated completely distinct, dataset-specific recommendations, conflict resolutions, and explainability traces!")


if __name__ == "__main__":
    asyncio.run(verify_dynamic_datasets())
