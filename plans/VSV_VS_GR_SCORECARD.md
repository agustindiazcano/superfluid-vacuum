# Scorecard: VSV vs GR + ΛCDM vs MOND (draft, task 6.1)

**Date:** 2026-12-20. Rule: an axis may say *GANA VSV* only if it has a verifier file and a public deciding experiment. Status values: GANA VSV / EMPATA / PIERDE / BLOQUEADO / PENDIENTE.

| # | Axis | VSV status | VSV free parameters | Verifier | Deciding experiment |
| --- | --- | --- | --- | --- | --- |
| 1 | Solar System 1PN, one mass (Mercury, Cassini, lensing) | EMPATA (identical to GR) | 0 | `verification/test_ppn_m00.py`, `experiments/solar_system/solar_system_benchmark_jax.py` | DE421, Cassini |
| 2 | Preferred frame and N bodies | BLOQUEADO (the Galilean prescription fails; M00 is Lorentz-invariant at c_L = c; the law for moving sources is missing) | 0 | `verification/test_m00_audit.py` | LLR, planetary ephemerides, J1738+0333 |
| 3 | WEP / SEP | BLOQUEADO (universal coupling is a hypothesis) | 0 (assumed) | `verification/test_m00_audit.py` | MICROSCOPE, PSR J0337+1715 |
| 4 | Frame dragging | BLOQUEADO (the transverse rotlet gives the exact shape; the amplitude is not yet derived) | 0 (if derived) | `verification/test_m00_audit.py` | GP-B, LAGEOS/LARES |
| 5 | Outer Solar System 30–400 AU (`g_cut`) | PENDIENTE (the only distinctive prediction) | 1 (`g_cut`) | `experiments/solar_system/` | Pioneer, New Horizons, Sedna/ETNOs |
| 6 | Rotation curves (SPARC) | EMPATA with MOND (same interpolating function); beats ΛCDM-AM in ΔBIC | 1 global (`g_sat`) | `M14/` | SPARC |
| 7 | Gaia wide binaries and EFE dwarfs | PENDIENTE (inherits MOND's verdict) | 0 more | `experiments/galaxies/` (to be written) | El-Badry 2021, DF2/DF4 |
| 8 | Galaxy clusters | PENDIENTE (the factor 2.73 came from 8 hand-entered rows; redo with the 84 published CLASH measurements) | — | `M14/cluster_benchmark_clash.py` (to be rewritten) | CLASH, Bullet Cluster |
| 9 | Cosmological background | EMPATA (acoustic FLRW = FLRW; FIRAS monopole fitted from the published spectrum, `M12/firas_fit.py`) | same as ΛCDM | `M12/test_cosmology_hard_filters.py` | Pantheon+, DESI BAO |
| 10 | CMB perturbations, fσ8 | BLOQUEADO (no clustering component) | — | — | Planck, KiDS, DES |
| 11 | Gravitational waves | PIERDE (spin-2 no-go, valid for fluids and elastic solids) | — | `formal/VSVFormal/M00_Spin2NoGo.lean` | GW170817, Hulse–Taylor, GW170814 |
| 12 | Strong field (shadows, echoes) | BLOQUEADO (identical shadow if the core lies inside r_s) | — | `M00/M00_spin2_and_strong_field.md` | EHT, GWOSC |

**Current balance (corrected 2026-12-20):** VSV does not win on any axis. It ties on 3, loses on 1 (gravitational waves) and is blocked or pending on 8. The cluster axis is pending until the published CLASH data are used (KNOWN_ISSUES 1.2d). Two earlier "PIERDE" verdicts (axes 2 and 4) assumed an irrotational Galilean fluid, which M00 is not. The only distinctive prediction (axis 5) is still untested.
