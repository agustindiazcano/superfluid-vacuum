"""Gate 1 audit of M00 (EXEC_08): light coupling, WEP, sink, preferred frame,
frame dragging, high-energy dispersion.

Each test encodes a verdict of plans/AUDIT_01_M00_COHERENCE.md:
PASA / CONDICIONAL / FALSADO / ABIERTO.
"""
import numpy as np
import sympy as sp

GM_SUN = 1.32712440018e20  # m^3/s^2
GM_EARTH = 3.986004418e14
AU = 1.495978707e11
C = 299792458.0

x, y, z = sp.symbols("x y z", real=True)
r = sp.sqrt(x**2 + y**2 + z**2)
mu = sp.symbols("mu", positive=True)


def grad(f):
    return sp.Matrix([sp.diff(f, s) for s in (x, y, z)])


def div(V):
    return sp.diff(V[0], x) + sp.diff(V[1], y) + sp.diff(V[2], z)


v_in = -sp.sqrt(2 * mu) * sp.Matrix([x, y, z]) / r**sp.Rational(3, 2)


# ---------------------------------------------------------------- 1.1 light
def test_transverse_mode_on_flow_is_pg_null_cone():
    """CONDICIONAL/PASA (eikonal): (omega - v.k)^2 = c^2 k^2 is the PG null cone.

    For u_perp advected by the medium, rho0 D_t^2 u = -mu_m curl curl u with
    D_t = d_t + v.grad. A locally plane wave gives the Doppler-shifted cone,
    which equals g^{ab} k_a k_b = 0 for ds^2 = -c^2 dt^2 + |dx - v dt|^2.
    """
    w, c = sp.symbols("omega c", positive=True)
    k = sp.Matrix(sp.symbols("k1:4", real=True))
    v = sp.Matrix(sp.symbols("v1:4", real=True))
    medium = (w - (v.T * k)[0]) ** 2 - c**2 * (k.T * k)[0]
    # PG inverse metric: g^{tt} = -1/c^2, g^{ti} = -v^i/c^2, g^{ij} = d^ij - v^i v^j/c^2
    kt = -w
    ginv_kk = (-kt**2 - 2 * kt * (v.T * k)[0] - ((v.T * k)[0]) ** 2) / c**2 + (k.T * k)[0]
    assert sp.expand(medium + c**2 * ginv_kk) == 0


def test_shear_correction_is_negligible_at_cassini():
    """Sub-eikonal terms ~ |grad v|/omega: polarization transport, not ray bending."""
    R_sun = 6.957e8
    grad_v = np.sqrt(2 * GM_SUN / R_sun**3)  # |dv/dr| scale at the limb, s^-1
    omega_x = 2 * np.pi * 8.4e9  # Cassini X band
    assert grad_v / omega_x < 1e-13


# ---------------------------------------------------------------- 1.3 WEP
def test_archimedes_and_geodesic_double_count():
    """FALSADO if both are added: Archimedes rho0 V_d g plus geodesic g gives 2 g.

    The Euler acceleration of the flow is grad(v^2/2) = -mu/r^2 r_hat (Newton).
    A body coupled universally to the acoustic metric already falls at that
    rate. The buoyancy force -grad P V_d is the same physics in the fluid
    picture and must not be added. If buoyancy is *the* mechanism, then
    a = (rho0 V_d/m) g, and WEP needs rho0 V_d/m = 1 for every composition.
    """
    euler = grad((v_in.T * v_in)[0] / 2)
    newton = -mu * sp.Matrix([x, y, z]) / r**3
    assert sp.simplify(euler - newton) == sp.zeros(3, 1)
    # MICROSCOPE: |eta| < 1e-15 -> |d(rho0 V_d/m)| < 1e-15 between Ti and Pt.
    # Binding-energy fractions differ by ~1e-3 (nuclear) and ~1e-4 (EM), so
    # V_d must track m (not baryon number or volume) to better than 1e-12.
    binding_diff = 1e-3
    required_universality = 1e-15 / binding_diff
    assert required_universality <= 1e-12


# ---------------------------------------------------------------- 1.4 sink
def test_divergence_of_combined_flow_requires_distributed_source():
    """CONDICIONAL: div v = 3H - (3/2) sqrt(2 mu) r^(-3/2) != 0 in vacuum.

    With rho = rho0 fixed (G = K/rho0 constant), continuity requires
    S = rho0 div v: a sink inside r0 = (2 GM / H^2)^(1/3) and a source outside,
    present everywhere in empty space (not localized on the mass).
    """
    H = sp.symbols("H", positive=True)
    v = v_in + H * sp.Matrix([x, y, z])
    d = sp.simplify(div(v))
    expected = 3 * H - sp.Rational(3, 2) * sp.sqrt(2 * mu) * r ** sp.Rational(-3, 2)
    assert sp.simplify(d - expected) == 0
    r0 = sp.solve(sp.Eq(3 * H, sp.Rational(3, 2) * sp.sqrt(2 * mu) * sp.Symbol("R", positive=True) ** sp.Rational(-3, 2)), sp.Symbol("R", positive=True))[0]
    assert sp.simplify(r0**3 - mu / (2 * H**2)) == 0  # div v = 0 at (mu/2H^2)^(1/3)


def test_mass_conserving_inflow_forces_order_one_density_contrast():
    """The alternative (S = 0) needs rho ∝ r^(-3/2): G = K/rho would vary O(1)."""
    rr = sp.symbols("r", positive=True)
    rho = rr ** sp.Rational(-3, 2)
    flux = rho * rr**2 * sp.sqrt(2 * mu / rr)  # rho v r^2
    assert sp.simplify(sp.diff(flux, rr)) == 0
    # density between 1 AU and 40 AU changes by 40^1.5 ~ 253 -> G would too;
    # LLR bounds |Gdot/G| < 1e-13/yr. Excluded.
    assert 40**1.5 > 250


# ---------------------------------------------------------------- 1.5 frame
def test_galilean_preferred_frame_term_is_half_pn():
    """Galilean prescription only (flows add as Galilean velocities): FALSADO.
    This is an assumption, not part of M00; see the Lorentz-invariance test.
    Slow-body potential gains w.v_in.

    L = 1/2 |xdot - V|^2 with V = v_in - w. xdot.V is a total derivative
    (V is a gradient), so U_eff = -1/2 |V|^2 = -mu/r + w.v_in - w^2/2.
    The cross term is O(sqrt(mu) w), not analytic in mass, below 1PN order,
    so the PPN alphas are not even defined. Its force relative to Newton is
    sqrt(2) w / v_circ.
    """
    w = sp.symbols("w", positive=True)
    V = v_in - sp.Matrix([0, 0, w])
    U = -(V.T * V)[0] / 2
    cross = sp.expand(U + mu / r + w**2 / 2)
    assert sp.simplify(cross - (w * v_in[2])) == 0 or sp.simplify(cross + w * v_in[2]) == 0
    f = -grad(cross)
    # magnitude on the plane z = 0 (w along z): |f| = sqrt(2 mu) w r^(-3/2)
    f0 = sp.simplify(sp.sqrt((f.T * f)[0]).subs(z, 0))
    rr = sp.sqrt(x**2 + y**2)
    assert sp.simplify(f0 - sp.sqrt(2 * mu) * w / rr**sp.Rational(3, 2)) == 0
    ratio_earth = np.sqrt(2) * 370e3 / np.sqrt(GM_SUN / AU)
    assert ratio_earth > 17  # 17.6 x Newton at 1 AU for the CMB dipole speed
    # Moon in Earth's inflow while Earth moves at 29.8 km/s through a Sun-frame medium
    ratio_moon = np.sqrt(2) * 29.8e3 / np.sqrt(GM_EARTH / 3.844e8)
    assert ratio_moon > 40


def test_static_inflow_superposition_has_sqrt_mass_cross_term():
    """Linear superposition of two inflows gives v1.v2 ∝ sqrt(M1 M2) in U_eff."""
    mu1, mu2, d = sp.symbols("mu1 mu2 d", positive=True)
    va = -sp.sqrt(2 * mu1) * sp.Matrix([x, y, z]) / r**sp.Rational(3, 2)
    rb = sp.sqrt((x - d) ** 2 + y**2 + z**2)
    vb = -sp.sqrt(2 * mu2) * sp.Matrix([x - d, y, z]) / rb**sp.Rational(3, 2)
    U = -((va + vb).T * (va + vb))[0] / 2
    cross = sp.simplify(U + mu1 / r + mu2 / rb)
    assert sp.simplify(cross.subs({mu1: 4 * mu1, mu2: 4 * mu2}) / cross) == 4  # ∝ sqrt(mu1 mu2)


def test_m00_quadratic_action_is_lorentz_invariant_at_cL_equal_c():
    """Correction (2026-12-20): the 1.5 verdict applies only to a *Galilean*
    prescription. With c_L = c (edge alpha = 1 of the M00 causal window) and
    mu_m/rho0 = c^2, |curl u|^2 + (div u)^2 - sum_ij (d_i u_j)^2 is a null
    Lagrangian (total divergence). Then
        L2 = 1/2 rho0 sum_j [(d_t u_j)^2 - c^2 |grad u_j|^2]  (+ hbar^2 k^4 term),
    three Lorentz-invariant wave equations with the speed of light. Uniform
    motion w through the medium is unobservable at this order."""
    from sympy.calculus.euler import euler_equations
    t = sp.symbols("t")
    u = [sp.Function(f"u{i}")(t, x, y, z) for i in range(3)]
    X = (x, y, z)
    dv = sum(sp.diff(u[i], X[i]) for i in range(3))
    cl = [sp.diff(u[2], y) - sp.diff(u[1], z), sp.diff(u[0], z) - sp.diff(u[2], x), sp.diff(u[1], x) - sp.diff(u[0], y)]
    Ldiff = sum(c_**2 for c_ in cl) + dv**2 - sum(sp.diff(u[j], X[i]) ** 2 for i in range(3) for j in range(3))
    assert all(sp.simplify(e.lhs) == 0 for e in euler_equations(Ldiff, u, [t, x, y, z]))


# ---------------------------------------------------------------- 1.6 Kerr
def test_transverse_sector_rotlet_has_lense_thirring_shape():
    """Correction (2026-12-20): the MacCullagh (transverse elastic) sector is
    not irrotational. The field of a point couple T, u = T x r / r^3 (rotlet),
    solves curl curl u = 0 outside the source, with div u = 0. It has exactly
    the shape of the gravitomagnetic potential 2G (J x r)/(c^2 r^3). M14 also
    places the Solar System (g >> g_cut) in the normal, non-superfluid phase,
    so the irrotational argument does not apply there. Open: the amplitude
    (couple = (2G/c^2) J?) must be derived, not fitted."""
    T = sp.symbols("T", positive=True)
    U = sp.Matrix([-y, x, 0]) * T / r**3

    def curl(V):
        return sp.Matrix([sp.diff(V[2], y) - sp.diff(V[1], z), sp.diff(V[0], z) - sp.diff(V[2], x), sp.diff(V[1], x) - sp.diff(V[0], y)])

    assert sp.simplify(curl(curl(U))) == sp.zeros(3, 1)
    assert sp.simplify(div(U)) == 0
    G, c, J = sp.symbols("G c J", positive=True)
    A_LT = 2 * G / c**2 * sp.Matrix([-y, x, 0]) * J / r**3
    assert sp.simplify(A_LT - U.subs(T, 2 * G * J / c**2)) == sp.zeros(3, 1)


def test_frame_dragging_needs_vorticity_in_vacuum():
    """Phase sector alone (irrotational, superfluid g << g_cut): g_0i = -v_i must equal the
    gravitomagnetic potential 2G (J x r)/(c^2 r^3), whose curl is a dipole
    field != 0 outside the body. A gradient flow v = grad(theta) gives zero
    Lense-Thirring precession; GP-B measured 37.2 +- 7.2 mas/yr (GR 39.2)."""
    Jz = sp.symbols("J", positive=True)
    A = sp.Matrix([-y, x, 0]) * Jz / r**3
    curlA = sp.Matrix([
        sp.diff(A[2], y) - sp.diff(A[1], z),
        sp.diff(A[0], z) - sp.diff(A[2], x),
        sp.diff(A[1], x) - sp.diff(A[0], y),
    ])
    assert sp.simplify(curlA[2].subs({x: 0, y: 0, z: 2})) != 0
    gpb_sigma_from_zero = 37.2 / 7.2
    assert gpb_sigma_from_zero > 5


# ---------------------------------------------------------------- 5.2 Lorentz
def test_transverse_dispersion_is_exactly_linear_in_m00():
    """PASA at quadratic order: div u_perp = 0 kills the quantum-pressure term,
    so omega^2 = (mu_m/rho0) k^2 with no (k xi)^2 correction, and no
    birefringence (the two transverse modes are degenerate)."""
    k, rho0, mu_m, hbar, m = sp.symbols("k rho0 mu_m hbar m", positive=True)
    kv = sp.Matrix([0, 0, k])
    P_T = k**2 * sp.eye(3) - kv * kv.T
    V_T = mu_m * P_T  # quantum term ∝ (k.u)^2 vanishes for u ⟂ k
    u = sp.Matrix([1, 0, 0])
    assert (u.T * (kv * kv.T) * u)[0] == 0
    assert sp.simplify((u.T * V_T * u)[0] / rho0) == mu_m * k**2 / rho0


def test_fermi_bound_on_any_photon_gradient_length():
    """An EFT term (k l)^2 in the photon branch is bounded by GRB 090510:
    quadratic E_QG,2 > ~1e10 GeV -> l < hbar c / E_QG,2 ~ 2e-26 m.
    The amplitude-sector healing length can never enter the photon branch."""
    hbar_c_GeV_m = 1.973269804e-16
    l_max = hbar_c_GeV_m / 1e10
    assert l_max < 3e-26
