/-!
# M00: Spin-2 No-Go for the Current Effective Action

The quadratic M00 action has one configuration field, the displacement
`u = (u_x, u_y, u_z)`. The density `delta rho = -rho0 div u` is slaved to it.
For a plane wave along `k = z`, rotations about `k` act on `u` through the
generator `J (a, b, c) = (-b, a, 0)`.

A mode of helicity `h` satisfies `J^2 v = -h^2 v`. This file proves:

1. `vector_no_helicity_two`: no nonzero vector satisfies `J^2 v = -4 v`,
   so `u` carries no helicity +-2 (it carries only 0 and +-1).
2. `scalar_no_helicity_two`: the scalar `delta rho` (`J = 0`) carries none.
3. `tensor_has_helicity_two`: a symmetric 2-tensor *does* carry helicity 2
   (`h_+ = diag(1,-1,0)`), so the criterion is not vacuous.
4. `acoustic_spatial_metric_traceless_part_zero`: the spatial acoustic
   metric `g_ij = s * delta_ij` has zero traceless part for every `s`, so the
   emergent metric has no transverse-traceless (`h_+`, `h_x`) component.
5. `elastic_strain_no_helicity_two`: the strain of an elastic medium has no
   helicity-2 part either, so the result holds for fluids and solids alike.
6. `m00_no_tensor_modes`: the conjunction of 1, 2 and 4. The current M00
   action cannot propagate gravitational-wave polarizations `+` and `x`.

Integer components are used. Every statement is linear and homogeneous, so
this loses no generality for the existence of nonzero solutions.
-/

namespace VSV.M00Spin2

/-- A 3-vector field amplitude for `k` along `z`. -/
structure Vec3 where
  x : Int
  y : Int
  z : Int
deriving DecidableEq, Repr

/-- Rotation generator about `z` acting on vectors. -/
def J (v : Vec3) : Vec3 := ⟨-v.y, v.x, 0⟩

theorem J_sq (v : Vec3) : J (J v) = ⟨-v.x, -v.y, 0⟩ := by
  simp [J]

/-- The displacement field `u` carries no helicity +-2. -/
theorem vector_no_helicity_two (v : Vec3)
    (h : J (J v) = ⟨-4 * v.x, -4 * v.y, -4 * v.z⟩) : v = ⟨0, 0, 0⟩ := by
  rw [J_sq] at h
  cases v with
  | mk a b c =>
    simp only [Vec3.mk.injEq] at h ⊢
    obtain ⟨h1, h2, h3⟩ := h
    refine ⟨?_, ?_, ?_⟩ <;> omega

/-- The slaved density `delta rho` is a rotation scalar (`J = 0`): no helicity 2. -/
theorem scalar_no_helicity_two (s : Int) (h : (0 : Int) = -4 * s) : s = 0 := by
  omega

/-- Symmetric 3x3 tensor, independent components. -/
structure Sym3 where
  xx : Int
  xy : Int
  xz : Int
  yy : Int
  yz : Int
  zz : Int
deriving DecidableEq, Repr

/-- Generator on symmetric tensors: `(J h)_ij = J_ik h_kj + J_jk h_ik`,
    with `J_xy = -1`, `J_yx = 1`, all other entries zero. -/
def JT (h : Sym3) : Sym3 :=
  { xx := -2 * h.xy
    xy := h.xx - h.yy
    xz := -h.yz
    yy := 2 * h.xy
    yz := h.xz
    zz := 0 }

def hPlus : Sym3 := ⟨1, 0, 0, -1, 0, 0⟩
def hCross : Sym3 := ⟨0, 1, 0, 0, 0, 0⟩

theorem JT_plus : JT hPlus = ⟨0, 2, 0, 0, 0, 0⟩ := by decide
theorem JT_cross : JT hCross = ⟨-2, 0, 0, 2, 0, 0⟩ := by decide

/-- Sanity: a symmetric tensor carries helicity 2 (`J^2 h_+ = -4 h_+`). -/
theorem tensor_has_helicity_two :
    JT (JT hPlus) = ⟨-4, 0, 0, 4, 0, 0⟩ ∧ hPlus ≠ ⟨0, 0, 0, 0, 0, 0⟩ := by
  decide

/-- Three times the traceless part of a symmetric tensor. -/
def traceless3 (h : Sym3) : Sym3 :=
  let t := h.xx + h.yy + h.zz
  { xx := 3 * h.xx - t, xy := 3 * h.xy, xz := 3 * h.xz,
    yy := 3 * h.yy - t, yz := 3 * h.yz, zz := 3 * h.zz - t }

/-- Spatial block of the acoustic metric, `(rho/c) * delta_ij`, perturbed. -/
def conformal (s : Int) : Sym3 := ⟨s, 0, 0, s, 0, s⟩

/-- The spatial acoustic metric is pure trace: its traceless part vanishes.
    The transverse-traceless part is a projection of the traceless part,
    so it vanishes too. -/
theorem acoustic_spatial_metric_traceless_part_zero (s : Int) :
    traceless3 (conformal s) = ⟨0, 0, 0, 0, 0, 0⟩ := by
  simp only [traceless3, conformal, Sym3.mk.injEq]
  omega

/-- The `+` polarization is not pure trace, so it cannot be produced by
    perturbing the conformal factor. -/
theorem plus_not_conformal (s : Int) : conformal s ≠ hPlus := by
  intro h
  simp only [conformal, hPlus, Sym3.mk.injEq] at h
  omega

/-- Strain of an elastic (non-fluid) medium for a plane wave along `z` with
    polarization `e`: `sym(k ⊗ e)`, scaled by 2 to stay in `Int`. -/
def strain2 (e : Vec3) : Sym3 := ⟨0, 0, e.x, 0, e.y, 2 * e.z⟩

/-- The helicity-2 components (`h_xx - h_yy`, `h_xy`) of the strain vanish for
    every polarization: the no-go does not depend on treating the medium as a
    fluid. An elastic solid (MacCullagh or Lamé) built on a displacement field
    radiates no `+` or `x` polarization either. -/
theorem elastic_strain_no_helicity_two (e : Vec3) :
    (strain2 e).xx - (strain2 e).yy = 0 ∧ (strain2 e).xy = 0 := by
  simp [strain2]

/-- M00 spin-2 no-go: neither the field content (`delta rho`, `u`) nor the
    emergent spatial metric carries helicity +-2. -/
theorem m00_no_tensor_modes :
    (∀ v : Vec3, J (J v) = ⟨-4 * v.x, -4 * v.y, -4 * v.z⟩ → v = ⟨0, 0, 0⟩) ∧
    (∀ s : Int, (0 : Int) = -4 * s → s = 0) ∧
    (∀ s : Int, traceless3 (conformal s) = ⟨0, 0, 0, 0, 0, 0⟩) :=
  ⟨vector_no_helicity_two, scalar_no_helicity_two,
   acoustic_spatial_metric_traceless_part_zero⟩

end VSV.M00Spin2
