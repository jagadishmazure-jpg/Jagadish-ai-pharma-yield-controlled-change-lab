"""Eval gate: reject and bypass cases included."""
import sys
sys.path.insert(0, "src")
from yield_change.core import (ChangeProposal, Measurement, compare_measurements,
    judge_study, overall_recovery)

fails = []
def check(name, cond):
    print(("PASS" if cond else "FAIL") + ": " + name)
    if not cond: fails.append(name)

check("step losses compound", overall_recovery([0.98] * 5) == 0.9039)
try:
    compare_measurements(Measurement(95, "wet"), Measurement(92, "dry"))
    check("wet-vs-dry comparison rejected", False)
except ValueError:
    check("wet-vs-dry comparison rejected", True)

bare = ChangeProposal("CHG-1", "just collect more", False, True, force_approve=True)
try:
    bare.approve(); check("force_approve bypass rejected", False)
except PermissionError:
    check("force_approve bypass rejected", True)
check("yield-only success criteria blocked",
      any("recovery AND quality" in b for b in
          ChangeProposal("C", "x", True, True, {"recovery": 0.95}).blockers()))
prop = ChangeProposal("CHG-2", "x", True, True, {"recovery": 0.95, "quality": 0.99},
                      True, True, "monitor 10 batches")
check("quality failure is not an improvement",
      judge_study(prop, {"recovery": 0.99, "quality": 0.90})["improvement"] is False)
check("design-space route stated", "design space" in prop.regulatory_route())
print("GATE:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
