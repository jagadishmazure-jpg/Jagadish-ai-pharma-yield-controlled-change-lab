"""Worked example: fictional capture-step recovery decline at NorthHarvest."""
import sys
sys.path.insert(0, "src")
from yield_change.core import (Batch, ChangeProposal, Measurement, comparable_baseline,
    compare_measurements, confounding_check, judge_study, overall_recovery,
    pct_of_theoretical, reconcile)

print("Yield % of theoretical:", pct_of_theoretical(92, 100))
print("Overall, 5 steps at 98%:", overall_recovery([0.98] * 5))
print("Overall, 5 steps at 96%:", overall_recovery([0.96] * 5))
try:
    compare_measurements(Measurement(95, "wet"), Measurement(92, "dry"))
except ValueError as e:
    print("Basis check refused:", e)
print("Reconciliation:", reconcile(100, {"product": 93, "samples": 1, "waste": 3, "hold_up": 2}))
batches = [Batch(f"NH-{i}", "v4", "2000L", y, train, lot) for i, (y, train, lot) in enumerate([
    (0.96, "A", "L1"), (0.955, "A", "L1"), (0.962, "A", "L2"),
    (0.93, "B", "L3"), (0.928, "B", "L3"), (0.935, "B", "L3")], start=1)]
batches.append(Batch("NH-X", "v3", "200L", 0.99, "A", "L1"))
print("Baseline v4/2000L:", comparable_baseline(batches, "v4", "2000L"))
print("Train vs lot confounding:", confounding_check(batches[:6], "equipment_train", "material_lot"))
prop = ChangeProposal("CHG-77", "modified recovery sequence", False, True,
    success_criteria={"recovery": 0.95, "quality": 0.99}, quality_assessed=True,
    regulatory_reporting_assessed=True, effectiveness_plan="review next 10 batches")
print(prop.approve())
print("Study, quality failed:", judge_study(prop, {"recovery": 0.96, "quality": 0.97}))
print("Study, both pass:", judge_study(prop, {"recovery": 0.96, "quality": 0.995}))
