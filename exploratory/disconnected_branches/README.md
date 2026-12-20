# Quarantined branches (disconnected from M00)

This folder holds material that is **not derived from the unified effective action M00** and is
**outside the scope of the VSV gravity / cosmology / galactic-dynamics program**.

Nothing in `README.md`, `M00/`, `plans/`, or the results tables may cite anything here as
evidence.

| Item | What it is | Why it is quarantined |
| --- | --- | --- |
| `M04/` | Diophantine / KAM non-resonance ansatz for vortex-ring phase flows on T² (golden-ratio closure) | It is a selection rule that does not follow from M00. No observable of the gravity program depends on it. |
| `M05/` | Hollow-core vortex spectral stability (Widnall–Tsai determinant) and the helicity variational appendix | It is an open numerical problem. The "soliton as proton" reading is a hypothesis with no link to M00. |
| `test_m05_dimensions.py` | Dimensional and Bessel-matrix sanity check for M05 | It was moved out of the core CI suite so that the CI covers only the M00 program. |

## Numerical coincidences with no derivation (not evidence)

These numbers were noticed while working. They are not derived from M00 and must not appear in any
results or evidence section:

- Taking ξ = r_p/2 with c_L = c gives a condensate quantum mass mc² ≈ 117 MeV. This lies near the
  pion mass, but no derivation links the two.
- Golden-ratio / KAM closures (from M04 and M05).

The empirical MOND relation g_sat/(cH₀) ≈ 0.17 is a known coincidence from the MOND literature. It
may appear only as a footnote. It does not count as a unification bridge.

The check `verification/test_doc_hygiene.py` enforces these rules in CI.

## Running the quarantined check

```bash
python -m pytest exploratory/disconnected_branches/test_m05_dimensions.py
```
