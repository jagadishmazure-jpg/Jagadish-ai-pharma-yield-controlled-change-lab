import pytest
from yield_change.core import (Batch, ChangeProposal, Measurement, comparable_baseline,
    compare_measurements, confounding_check, judge_study, overall_recovery,
    pct_of_theoretical, reconcile)

def test_pct_of_theoretical():
    assert pct_of_theoretical(92, 100) == 92.0

def test_pct_rejects_zero_theoretical():
    with pytest.raises(ValueError):
        pct_of_theoretical(92, 0)

def test_overall_recovery_compounds():
    assert overall_recovery([0.98] * 5) == pytest.approx(0.9039, abs=1e-4)
    assert overall_recovery([0.96] * 5) == pytest.approx(0.8154, abs=1e-4)

def test_overall_recovery_rejects_impossible_step():
    with pytest.raises(ValueError):
        overall_recovery([0.98, 1.05])

def test_same_basis_comparison_ok():
    assert compare_measurements(Measurement(95, "dry"), Measurement(92, "dry")) == 3

def test_different_basis_rejected():
    with pytest.raises(ValueError):
        compare_measurements(Measurement(95, "wet"), Measurement(92, "dry"))

def test_different_unit_rejected():
    with pytest.raises(ValueError):
        compare_measurements(Measurement(95, "dry", "kg"), Measurement(92, "dry", "L"))

def test_reconciliation_unexplained_visible():
    r = reconcile(100, {"product": 93, "samples": 1, "waste": 3, "hold_up": 2})
    assert r["accounted"] == 99 and r["unexplained"] == 1

def batches():
    rows = [(0.96, "A", "L1"), (0.955, "A", "L1"), (0.962, "A", "L2"),
            (0.93, "B", "L3"), (0.928, "B", "L3"), (0.935, "B", "L3")]
    out = [Batch(f"NH-{i}", "v4", "2000L", y, t, l) for i, (y, t, l) in enumerate(rows, 1)]
    out.append(Batch("NH-X", "v3", "200L", 0.99, "A", "L1"))
    return out

def test_baseline_excludes_incomparable():
    b = comparable_baseline(batches(), "v4", "2000L")
    assert b["n"] == 6 and b["excluded"] == ["NH-X"]

def test_baseline_reports_variability_not_just_average():
    b = comparable_baseline(batches(), "v4", "2000L")
    assert b["stdev"] > 0 and b["min"] < b["median"] < b["max"]

def test_baseline_too_few_batches_rejected():
    with pytest.raises(ValueError):
        comparable_baseline(batches()[:2], "v4", "2000L")

def test_confounding_detected():
    c = confounding_check(batches()[:6], "equipment_train", "material_lot")
    assert c["confounded"] is True  # train B always used lot L3

def test_no_confounding_when_crossed():
    rows = [Batch("1", "v4", "s", 0.9, "A", "L1"), Batch("2", "v4", "s", 0.9, "A", "L2"),
            Batch("3", "v4", "s", 0.9, "B", "L1"), Batch("4", "v4", "s", 0.9, "B", "L2")]
    assert confounding_check(rows, "equipment_train", "material_lot")["confounded"] is False

def good(**kw):
    base = dict(change_id="CHG-1", description="x", within_approved_design_space=False,
                within_operating_ranges=True,
                success_criteria={"recovery": 0.95, "quality": 0.99},
                quality_assessed=True, regulatory_reporting_assessed=True,
                effectiveness_plan="review next 10 batches")
    base.update(kw)
    return ChangeProposal(**base)

def test_complete_change_approves():
    assert "approved" in good().approve()

def test_no_success_criteria_blocks():
    with pytest.raises(PermissionError):
        good(success_criteria={}).approve()

def test_yield_only_criteria_blocks():
    assert any("quality" in b for b in good(success_criteria={"recovery": 0.95}).blockers())

def test_missing_effectiveness_plan_blocks():
    assert any("effectiveness" in b for b in good(effectiveness_plan="").blockers())

def test_force_approve_cannot_bypass():
    with pytest.raises(PermissionError):
        good(success_criteria={}, force_approve=True).approve()

def test_design_space_route():
    assert "not a filing change" in good(within_approved_design_space=True).regulatory_route()

def test_operating_range_is_not_design_space():
    assert "not a design space" in good().regulatory_route()

def test_outside_everything_route():
    p = good(within_operating_ranges=False)
    assert "post-approval" in p.regulatory_route()

def test_quality_failure_not_improvement():
    assert judge_study(good(), {"recovery": 0.99, "quality": 0.90})["improvement"] is False

def test_both_criteria_pass_is_improvement():
    assert judge_study(good(), {"recovery": 0.96, "quality": 0.995})["improvement"] is True

def test_judge_without_criteria_rejected():
    with pytest.raises(ValueError):
        judge_study(good(success_criteria={}), {"recovery": 1, "quality": 1})
