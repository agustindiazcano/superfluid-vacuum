/-!
# M07: Regularized Plummer Force Peak and Derivative Sign

Formalizes the algebraic core of Corollary 8.1 in M07:
For `F(r) = G * M1 * m2 * r / (r^2 + Pi_c)^(3/2)`, the radial derivative satisfies
`F'(r) = G * M1 * m2 * (Pi_c - 2 * r^2) / (r^2 + Pi_c)^(5/2)`.
1. `Pi_c - 2 * r_sq > 0` iff `2 * r_sq < Pi_c` (strictly increasing for `r < sqrt(Pi_c/2)`).
2. `Pi_c - 2 * r_sq = 0` iff `2 * r_sq = Pi_c` (unique critical point `r_* = sqrt(Pi_c/2)`).
3. `Pi_c - 2 * r_sq < 0` iff `Pi_c < 2 * r_sq` (strictly decreasing for `r > sqrt(Pi_c/2)`).
4. At `2 * r_sq = Pi_c`, the exact cleared-denominator peak identity holds:
   `27 * Pi_c^2 * r_sq = 4 * (r_sq + Pi_c)^3`,
   i.e. `r_*^2 / (r_*^2 + Pi_c)^3 = 4 / (27 * Pi_c^2)`, giving
   `F(r_*) = (2 / (3 * sqrt(3))) * G * M1 * m2 / Pi_c`.
-/

namespace VSV.M07

theorem derivative_pos_iff (Pi_c r_sq : Int) :
    0 < Pi_c - 2 * r_sq ↔ 2 * r_sq < Pi_c := by
  omega

theorem critical_point_iff (Pi_c r_sq : Int) :
    Pi_c - 2 * r_sq = 0 ↔ 2 * r_sq = Pi_c := by
  omega

theorem derivative_neg_iff (Pi_c r_sq : Int) :
    Pi_c - 2 * r_sq < 0 ↔ Pi_c < 2 * r_sq := by
  omega

/-- Exact squared peak force identity: if `2 * r_sq = Pi_c`, then
    `27 * Pi_c^2 * r_sq = 4 * (r_sq + Pi_c)^3`. -/
theorem plummer_peak_squared_exact (Pi_c r_sq : Int) (h : 2 * r_sq = Pi_c) :
    27 * (Pi_c * Pi_c) * r_sq =
      4 * ((r_sq + Pi_c) * (r_sq + Pi_c) * (r_sq + Pi_c)) := by
  rw [← h]
  have hsum : r_sq + 2 * r_sq = 3 * r_sq := by omega
  rw [hsum]
  grind

end VSV.M07
