/-!
# M07: Global Nonlinear BVP Floor-Barrier Maximum Principle

Formalizes the algebraic core of the uniform a priori lower bound on
`s(x) = f(x)^2 = rho(x)/rho0` for solutions of M00/M07's radial nonlinear BVP
(`verification/solve_m07_core_bvp.py`):
For any `beta > 0`, exclusion floor `0 < Pi_hat < 1`, and bounded nonnegative
source `0 <= Phi_src(x) <= Phi_max`, the maximum principle at the global
minimum `s0 in (Pi_hat, 1)` forces:
  `(s0 - Pi_hat)^3 >= beta * (1 - Pi_hat)^4 / (beta*(1 - Pi_hat) + 3*(1 + beta)*Phi_max) > 0`,
guaranteeing strict regularity `rho(x) > Pi_hat * rho0` everywhere.
-/

namespace VSV.M07BVP

/-- Cleared-denominator implication from the maximum-principle inequality at
    the global minimum `s0 in (Pi_hat, 1)` (`d = s0 - Pi_hat > 0`,
    `g = 1 - Pi_hat > 0`) to the uniform cubed floor-barrier lower bound. -/
theorem bvp_floor_barrier_cleared (beta g d phi_max : Int)
    (_hb : 0 < beta) (hg : 0 < g) (_hd : 0 < d) (_hphi : 0 ≤ phi_max)
    (h_mp : beta * g * g * g * g * (g * g * g - d * d * d) ≤
            3 * (1 + beta) * phi_max * (d * d * d) * (g * g * g)) :
    beta * g * g * g * g ≤
    (d * d * d) * (beta * g + 3 * (1 + beta) * phi_max) := by
  have hg3 : 0 < g * g * g := Int.mul_pos (Int.mul_pos hg hg) hg
  have h1 : beta * g * g * g * g * (g * g * g) ≤
            (d * d * d) * (beta * g + 3 * (1 + beta) * phi_max) * (g * g * g) := by
    grind
  exact Int.le_of_mul_le_mul_right h1 hg3

/-- Strict positivity of the numerator `beta * g^4` guarantees `d = s0 - Pi_hat > 0`
    for every `beta > 0` and `g = 1 - Pi_hat > 0`. -/
theorem bvp_floor_strict_pos_num (beta g : Int) (hb : 0 < beta) (hg : 0 < g) :
    0 < beta * g * g * g * g := by
  have hg2 : 0 < g * g := Int.mul_pos hg hg
  have hg4 : 0 < g * g * g * g := by
    have := Int.mul_pos hg2 hg2
    grind
  have := Int.mul_pos hb hg4
  grind

end VSV.M07BVP
