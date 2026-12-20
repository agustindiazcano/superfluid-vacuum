/-!
# M00/M13: Combined Stability, Subluminal Causality, and Gruneisen Window

Formalizes the exact intersection of three physical constraints in M00/M09/M13
for general D-dimensional exclusion floor `Pi_hat = 1/(D+1)` and bare modulus
ratio `alpha = c_{L,0}^2 / c^2 = rho0^2 * lam / mu_m`:
1. Acoustic stability (`c_L^2 > 0`): `beta > -1` (automatic for `beta >= 0`).
2. Subluminal causality (`c_L^2 <= c_T^2 = c^2`): `alpha * (1 + beta) <= 1`.
3. Positive Gruneisen coupling (`Gamma_0 > 0`): `beta < D / (3*D + 4)`
   (`beta < 3/13` in D = 3).

Proves:
- In D = 3, hard-core stiffening is bounded by `1 + beta < 16/13`.
- Regime 1 (`alpha <= 13/16`): Gruneisen automatically guarantees causality.
- Regime 3 (`alpha > 1`, including M09 strict incompressibility `lam -> inf`):
  No-Go, no causal solution exists for any `beta >= 0`.
- M08 sound-speed ratio (`c_L^2 = c^2 / 6`) forces `13/96 < alpha <= 1/6`.
- Strict antitone monotonicity of `Gamma_0(beta)`.
-/

namespace VSV.M00M13

/-- General D-dimensional Gruneisen window `beta < D/(3D+4)` for `beta = b/d`. -/
theorem gruneisen_D_window_iff (D b d : Int) :
    0 < d * D - b * (3 * D + 4) ↔ b * (3 * D + 4) < d * D := by
  omega

/-- In D = 3, `beta < 3/13` implies hard-core stiffening `1 + beta < 16/13`. -/
theorem combined_window_3d_stiffening (b d : Int)
    (_hb : 0 ≤ b) (_hd : 0 < d) (hgrun : 13 * b < 3 * d) :
    13 * (d + b) < 16 * d := by
  omega

/-- Regime 1 (`alpha <= 13/16`): Gruneisen automatically enforces strict causality. -/
theorem regime1_gruneisen_implies_causality (lam_n mu_n b d : Int)
    (hlam : 0 < lam_n) (_hmu : 0 < mu_n) (hb : 0 ≤ b) (hd : 0 < d)
    (halpha : 16 * lam_n ≤ 13 * mu_n) (hgrun : 13 * b < 3 * d) :
    lam_n * (d + b) < mu_n * d := by
  have h1 : 13 * (d + b) < 16 * d := combined_window_3d_stiffening b d hb hd hgrun
  have h2 : lam_n * (13 * (d + b)) < lam_n * (16 * d) :=
    Int.mul_lt_mul_of_pos_left h1 hlam
  have h3 : (16 * lam_n) * d ≤ (13 * mu_n) * d :=
    Int.mul_le_mul_of_nonneg_right halpha (by omega)
  have h4 : 13 * (lam_n * (d + b)) < 13 * (mu_n * d) := by grind
  omega

/-- Regime 3 (`alpha > 1`, including strict incompressibility limit):
    no causal solution exists for any `beta >= 0`. -/
theorem no_causal_solution_when_alpha_gt_one (lam_n mu_n b d : Int)
    (hlam : 0 < lam_n) (hb : 0 ≤ b) (hd : 0 < d)
    (halpha : mu_n < lam_n) :
    mu_n * d < lam_n * (d + b) := by
  have h1 : mu_n * d < lam_n * d := Int.mul_lt_mul_of_pos_right halpha hd
  have h2 : 0 ≤ lam_n * b := Int.mul_nonneg (by omega) hb
  have h3 : lam_n * (d + b) = lam_n * d + lam_n * b := Int.mul_add lam_n d b
  omega

/-- M08 compatibility interval: `c_L^2 = c^2 / 6` and `0 <= beta < 3/13`
    uniquely bracket `13/96 < alpha <= 1/6`. -/
theorem m08_alpha_interval_3d (lam_n mu_n b d : Int)
    (hlam : 0 < lam_n) (_hmu : 0 < mu_n) (hb : 0 ≤ b) (hd : 0 < d)
    (hgrun : 13 * b < 3 * d)
    (hm08 : 6 * lam_n * (d + b) = mu_n * d) :
    13 * mu_n < 96 * lam_n ∧ 6 * lam_n ≤ mu_n := by
  constructor
  · have h1 : 13 * (d + b) < 16 * d := by omega
    have h2 : 13 * (6 * lam_n * (d + b)) < 6 * lam_n * (16 * d) := by
      have hpos : 0 < 6 * lam_n := by omega
      have := Int.mul_lt_mul_of_pos_left h1 hpos
      grind
    rw [hm08] at h2
    have h3 : 13 * mu_n * d < 96 * lam_n * d := by grind
    exact Int.lt_of_mul_lt_mul_right h3 (by omega)
  · have h1 : 6 * lam_n * d ≤ 6 * lam_n * (d + b) := by
      have hnonneg : 0 ≤ 6 * lam_n := by omega
      have := Int.mul_nonneg hnonneg hb
      grind
    rw [hm08] at h1
    exact Int.le_of_mul_le_mul_right h1 hd

/-- Strict antitone numerator identity for `Gamma_0(beta)`. -/
theorem gamma0_strict_antitone_num (p q b1 d1 b2 d2 : Int) :
    (d1 * (q - p) - b1 * (3 * q + p)) * (d2 + b2) -
    (d2 * (q - p) - b2 * (3 * q + p)) * (d1 + b1) =
    4 * q * (b2 * d1 - b1 * d2) := by
  grind

end VSV.M00M13
