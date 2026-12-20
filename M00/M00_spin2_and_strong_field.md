# M00: spin-2 analysis and strong field (Gate 3)

**Date:** 2026-12-20. **Status:** Phase 1 verified. Phase 2 has an analysis, but no extension is adopted. The strong-field part is pending. **Roadmap:** tasks 3.1–3.5 of [`plans/EXEC_08_MASTER_ROADMAP.md`](../plans/EXEC_08_MASTER_ROADMAP.md).

## Phase 1: no-go for the current action (verified)

The quadratic action M00 has a single configuration field, the displacement `u`. The density `δρ = −ρ0 ∇·u` is slaved to it.

| Check | Result | File |
| --- | --- | --- |
| Propagating DOF | 3: rank of the kinetic matrix `ρ0 I₃`; the dispersion polynomial has degree 6 in ω | `verification/test_m00_dof.py` |
| Spectrum | 2 × `ω² = (μ_m/ρ0) k²` (photon) + 1 × `ω² = c_L²k² + ħ²k⁴/4m²` (Bogoliubov) | same file |
| Helicities | Only 0 and ±1. On vectors, `J³ = −J`, so `J²v = −4v` forces `v = 0` | `formal/VSVFormal/M00_Spin2NoGo.lean` |
| Emergent metric | `g_ij = (ρ/c) δ_ij` for any `δρ, δv`: zero TT projection (`h_+ = h_× = 0`) | Lean + SymPy |
| Elastic medium (not a fluid) | The strain `sym(k ⊗ e)` of any displacement wave has no helicity-2 components. The no-go holds for MacCullagh and Lamé solids too | Lean `elastic_strain_no_helicity_two` |
| Witness | A symmetric tensor does carry helicity 2 (`J² h_+ = −4 h_+`), so the criterion is not vacuous | Lean `tensor_has_helicity_two` |

**Observational consequence.** Without a tensor sector, a binary can lose energy only through phonons, which have helicity 0. Taking `Ṗb = 0`, Hulse–Taylor (`Ṗb/Ṗb,GR = 0.9983 ± 0.0016`) excludes it at about 600σ. A pure scalar channel is also disfavoured by the three-detector polarization test of GW170814. Detecting gravitational waves at all already requires something that M00 does not have.

## Phase 2: minimal extensions (analysis, not adopted)

| Filter | A: symmetric-tensor medium (elasticity, A/B-phase order parameter) | B: emergent tetrad / metric (Volovik, Sakharov-type induced gravity) |
| --- | --- | --- |
| Mode count | A generic rotation-invariant `h_ij` has **6** modes (helicities ±2, ±1, 0, 0), with no gauge symmetry to remove the extra 4 (`test_option_a_generic_tensor_medium`) | The linearized Einstein–Hilbert (Fierz–Pauli) operator has rank 6 of 10, with 4 gauge directions, leaving **2** helicity-2 modes (`test_option_b_fierz_pauli_two_tensor_modes`) |
| (a) `c_GW = c` (GW170817) | The helicity-2 speed² `a` is a modulus independent of `μ_m/ρ0`. Equality to 1e-15 is a **fine tuning** | Luminal if photons and gravitons see the same tetrad, by Lorentz symmetry of the operator. It is structural, not tuned |
| (b) Quadrupole formula | Requires the ±1 and 0 modes to decouple from matter: new conditions | Einstein's quadrupole formula follows if the induced action is Einstein–Hilbert at low energy |
| (c) Ghosts and gradient instabilities | Kinetic matrix positive. Stability needs `a > 0`, `a + b > 0` and conditions on the scalar block | Linearized EH has no ghosts. Induced gravity carries non-Einstein terms with large coefficients that must be suppressed (open) |
| (d) Compatibility with M07, M14 and the acoustic metric | It adds a new gravitational field next to the PG flow: double description of gravity | It changes the ontology. The metric comes from the tetrad (a fermionic, ³He-A-type medium), not from the flow of a bosonic condensate. The PG flow would be a gauge choice, as in GR's river model |
| Verdict | **Does not pass (a) without tuning** | **The only candidate that passes (a) structurally.** It must also fix the preferred frame (task 1.7) and remain compatible with M14 |

**Conclusion.** The current scalar-plus-vector superfluid model has a fundamental obstruction to gravitational waves: a formal theorem, not a missing calculation. The only extension that passes GW170817 without tuning is an emergent tetrad. Adopting it means rewriting M00 so that the metric is a field in its own right, and VSV would then inherit the structure of GR. That decision belongs to tasks 1.7 and 3.3.

## Strong field (pending, task 3.5)

Outside the core, the single-mass acoustic metric is exact Schwarzschild in PG coordinates. Therefore:

- The **photon sphere** is at `3GM/c²` and the **shadow** at `3√3 GM/c²`, identical to GR whenever the finite core of M07 lies inside `r = 2GM/c²`. In that case the EHT cannot distinguish them.
- **Echoes** exist only if the exclusion floor halts collapse *outside* the horizon. For a reflecting surface at proper distance ℓ, `Δt_echo ≈ (2 r_s/c) ln(r_s/ℓ)`. For a 57 M☉ remnant (`r_s ≈ 168 km`): about 0.05 s with ℓ = 4e-16 m, about 0.10 s with ℓ = Planck length. These are conditional numbers. Whether the core lies outside `r_s` depends on the exclusion equation of state at those densities, which has not been calculated.
- This task stays blocked until 1.7 (N bodies) and 3.3 (spin 2) are resolved, because the ringdown of a merger needs both.
