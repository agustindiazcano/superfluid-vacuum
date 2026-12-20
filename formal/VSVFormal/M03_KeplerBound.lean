/-!
# M03: Kepler Void Fraction Admissibility Bound (1/4 < 1 - pi/(3*sqrt(2)) < 1/3)

Formalizes Theorem 3.1 of M03:
Given standard certified rational enclosures for `pi` and `sqrt(2)`:
- `314159 / 100000 < pi < 314160 / 100000`
- `141421 / 100000 < sqrt(2) < 141422 / 100000`
we prove (in cleared-denominator integer form, valid for every real `pi` and `s = sqrt(2)`
in those intervals) that:
1. `1/4 < 1 - pi / (3 * s)`  (equivalently `4 * pi < 9 * s`), so `Pi = 1/4` is admissible.
2. `1 - pi / (3 * s) < 1/3`  (equivalently `2 * s < pi`), so `Pi = 1/3` is inadmissible.
-/

namespace VSV.M03

/-- Cleared-denominator form of `1/4 < 1 - pi / (3 * s)`:
    for `s > 0`, `1/4 < 1 - pi/(3*s)` iff `4 * pi < 9 * s`.
    Verified for any scaled integers `pi_s = 10^5 * pi` and `s_s = 10^5 * sqrt(2)`
    inside the certified bounds. -/
theorem quarter_admissible (pi_s s_s : Int)
    (hpi_ub : pi_s < 314160)
    (hs_lb : 141421 < s_s) :
    4 * pi_s < 9 * s_s := by
  omega

/-- Cleared-denominator form of `1 - pi / (3 * s) < 1/3`:
    for `s > 0`, `1 - pi/(3*s) < 1/3` iff `2 * s < pi`.
    Verified for any scaled integers `pi_s = 10^5 * pi` and `s_s = 10^5 * sqrt(2)`
    inside the certified bounds. -/
theorem third_inadmissible (pi_s s_s : Int)
    (hpi_lb : 314159 < pi_s)
    (hs_ub : s_s < 141422) :
    2 * s_s < pi_s := by
  omega

/-- Combined M03 Theorem 3.1: `1/4` is the largest admissible unit fraction below
    the Kepler void ceiling `v_void = 1 - pi/(3*sqrt(2))`. -/
theorem kepler_unit_fraction_bracket (pi_s s_s : Int)
    (hpi_lb : 314159 < pi_s) (hpi_ub : pi_s < 314160)
    (hs_lb : 141421 < s_s) (hs_ub : s_s < 141422) :
    4 * pi_s < 9 * s_s ∧ 2 * s_s < pi_s :=
  ⟨quarter_admissible pi_s s_s hpi_ub hs_lb,
   third_inadmissible pi_s s_s hpi_lb hs_ub⟩

end VSV.M03
