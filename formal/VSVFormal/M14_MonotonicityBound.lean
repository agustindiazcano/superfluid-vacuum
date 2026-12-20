/-!
# M14: Gravitational Monotonicity and Mechanical Stability Bound

Formalizes the pure algebraic core of M14's gravitational stability theorem for
`g_eff(g) = g + 0.5*(sqrt(g^2 + 4*g*g_sat) - g)*exp(-g/g_cut)`:
1. Exact sum-of-squares (SOS) identity proving `(u^2 + 2u + 2)^2 > 20*u` for all
   rational `u = a/b` (`b > 0`). Combined with `exp(u) >= 1 + u + u^2/2` and
   `Delta(x) < sqrt(x)`, this certifies `dg_eff/dg > 0` for all `g > 0`
   whenever `g_cut / g_sat >= 1/5` (i.e. `5*g_cut >= g_sat`).
2. Exact cleared-denominator discriminant factorization `c1^2 - c2 = D(t)/4`
   used in the exact criticality threshold `r_crit = 0.03496375246...`.
-/

namespace VSV.M14

/-- Exact sum-of-squares identity establishing `(u^2 + 2u + 2)^2 - 20u > 0`
    for all `u = a/b` with `b != 0`. -/
theorem monotonicity_sos_identity (a b : Int) :
    3 * ((a * a + 2 * a * b + 2 * b * b) * (a * a + 2 * a * b + 2 * b * b)
         - 20 * a * b * b * b) =
    3 * ((a * a + 2 * a * b - b * b) * (a * a + 2 * a * b - b * b))
    + 2 * ((3 * a - 2 * b) * (3 * a - 2 * b) * (b * b))
    + b * b * b * b := by
  grind

private theorem sq_nonneg (x : Int) : 0 ≤ x * x := by
  rcases Int.le_total 0 x with h | h
  · exact Int.mul_nonneg h h
  · have hneg : 0 ≤ (-x) * (-x) := Int.mul_nonneg (by omega) (by omega)
    have heq : (-x) * (-x) = x * x := by grind
    omega

/-- Cleared-denominator strict inequality `(u^2 + 2u + 2)^2 > 20*u` for all
    `b > 0`, certifying gravitational monotonicity `dg_eff/dg > 0` for all
    `g_cut >= g_sat / 5`. -/
theorem monotonicity_sufficient_one_fifth_core (a b : Int) (hb : 0 < b) :
    20 * a * b * b * b <
    (a * a + 2 * a * b + 2 * b * b) * (a * a + 2 * a * b + 2 * b * b) := by
  have hsos := monotonicity_sos_identity a b
  have hb2 : 0 < b * b := Int.mul_pos hb hb
  have hb4 : 0 < b * b * b * b := by
    have := Int.mul_pos hb2 hb2
    grind
  have hsq1 : 0 ≤ (a * a + 2 * a * b - b * b) * (a * a + 2 * a * b - b * b) :=
    sq_nonneg (a * a + 2 * a * b - b * b)
  have hsq2 : 0 ≤ (3 * a - 2 * b) * (3 * a - 2 * b) :=
    sq_nonneg (3 * a - 2 * b)
  have hterm2 : 0 ≤ (3 * a - 2 * b) * (3 * a - 2 * b) * (b * b) :=
    Int.mul_nonneg hsq2 (by omega)
  have h3pos :
      0 < 3 * ((a * a + 2 * a * b + 2 * b * b) * (a * a + 2 * a * b + 2 * b * b)
               - 20 * a * b * b * b) := by
    rw [hsos]
    omega
  omega

/-- Exact cleared-denominator discriminant factorization `c1^2 - c2 = D(t)/4`
    for `t = p/q`. -/
theorem crit_discriminant_cleared (p q : Int) :
    q * (q - p) * (q - p) + (q - p) * (q + p) * (q + p) =
    (q - p) * (2 * q * q + p * q + p * p) := by
  grind

end VSV.M14
