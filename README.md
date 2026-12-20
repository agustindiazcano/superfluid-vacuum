# Volumetric Superfluid Vacuum (VSV)

Research program exploring whether gravitation, localized matter structures, transverse wave propagation, effective quantization, and cosmological observables can be modeled as regimes of a single physical substrate: a saturated incompressible superfluid medium with a volumetric exclusion floor ($\widehat{\Pi} = 1/(D+1)$, giving $\widehat{\Pi} = 1/4$ in $D = 3$).

## Status

This repository contains an active, modular research program. It is **not** a closed or validated theory. Every document distinguishes explicitly between ontology, definitions, ansatze, constitutive closures, conditional propositions, empirical fits, and open problems (see [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md)).

Open mathematical errors, cross-module tensions, and negative or unfavorable empirical results are tracked in [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md).

## Key Documentation

- [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md): methodological rules, claim taxonomy, and falsifiability requirements.
- [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md): current physical inconsistencies (EoS mismatch across M08/M09/M13, sign and dimensional bugs in M13, circularities, and Pantheon+ comparison).
- [`index.md`](index.md): abstracts and summaries of all modules.
- [`AGENTS.md`](AGENTS.md): repository tree, document catalog, style prohibitions, and commit workflow.
- [`CITATION.cff`](CITATION.cff): citation metadata.

## Repository Structure

```text
.
├── VSV/                # Conceptual prior-art records (short and extended)
├── M01/ ... M11/       # Modular technical notes (exclusion floor, gravity, Maxwell, acoustic metric, memory)
├── M12/                # Pantheon+SH0ES cosmological fit (full STAT+SYS covariance) and plots
├── M13/                # Explicit EoS and emergent acoustic quantization note
├── bottle*.py          # Exploratory numerical simulations
├── test.py             # Auxiliary numerical tests
└── extract_info.py     # Script generating index.md summaries
```

## M-Series Overview

| Module | Topic | Main File |
| :--- | :--- | :--- |
| **VSV** | Conceptual prior-art records (short & extended) | [`VSV/vsv_foundations_short.tex`](VSV/vsv_foundations_short.tex) |
| **M01** | Exclusion floor ($\Pi = 1/(D+1)$) variational closure | [`M01/M01_v01/M01_exclusion_floor_v01.tex`](M01/M01_v01/M01_exclusion_floor_v01.tex) |
| **M02** | Modified Helmholtz / Yukawa screening ($\lambda = \ell_0\sqrt{D+1}$) | [`M02/M02_dimensional_screening.tex`](M02/M02_dimensional_screening.tex) |
| **M03** | Kepler/Hales void-fraction admissibility bound in $\mathbb{R}^3$ | [`M03/M03_kepler_void_fraction.tex`](M03/M03_kepler_void_fraction.tex) |
| **M04** | Diophantine non-resonance ansatz for vortex-ring flows on $T^2$ | [`M04/M04_diophantine-vortex-nonresonance.tex`](M04/M04_diophantine-vortex-nonresonance.tex) |
| **M05** | Hollow-core vortex spectral stability and variational appendix | [`M05/M05_hollow_core_spectral.tex`](M05/M05_hollow_core_spectral.tex) |
| **M06** | Pressure-driven interaction law and contact-limit consistency | [`M06/M06_pressure_interaction_law.tex`](M06/M06_pressure_interaction_law.tex) |
| **M07** | Plummer-regularized potential, Newtonian limit, and $r_p$ calibration | [`M07/M07_regularized_pressure_potential.tex`](M07/M07_regularized_pressure_potential.tex) |
| **M08** | Polytropic medium correction and Mercury perihelion ($\gamma = 1/6$) | [`M08/M08_polytropic_perihelion.tex`](M08/M08_polytropic_perihelion.tex) |
| **M09** | MacCullagh-type transverse sector and vacuum Maxwell recovery | [`M09/M09_transverse_maxwell_recovery.tex`](M09/M09_transverse_maxwell_recovery.tex) |
| **M10** | Acoustic metric kinematics: lensing and Lense-Thirring hypotheses | [`M10/M10_acoustic_metric_lensing.tex`](M10/M10_acoustic_metric_lensing.tex) |
| **M11** | Hydrodynamic reinterpretation of gravitational memory and BMS | [`M11/M11_gravitational_memory.tex`](M11/M11_gravitational_memory.tex) |
| **M12** | Pantheon+SH0ES SNIa empirical fit (STAT+SYS covariance) | [`M12/LIGHT2.py`](M12/LIGHT2.py) |
| **M13** | Explicit exclusion EoS and emergent quantization mapping | [`M13/M13_emergent_quantization.tex`](M13/M13_emergent_quantization.tex) |

## Empirical Benchmark (M12)

The script [`M12/LIGHT2.py`](M12/LIGHT2.py) tests VSV distance-modulus parametrizations directly against the Pantheon+SH0ES dataset using the full STAT+SYS covariance matrix:

- **$\Lambda$CDM (2 params):** $\chi^2/\mathrm{dof} = 0.8839$, $\mathrm{AIC} = 1407.7$
- **VSV-$\beta$ (2 params, $\beta \approx 0.710$):** $\chi^2/\mathrm{dof} = 0.8895$, $\mathrm{AIC} = 1416.6$ ($\Delta\mathrm{AIC} = +8.9$)
- **VSV pure (1 param):** $\chi^2/\mathrm{dof} = 0.951$, $\mathrm{AIC} = 1512.7$ ($\Delta\mathrm{AIC} = +105.0$)

$\Lambda$CDM outperforms the current VSV parametrizations on Pantheon+ alone, and harder cosmological tests (SNIa time dilation, CMB blackbody spectrum, BAO) remain open.

## Authors

- **Agustin Diaz-Cano** (National Technological University, UTN) - [ORCID: 0009-0001-4336-490X](https://orcid.org/0009-0001-4336-490X)
- **Lucas Benjamin Diaz-Cano** (Independent Researcher) - [ORCID: 0009-0003-9321-9334](https://orcid.org/0009-0003-9321-9334)
