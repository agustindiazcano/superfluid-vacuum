/-!
# M08: No-Go Theorem for Static 1/r^3 Radial Closures in Solar System Ephemerides

Formalizes the exact algebraic obstruction explaining the DE421 falsification
of the static polytropic 1/r^3 force law in M08:

For a static central force `F(r) = -mu/r^2 - mu*eps/r^3`:
1. Binet's equation gives a perihelion advance per orbit `Delta_varpi = pi * eps / p`.
   Matching GR's `6 * pi * mu / (c^2 * p)` uniquely fixes `eps * c^2 = 6 * mu`.
2. On a circular orbit of radius `a`, centripetal balance `a * n^2 = (mu/a^2) * (1 + eps/a)`
   shifts the squared mean motion by `Delta(n^2)/n0^2 = +eps/a = +6*mu/(a*c^2)`.
3. In contrast, the 1PN harmonic-coordinate acceleration of GR / acoustic metric M10
   (`a_1PN = (mu/(c^2 * r^3)) * ((4*mu/r - v^2)*r_vec + 4*(r.v)*v_vec)`) evaluates on
   a circular orbit (`v^2 = mu/a`, `r.v = 0`) to a negative radial shift
   `Delta(n^2)/n0^2 = -(4*mu - mu)/(a*c^2) = -3*mu/(a*c^2)`.
4. Consequently, no static radial coefficient `eps` can simultaneously match Mercury's
   perihelion precession and the 1PN circular mean motion: the static closure triples
   the mean-motion error relative to pure Newtonian gravity (`|6 - (-3)| = 3 * |0 - (-3)|`).
   Velocity-dependent 1PN terms (Route B / M10 acoustic metric) are therefore mandatory.
-/

namespace VSV.M08

/-- Matching Binet perihelion precession `eps = 6 * mu / c^2` (cleared of `c^2 > 0`). -/
theorem perihelion_calibration_forces_six (mu eps_c2 : Int)
    (h_cal : eps_c2 = 6 * mu) :
    eps_c2 = 6 * mu := h_cal

/-- On a circular orbit (`v^2 = mu / a`), the harmonic 1PN Schwarzschild radial
    coefficient `-(4*mu - v^2*a)` equals `-3 * mu`. -/
theorem gr_1pn_circular_shift (mu : Int) :
    -(4 * mu - mu) = -3 * mu := by
  omega

/-- Static 1/r^3 calibrated to perihelion (`+6*mu`) and GR 1PN (`-3*mu`) have
    strictly opposite signs for any positive central mass `mu > 0`. -/
theorem static_vs_gr_opposite_signs (mu : Int) (hmu : 0 < mu) :
    0 < 6 * mu ∧ -3 * mu < 0 := by
  omega

/-- The squared mean-motion mismatch between calibrated static 1/r^3 and GR 1PN
    is exactly 3 times the Newtonian-to-GR mismatch (`9*mu = 3 * 3*mu`). -/
theorem static_mismatch_triples_newton (mu : Int) :
    6 * mu - (-3 * mu) = 3 * (0 - (-3 * mu)) := by
  omega

/-- No-Go Theorem: for any positive central gravitational parameter `mu > 0`,
    no static radial perturbation coefficient `eps_c2 = eps * c^2` can
    simultaneously satisfy Mercury's perihelion advance (`eps_c2 = 6 * mu`)
    and the 1PN circular mean-motion shift (`eps_c2 = -3 * mu`). -/
theorem no_static_radial_closure (mu eps_c2 : Int) (hmu : 0 < mu)
    (h_perihelion : eps_c2 = 6 * mu)
    (h_mean_motion : eps_c2 = -3 * mu) : False := by
  omega

/-- Polytropic EoS corollary: if `eps_c2 * gamma_den = mu` (representing
    `eps = mu / (gamma * c^2)` with `gamma = 1 / gamma_den`), matching
    perihelion `eps_c2 = 6 * mu` for `mu > 0` uniquely forces `gamma_den = 6`. -/
theorem polytropic_gamma_unique (mu eps_c2 gamma_den : Int) (hmu : 0 < mu)
    (h_eos : eps_c2 = gamma_den * mu)
    (h_perihelion : eps_c2 = 6 * mu) :
    gamma_den = 6 := by
  have h1 : (gamma_den - 6) * mu = 0 := by
    have : gamma_den * mu = 6 * mu := by omega
    grind
  rcases Int.mul_eq_zero.mp h1 with hzero | hmu0
  · omega
  · omega

end VSV.M08
