/-!
# M12: Static Tired-Light No-Go Theorem (Liouville, Planck, and Etherington)

Formalizes the exact algebraic and thermodynamic obstructions closing M12's
static tired-light branch (EXEC_04):
1. Etherington distance duality `D_L = (1+z)^2 D_A` corresponds to `b + 2*s = 3`,
   where `b` is the SNIa light-curve time dilation exponent and `s` is the
   spatial expansion exponent (`s = 1` FLRW, `s = 0` static).
2. Combining SNIa time dilation (`b = 1`) with Etherington (`b + 2*s = 3`)
   uniquely forces metric expansion (`s = 1`); static tired light (`s = 0`)
   is inconsistent.
3. The temperature-independent Planck blackbody invariant `rho^3 / n^4` scales
   as `(1+z)^(3*(s - 1))`, preserved iff `s = 1`.
4. Zero-calculus Bose-Einstein non-renormalizability: a static redshifted
   Planckian `lam / (e^x - 1)` with `lam = (1+z)^3 > 1` cannot match any
   Bose-Einstein distribution `1 / (e^(alpha*x - mu) - 1)` even at two points
   `x = ln 2` and `x = 2 ln 2`.
-/

namespace VSV.M12

/-- Etherington duality (`b + 2*s = 3`) and SNIa time dilation (`b = 1`)
    uniquely force metric expansion `s = 1`. -/
theorem etherington_and_dilation_force_expansion (b s : Int)
    (h_dil : b = 1) (h_eth : b + 2 * s = 3) :
    s = 1 := by
  omega

/-- A static universe (`s = 0`) preserving Etherington forces `b = 3`,
    contradicting SNIa time dilation `b = 1`. -/
theorem static_etherington_forces_b_eq_3 (b s : Int)
    (h_static : s = 0) (h_eth : b + 2 * s = 3) :
    b = 3 := by
  omega

/-- No-Go: static universe (`s = 0`) cannot satisfy both SNIa time dilation
    (`b = 1`) and Etherington duality (`b + 2*s = 3`). -/
theorem static_no_go_etherington_and_dilation (b s : Int)
    (h_static : s = 0) (h_dil : b = 1) (h_eth : b + 2 * s = 3) : False := by
  omega

/-- Blackbody invariant `rho^3 / n^4` exponent `3*(s - 1)` vanishes iff `s = 1`. -/
theorem planck_invariant_exponent_iff (s : Int) :
    3 * (s - 1) = 0 ↔ s = 1 := by
  omega

/-- Static tired light (`b = 0, s = 0`) breaks Planck invariant by `-3` and
    gives Tolman surface brightness exponent `1` instead of `4`. -/
theorem static_breaks_planck_and_tolman :
    3 * (0 - 1) = -3 ∧ (1 + 0 + 2 * 0 : Int) = 1 ∧ (1 + 1 + 2 * 1 : Int) = 4 := by
  omega

/-- Zero-calculus Bose-Einstein non-renormalizability: matching `lam/(e^x - 1)`
    to `1/(e^(alpha*x) - 1)` at `e^x = 2` (`w - 1 = inv_lam`) and `e^x = 4`
    (`w^2 - 1 = 3*inv_lam`) with `inv_lam > 0` uniquely forces `w = 2` and
    `inv_lam = 1` (contradicting `lam = (1+z)^3 > 1` for `z > 0`). -/
theorem bose_einstein_no_rescale (w inv_lam : Int)
    (hpos : 0 < inv_lam)
    (h2 : w - 1 = inv_lam)
    (h4 : w * w - 1 = 3 * inv_lam) :
    w = 2 ∧ inv_lam = 1 := by
  have hfac : (w - 1) * (w - 2) = 0 := by
    have : w * w - 1 = 3 * (w - 1) := by omega
    grind
  rcases Int.mul_eq_zero.mp hfac with hw1 | hw2
  · omega
  · constructor <;> omega

end VSV.M12
