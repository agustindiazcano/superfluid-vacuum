# Volumetric Superfluid Vacuum (VSV)

Research program exploring whether gravitation, localized matter structures, transverse wave propagation, effective quantization, and cosmological observables can be modeled as regimes of a single physical substrate: a saturated superfluid medium with a volumetric exclusion floor ($\widehat{\Pi} = 1/(D+1)$, giving $\widehat{\Pi} = 1/4$ in $D = 3$).

## Status

This repository contains an active, modular research program. It is **not** a closed or validated theory. Every document distinguishes explicitly between ontology, definitions, ansatze, constitutive closures, conditional propositions, empirical fits, and open problems (see [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md)).

Open mathematical errors, cross-module tensions, and negative or unfavorable empirical results are tracked in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md).

### Organizing structure (M00 v0.2)

All modules are read as two sectors of one condensate $\psi = \sqrt{\rho}\,e^{i\theta}$:

| Sector | Range | Modules |
| :--- | :--- | :--- |
| Amplitude $\rho$ (static response screened at the healing length $\xi_h$) | Short | M01-M07 cores, M13 quantization |
| Phase $\theta$ (gapless flow $\mathbf{v} = \nabla\theta$) | Long | M07 far field (Bernoulli pressure, $\mathcal{K} = G\rho_0$), M08, M10, M11, M12, M14 |
| Transverse shear $\mathbf{u}_\perp$ | Long | M09 (light), M10 (lensing) |

### Where the program stands (December 2026)

| Domain | Result | Main open point |
| :--- | :--- | :--- |
| Solar System 1PN | $\gamma_{\mathrm{PPN}} = \beta_{\mathrm{PPN}} = 1$ and $43''$/century from acoustic-metric geodesics (M08 v0.6); static polytrope falsified against NASA JPL DE421 | Inflow $\mathbf{v}(r)$ not derived; needs a distributed sink |
| Galaxies (SPARC) | Cutoff closure fits better than MOND RAR ($\Delta\mathrm{BIC} = -191.5$, robust to $M/L$) | It equals the MOND "simple" function for $g \ll g_{\mathrm{cut}}$; field equation with EFE pending |
| Outer Solar System | Window $10^{-8} \lesssim g_{\mathrm{cut}} \le 5.6\times10^{-7}\,\mathrm{m/s^2}$; the upper end uses ephemeris tolerances without a source (**to verify**, KNOWN_ISSUES 1.2d) | ETNO signal after orbit refit (EXEC_08 task 2.1) |
| Clusters (CLASH) | **Under re-verification:** the earlier factor $2.73$ came from 8 hand-entered rows, not the published data (KNOWN_ISSUES 1.2d) | Redo with the 84 published CLASH measurements |
| Cosmology (M12) | Static tired light falsified by SNIa time dilation (published summary value) and Pantheon+ + DESI BAO ($\Delta$AIC computed); FIRAS monopole fit ($T = 2.7250$ K, $\chi^2 = 45/41$) limits a tired-light CMB redshift to $z < 3.3\times10^{-5}$ | Acoustic FLRW dynamics |
| Gravitational waves | Not described: spin-2 no-go proven (`M00_Spin2NoGo.lean`) | Minimal tensor extension (EXEC_08, task 3.3) |
| N bodies / preferred frame | The Galilean superposition of inflows fails, but M00 is Lorentz-invariant at $c_L = c$ (`verification/test_m00_audit.py`); DE421 benchmarks use GR EIH | Flow law for moving sources that keeps lensing (EXEC_08, task 1.7) |
| Frame dragging | The transverse sector gives the exact Lense-Thirring shape (rotlet) | Derive the amplitude $2GJ/c^2$ (EXEC_08, task 1.6) |

## Key Documentation

- [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md): methodological rules, claim taxonomy, and falsifiability requirements.
- [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md): open physical inconsistencies, corrected errors, and circularities.
- [`PENDING.md`](PENDING.md) and [`LAST_CONTEXT.md`](LAST_CONTEXT.md): prioritized work list and latest session state.
- [`plans/EXEC_08_MASTER_ROADMAP.md`](plans/EXEC_08_MASTER_ROADMAP.md): **master roadmap** (Gates 0-6, 33 tasks, kill switches), with the agent-readable [`plans/roadmap_manifest.json`](plans/roadmap_manifest.json), the Gate 1 audit [`plans/AUDIT_01_M00_COHERENCE.md`](plans/AUDIT_01_M00_COHERENCE.md) and the [`plans/VSV_VS_GR_SCORECARD.md`](plans/VSV_VS_GR_SCORECARD.md).
- [`plans/`](plans/): execution plans `EXEC_01`-`EXEC_08` with acceptance and falsification criteria.
- [`index.md`](index.md): abstracts and summaries of all modules.
- [`AGENTS.md`](AGENTS.md): repository tree, document catalog, style prohibitions, and commit workflow.
- [`CITATION.cff`](CITATION.cff): citation metadata.

## Repository Structure

```text
.
├── VSV/                # Conceptual prior-art records (short and extended)
├── M00/                # Unified effective action (amplitude, phase and transverse sectors)
├── M01/ ... M11/       # Technical notes (exclusion floor, screening, gravity, Maxwell, acoustic metric, memory)
├── M12/                # Cosmological hard filters (Pantheon+, DESI BAO, SNIa time dilation, CMB)
├── M13/                # Explicit exclusion EoS and emergent acoustic quantization
├── M14/                # Superfluid-normal cutoff closure: SPARC, CLASH, DF2/DF4 EFE gate
├── experiments/        # JAX Solar System vs. DE421, ETNO/Voyager, COSMOSWeb/JADES mass benchmarks
├── verification/       # SymPy/SciPy tests (pytest) and M07 core BVP solver
├── formal/             # Lean 4 proofs (10 modules, no sorry)
└── plans/              # Execution plans and roadmaps
```

## M-Series Overview

| Module | Topic | Main File |
| :--- | :--- | :--- |
| **VSV** | Conceptual prior-art records (short & extended) | [`VSV/vsv_foundations_short.tex`](VSV/vsv_foundations_short.tex) |
| **M00** | Unified effective action; amplitude/phase sectors and consistency conditions | [`M00/M00_unified_effective_action.tex`](M00/M00_unified_effective_action.tex) |
| **M01** | Exclusion floor ($\Pi = 1/(D+1)$) variational closure | [`M01/M01_v01/M01_exclusion_floor_v01.tex`](M01/M01_v01/M01_exclusion_floor_v01.tex) |
| **M02** | Modified Helmholtz / Yukawa screening ($\lambda = \ell_0\sqrt{D+1}$) | [`M02/M02_dimensional_screening.tex`](M02/M02_dimensional_screening.tex) |
| **M03** | Kepler/Hales void-fraction admissibility bound in $\mathbb{R}^3$ | [`M03/M03_kepler_void_fraction.tex`](M03/M03_kepler_void_fraction.tex) |
| **M06** | Pressure-driven interaction law and contact-limit consistency | [`M06/M06_pressure_interaction_law.tex`](M06/M06_pressure_interaction_law.tex) |
| **M07** | Plummer-regularized potential, Newtonian limit, and $r_p$ calibration | [`M07/M07_regularized_pressure_potential.tex`](M07/M07_regularized_pressure_potential.tex) |
| **M08** | No-go for static polytropic closures; perihelion from acoustic-metric geodesics | [`M08/M08_polytropic_perihelion.tex`](M08/M08_polytropic_perihelion.tex) |
| **M09** | MacCullagh-type transverse sector and vacuum Maxwell recovery | [`M09/M09_transverse_maxwell_recovery.tex`](M09/M09_transverse_maxwell_recovery.tex) |
| **M10** | Acoustic metric kinematics: lensing and Lense-Thirring hypotheses | [`M10/M10_acoustic_metric_lensing.tex`](M10/M10_acoustic_metric_lensing.tex) |
| **M11** | Hydrodynamic reinterpretation of gravitational memory and BMS | [`M11/M11_gravitational_memory.tex`](M11/M11_gravitational_memory.tex) |
| **M12** | Cosmological hard filters; pivot from tired light to acoustic FLRW | [`M12/test_cosmology_hard_filters.py`](M12/test_cosmology_hard_filters.py) |
| **M13** | Explicit exclusion EoS and emergent quantization mapping | [`M13/M13_emergent_quantization.tex`](M13/M13_emergent_quantization.tex) |
| **M14** | Superfluid-normal cutoff closure for galaxies, Solar System, and clusters | [`M14/M14_superfluid_phase_cutoff.tex`](M14/M14_superfluid_phase_cutoff.tex) |

Scope: the gravity/cosmology program is M00–M03 and M06–M14. Branches that are not derived from the M00 action are quarantined in [`exploratory/disconnected_branches/`](exploratory/disconnected_branches/README.md) and are not part of any result reported here.

## Verification

```bash
python -m pytest verification/test_vsv_math.py verification/test_ppn_m00.py -v
python verification/solve_m07_core_bvp.py
cd formal && lake build
```

The same checks run in GitHub Actions ([`.github/workflows/verify.yml`](.github/workflows/verify.yml)).

## Authors

- **Agustin Diaz-Cano** (National Technological University, UTN) - [ORCID: 0009-0001-4336-490X](https://orcid.org/0009-0001-4336-490X)
- **Lucas Benjamin Diaz-Cano** (Independent Researcher) - [ORCID: 0009-0003-9321-9334](https://orcid.org/0009-0003-9321-9334)
