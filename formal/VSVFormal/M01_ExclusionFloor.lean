/-!
# M01: Mesoscopic Neutrality Closure and Exclusion Floor Pi = 1/(D+1)

Formalizes Proposition 4.1 and Proposition 4.2 of M01 in Lean 4 (zero external dependencies):
1. The quadratic load-imbalance functional `imbalance loads eBar = sum (e - eBar)^2` is
   always nonnegative (`imbalance_nonneg`).
2. `imbalance loads eBar = 0` if and only if every sector load equals `eBar`
   (`imbalance_eq_zero_iff`), establishing uniqueness of the uniform minimizer.
3. Under the volumetric saturation identifications `P_sat * V_core * (D + 1) = P_sat * V_cell`
   with `P_sat > 0`, we obtain `(D + 1) * V_core = V_cell` (`exclusion_floor_general`),
   which for `D = 3` gives `4 * V_core = V_cell`, i.e., `Pi = 1/4` (`exclusion_floor_3d`).
-/

namespace VSV.M01

/-- Sum of squared deviations from the mean sector load `eBar`. -/
def imbalance : List Int → Int → Int
  | [], _ => 0
  | e :: es, eBar => (e - eBar) * (e - eBar) + imbalance es eBar

private theorem int_sq_nonneg (x : Int) : 0 ≤ x * x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have hnx : 0 ≤ -x := by omega
    have hprod : 0 ≤ (-x) * (-x) := Int.mul_nonneg hnx hnx
    have heq : (-x) * (-x) = x * x := Int.neg_mul_neg x x
    omega

private theorem int_sq_eq_zero_iff (x : Int) : x * x = 0 ↔ x = 0 := by
  constructor
  · intro h
    cases Int.mul_eq_zero.mp h with
    | inl hx => exact hx
    | inr hx => exact hx
  · intro h
    rw [h]
    rfl

/-- Proposition 4.1(a): The quadratic imbalance functional is always nonnegative. -/
theorem imbalance_nonneg (loads : List Int) (eBar : Int) :
    0 ≤ imbalance loads eBar := by
  induction loads with
  | nil =>
    simp [imbalance]
  | cons e es ih =>
    simp only [imbalance]
    have h1 : 0 ≤ (e - eBar) * (e - eBar) := int_sq_nonneg (e - eBar)
    omega

/-- Proposition 4.1(b): Zero imbalance holds iff every sector load equals `eBar`. -/
theorem imbalance_eq_zero_iff (loads : List Int) (eBar : Int) :
    imbalance loads eBar = 0 ↔ ∀ e ∈ loads, e = eBar := by
  induction loads with
  | nil =>
    simp [imbalance]
  | cons x xs ih =>
    simp only [imbalance]
    have hsq : 0 ≤ (x - eBar) * (x - eBar) := int_sq_nonneg (x - eBar)
    have htail : 0 ≤ imbalance xs eBar := imbalance_nonneg xs eBar
    constructor
    · intro hsum e he
      have h1 : (x - eBar) * (x - eBar) = 0 := by omega
      have h2 : imbalance xs eBar = 0 := by omega
      have hx : x = eBar := by
        have hsub : x - eBar = 0 := (int_sq_eq_zero_iff (x - eBar)).mp h1
        omega
      cases List.mem_cons.mp he with
      | inl hEq => rw [hEq, hx]
      | inr hMem => exact (ih.mp h2) e hMem
    · intro hall
      have hx : x = eBar := hall x (List.mem_cons_self ..)
      have hxs : ∀ e ∈ xs, e = eBar := fun e he => hall e (List.mem_cons_of_mem x he)
      have h2 : imbalance xs eBar = 0 := ih.mpr hxs
      rw [hx, h2]
      simp

/-- Proposition 4.2 (M01): From saturation neutrality `P_sat * V_core * (D + 1) = P_sat * V_cell`
    with `P_sat > 0`, the excluded volume satisfies `(D + 1) * V_core = V_cell`. -/
theorem exclusion_floor_general (D : Nat) (P_sat V_core V_cell : Int)
    (hP : 0 < P_sat)
    (hSat : P_sat * (V_core * ((D + 1 : Nat) : Int)) = P_sat * V_cell) :
    V_core * ((D + 1 : Nat) : Int) = V_cell := by
  have hPne : P_sat ≠ 0 := by omega
  exact Int.eq_of_mul_eq_mul_left hPne hSat

/-- Corollary (D = 3): In three spatial dimensions, `4 * V_core = V_cell` (`Pi = 1/4`). -/
theorem exclusion_floor_3d (P_sat V_core V_cell : Int)
    (hP : 0 < P_sat)
    (hSat : P_sat * (V_core * 4) = P_sat * V_cell) :
    4 * V_core = V_cell := by
  have h := exclusion_floor_general 3 P_sat V_core V_cell hP hSat
  omega

end VSV.M01
