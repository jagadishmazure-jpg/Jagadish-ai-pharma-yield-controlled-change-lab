"""Yield measurement and controlled change for fictional NorthHarvest Biologics.

Core lessons: check the measurement before changing the process; a pattern
is a question, not an answer; success is defined before the study and must
cover quality, not quantity alone; a change to a validated process goes
through assessment, approval and an effectiveness check.
"""
import statistics
from dataclasses import dataclass, field


def pct_of_theoretical(actual, theoretical):
    if theoretical <= 0:
        raise ValueError("theoretical yield must be positive")
    return round(actual / theoretical * 100, 2)


def overall_recovery(step_recoveries):
    """Product of step recoveries, only valid on a consistent basis."""
    result = 1.0
    for r in step_recoveries:
        if not 0 < r <= 1.0:
            raise ValueError(f"step recovery out of range: {r}")
        result *= r
    return round(result, 4)


@dataclass(frozen=True)
class Measurement:
    value: float
    basis: str  # e.g. "dry", "wet", "assay_corrected"
    unit: str = "kg"


def compare_measurements(a, b):
    """Refuse to compare quantities on different measurement bases."""
    if a.basis != b.basis or a.unit != b.unit:
        raise ValueError(f"incomparable measurements: {a.basis}/{a.unit} vs {b.basis}/{b.unit}")
    return round(a.value - b.value, 4)


def reconcile(input_qty, streams):
    """Account for material: product + samples + waste + hold-up + unexplained."""
    accounted = sum(streams.values())
    return {"input": input_qty, "accounted": round(accounted, 4),
            "unexplained": round(input_qty - accounted, 4),
            "streams": dict(streams)}


@dataclass(frozen=True)
class Batch:
    batch_id: str
    process_version: str
    scale: str
    step_yield: float
    equipment_train: str = ""
    material_lot: str = ""


def comparable_baseline(batches, process_version, scale):
    """Same question, same population: version and scale must match."""
    chosen = [b for b in batches if b.process_version == process_version and b.scale == scale]
    if len(chosen) < 3:
        raise ValueError("baseline needs at least 3 comparable batches")
    yields = [b.step_yield for b in chosen]
    return {"n": len(chosen), "median": round(statistics.median(yields), 4),
            "mean": round(statistics.mean(yields), 4),
            "stdev": round(statistics.pstdev(yields), 4),
            "min": min(yields), "max": max(yields),
            "excluded": [b.batch_id for b in batches if b not in chosen]}


def confounding_check(batches, factor_a, factor_b):
    """Warn when two candidate explanations always travel together."""
    pairs = {(getattr(b, factor_a), getattr(b, factor_b)) for b in batches}
    # Confounded when every level of factor_b was seen with only one level of
    # factor_a: their effects cannot be separated from this data alone.
    by_b = {}
    for a_val, b_val in pairs:
        by_b.setdefault(b_val, set()).add(a_val)
    confounded = len(by_b) > 1 and all(len(v) == 1 for v in by_b.values())
    return {"pairs": sorted(pairs), "confounded": confounded}


@dataclass
class ChangeProposal:
    change_id: str
    description: str
    within_approved_design_space: bool
    within_operating_ranges: bool
    success_criteria: dict = field(default_factory=dict)  # defined BEFORE study
    quality_assessed: bool = False
    regulatory_reporting_assessed: bool = False
    effectiveness_plan: str = ""
    force_approve: bool = False  # must never bypass the gate

    def blockers(self):
        problems = []
        if not self.success_criteria:
            problems.append("success criteria not defined before the study")
        if "recovery" not in self.success_criteria or "quality" not in self.success_criteria:
            problems.append("success must cover recovery AND quality")
        if not self.quality_assessed:
            problems.append("quality/validation impact not assessed")
        if not self.regulatory_reporting_assessed:
            problems.append("regulatory reporting not assessed")
        if not self.effectiveness_plan:
            problems.append("no effectiveness monitoring plan")
        return problems

    def regulatory_route(self):
        if self.within_approved_design_space:
            return "within approved design space: not a filing change; internal change control still applies"
        if self.within_operating_ranges:
            return "operating ranges alone are not a design space: assess against approved commitments"
        return "outside design space: post-approval change process likely; confirm regionally"

    def approve(self):
        problems = self.blockers()
        if problems:
            raise PermissionError("change blocked: " + "; ".join(problems))
        return f"{self.change_id} approved for implementation: {self.regulatory_route()}"


def judge_study(proposal, observed):
    """Yield up but quality failed is not an improvement."""
    crit = proposal.success_criteria
    if not crit:
        raise ValueError("no pre-defined success criteria to judge against")
    recovery_ok = observed.get("recovery", 0) >= crit["recovery"]
    quality_ok = observed.get("quality", 0) >= crit["quality"]
    return {"recovery_ok": recovery_ok, "quality_ok": quality_ok,
            "improvement": bool(recovery_ok and quality_ok)}
