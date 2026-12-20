/-!
# M13: Gruneisen Parameter Sign Window (0 <= beta < (1 - Pi_hat) / (3 + Pi_hat))

Formalizes Theorem 2.1 and Corollary 2.1 of M13:
In M13, the vacuum Gruneisen parameter is
`Gamma_0 = (1 / rho_sat) * (1 - beta * (3 + Pi_hat) / (1 - Pi_hat)) / (1 + beta)`.
For `rho_sat > 0`, `beta = b / d >= 0` (`d > 0`), and `Pi_hat = p / q` (`0 < p < q`),
the positive denominator `rho_sat * (1 + beta) * (1 - Pi_hat) * q * d` is strictly positive,
so the sign of `Gamma_0` is identical to the sign of the cleared numerator:
`gamma0Num p q b d = d * (q - p) - b * (3 * q + p)`.

We prove:
1. Universal equivalence (`gamma0_pos_iff`):
   `0 < gamma0Num p q b d ↔ b * (3 * q + p) < d * (q - p)`
   (equivalently `beta < (1 - Pi_hat) / (3 + Pi_hat)`).
2. Three-dimensional bound-state window for `Pi_hat = 1/4` (`p = 1, q = 4`):
   - `0 < gamma0Num 1 4 b d ↔ 13 * b < 3 * d` (attractive well, `beta < 3/13`),
   - `gamma0Num 1 4 b d = 0 ↔ 13 * b = 3 * d` (threshold, `beta = 3/13`),
   - `gamma0Num 1 4 b d < 0 ↔ 3 * d < 13 * b` (repulsive barrier, `beta > 3/13`).
-/

namespace VSV.M13

/-- Cleared-denominator numerator of `Gamma_0` for `Pi_hat = p/q` and `beta = b/d`. -/
def gamma0Num (p q b d : Int) : Int :=
  d * (q - p) - b * (3 * q + p)

/-- Universal sign equivalence (M13 Corollary 2.1):
    `Gamma_0 > 0` iff `beta < (1 - Pi_hat) / (3 + Pi_hat)`. -/
theorem gamma0_pos_iff (p q b d : Int) :
    0 < gamma0Num p q b d ↔ b * (3 * q + p) < d * (q - p) := by
  unfold gamma0Num
  omega

/-- Universal threshold equivalence: `Gamma_0 = 0` iff `beta = (1 - Pi_hat) / (3 + Pi_hat)`. -/
theorem gamma0_zero_iff (p q b d : Int) :
    gamma0Num p q b d = 0 ↔ b * (3 * q + p) = d * (q - p) := by
  unfold gamma0Num
  omega

/-- Universal repulsive regime equivalence: `Gamma_0 < 0` iff `beta > (1 - Pi_hat) / (3 + Pi_hat)`. -/
theorem gamma0_neg_iff (p q b d : Int) :
    gamma0Num p q b d < 0 ↔ d * (q - p) < b * (3 * q + p) := by
  unfold gamma0Num
  omega

/-- 3D exclusion floor (`Pi_hat = 1/4`): attractive bound-state window `beta < 3/13`. -/
theorem gamma0_3d_attractive_iff (b d : Int) :
    0 < gamma0Num 1 4 b d ↔ 13 * b < 3 * d := by
  unfold gamma0Num
  omega

/-- 3D exclusion floor (`Pi_hat = 1/4`): vanishing threshold `beta = 3/13`. -/
theorem gamma0_3d_threshold_iff (b d : Int) :
    gamma0Num 1 4 b d = 0 ↔ 13 * b = 3 * d := by
  unfold gamma0Num
  omega

/-- 3D exclusion floor (`Pi_hat = 1/4`): repulsive hard-core regime `beta > 3/13`. -/
theorem gamma0_3d_repulsive_iff (b d : Int) :
    gamma0Num 1 4 b d < 0 ↔ 3 * d < 13 * b := by
  unfold gamma0Num
  omega

end VSV.M13
