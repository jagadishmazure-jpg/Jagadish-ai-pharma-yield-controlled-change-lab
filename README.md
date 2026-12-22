# AI in Pharma — Yield Controlled-Change Lab

By Aventure Cloud

## Recruiter summary

Executable yield discipline: percentage of theoretical yield, step recoveries compounding into overall recovery, measurement-basis checks that refuse wet-vs-dry comparisons, material reconciliation with the unexplained quantity visible, comparable-batch baselines, confounding detection, and a controlled-change gate requiring pre-defined recovery-and-quality success criteria, regulatory assessment and an effectiveness plan. Offline, deterministic, standard library only, fictional data. 24 tests.

## Architecture

```mermaid
flowchart LR
  Measure[Check measurement basis] --> Baseline[Comparable-batch baseline]
  Baseline --> Explain[Competing explanations + confounding]
  Explain --> Study[Study: success defined first]
  Study --> Change[Change control + regulatory route]
  Change --> Effective[Effectiveness monitoring]
```

## How it works

Core logic lives in `src/` as small dataclasses and pure functions. `demo.py` prints a worked fictional example; `eval_gate.py` checks real behaviour including reject and bypass cases and exits non-zero on failure. Knowledge notes are in `knowledge/`. Part 8 of the AI in Pharma 2027 set: yield optimization.

## Real run output

`python3 demo.py`:

```text
Yield % of theoretical: 92.0
Overall, 5 steps at 98%: 0.9039
Overall, 5 steps at 96%: 0.8154
Basis check refused: incomparable measurements: wet/kg vs dry/kg
Reconciliation: {'input': 100, 'accounted': 99, 'unexplained': 1, 'streams': {'product': 93, 'samples': 1, 'waste': 3, 'hold_up': 2}}
Baseline v4/2000L: {'n': 6, 'median': 0.945, 'mean': 0.945, 'stdev': 0.0143, 'min': 0.928, 'max': 0.962, 'excluded': ['NH-X']}
Train vs lot confounding: {'pairs': [('A', 'L1'), ('A', 'L2'), ('B', 'L3')], 'confounded': True}
CHG-77 approved for implementation: operating ranges alone are not a design space: assess against approved commitments
Study, quality failed: {'recovery_ok': True, 'quality_ok': False, 'improvement': False}
Study, both pass: {'recovery_ok': True, 'quality_ok': True, 'improvement': True}
```

`python3 eval_gate.py`:

```text
PASS: step losses compound
PASS: wet-vs-dry comparison rejected
PASS: force_approve bypass rejected
PASS: yield-only success criteria blocked
PASS: quality failure is not an improvement
PASS: design-space route stated
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
uv run --with pytest pytest -q
```

## Honest limits

Fictional offline data only; nothing here connects to a real plant, quality system or model, and nothing here is regulatory or legal advice. The gates model evidence discipline; a real site applies its own approved procedures.
