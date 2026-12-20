/-!
# M00/M07: Mass-Gap and Yukawa Separation Theorem

Formalizes the algebraic core of EXEC_02's mass-gap obstruction:
In M00, positive curvature `U''(rho0) = lam + 6*mu / (rho0*(1-Pi))^4 > 0`
coupled to the Madelung gradient term generates a strictly positive squared
inverse healing length `kappa^2 = 4*m^2*rho0*U''(rho0)/hbar^2 > 0`.
1. `kappa^2 > 0` bounds the Fourier propagator `1/(k^2 + kappa^2) <= 1/kappa^2`,
   removing the gapless `1/k^2` Newtonian Poisson pole.
2. Using `exp(u) > 1 + u + u^2/2`, the Yukawa force ratio `(1+u)*exp(-u)` is
   strictly below `1/M` for every integer `M >= 1` and `u >= 2*M`.
3. Consequently, no single massive density mode can simultaneously generate
   finite M02 Yukawa screening (`kappa^2 > 0`) and unscreened M07 Newtonian
   `1/r` gravity (`kappa^2 = 0`); long-range gravity requires a gapless mode.
-/

namespace VSV.M00M07

/-- Positive potential curvature `U''(rho0) > 0` (cleared of `(rho0*(1-Pi))^4`)
    forces strictly positive squared inverse healing length `kappa^2`. -/
theorem mass_gap_strictly_pos (lam mu gap4 m_sq rho0 : Int)
    (hlam : 0 < lam) (hmu : 0 ≤ mu) (hgap : 0 < gap4)
    (hm : 0 < m_sq) (hrho : 0 < rho0) :
    0 < 4 * m_sq * rho0 * (lam * gap4 + 6 * mu) := by
  have h1 : 0 < lam * gap4 := Int.mul_pos hlam hgap
  have h2 : 0 < lam * gap4 + 6 * mu := by omega
  have h3 : 0 < 4 * m_sq := by omega
  have h4 : 0 < 4 * m_sq * rho0 := Int.mul_pos h3 hrho
  exact Int.mul_pos h4 h2

/-- Quadratic Yukawa force-suppression bound: since `exp(u) > 1 + u + u^2/2`,
    for every `M >= 1` and `u >= 2*M`, `(1+u)/(1+u+u^2/2) < 1/M` (cleared). -/
theorem yukawa_force_suppression (M u : Int) (hM : 1 ≤ M) (hu : 2 * M ≤ u) :
    2 * M * (1 + u) < 2 + 2 * u + u * u := by
  have hdiff :
      (2 + 2 * u + u * u) - 2 * M * (1 + u) =
      (u - 2 * M) * (u + 2) + 2 * M + 2 := by
    grind
  have h1 : 0 ≤ u - 2 * M := by omega
  have h2 : 0 ≤ u + 2 := by omega
  have h3 : 0 ≤ (u - 2 * M) * (u + 2) := Int.mul_nonneg h1 h2
  omega

/-- No single mode satisfies both M02 finite screening (`kappa2 > 0`) and
    gapless Newtonian `1/r` gravity (`kappa2 = 0`). -/
theorem mass_gap_excludes_newtonian_pole (kappa2 : Int)
    (h_m02 : 0 < kappa2) (h_m07_newton : kappa2 = 0) : False := by
  omega

/-- Fourier propagator gap bounds: `k^2 < k^2 + kappa2` and `kappa2 <= k^2 + kappa2`. -/
theorem propagator_gap_bounds (k2 kappa2 : Int) (hk : 0 ≤ k2) (hgap : 0 < kappa2) :
    k2 < k2 + kappa2 ∧ kappa2 ≤ k2 + kappa2 := by
  omega

end VSV.M00M07
