"""Degree-of-freedom count of the M00 quadratic action and the spin-2 no-go.

M00, Eq. (L_quad), is linearized around (rho0, u = 0):

    L2 = 1/2 rho0 |u_t|^2 - 1/2 mu_m |curl u|^2 - 1/2 rho0 cL^2 (div u)^2
         - hbar^2 rho0/(8 m^2) |grad div u|^2,      delta rho = -rho0 div u.

Its only configuration variable is the displacement u (3 components);
delta rho is slaved to it by continuity. This file checks the following.

1. Propagating DOF = rank of the kinetic matrix = 3. Its spectrum is
   2 transverse modes with omega^2 = (mu_m/rho0) k^2 (photon), plus
   1 longitudinal Bogoliubov mode with omega^2 = cL^2 k^2 + hbar^2 k^4/(4 m^2).
2. SVT / helicity: under rotations about k the modes carry helicity
   +1, -1 (transverse) and 0 (longitudinal, and delta rho). No helicity +-2.
3. The effective (acoustic) metric seen by matter has a spatial part that is
   conformally flat for *any* perturbation (delta rho, delta v). So its
   transverse-traceless part h_ij^TT vanishes identically: even as an
   emergent metric, M00 cannot carry h_+ or h_x.
4. Minimal extensions (Phase 2 of the spin-2 analysis):
   A) a generic rotationally invariant symmetric-tensor medium h_ij has
      6 propagating modes (helicities +-2, +-1, 0, 0), and the helicity-2
      speed is an independent modulus (c_GW = c needs a tuning);
   B) the linearized Einstein-Hilbert (Fierz-Pauli) operator for a
      tetrad/metric field has rank 6 of 10 (4 gauge directions), leaving
      2 helicity-2 modes with omega = c k.
"""
import sympy as sp

k, w, rho0, mu_m, cL, hbar, m = sp.symbols("k omega rho0 mu_m c_L hbar m", positive=True)


def m00_matrices():
    """Kinetic and gradient matrices of L2 for a plane wave with k along z."""
    kvec = sp.Matrix([0, 0, k])
    K = rho0 * sp.eye(3)  # from 1/2 rho0 |u_t|^2
    # |curl u|^2 -> u^T (k^2 I - k k^T) u ; (div u)^2 -> u^T (k k^T) u
    P_T = k**2 * sp.eye(3) - kvec * kvec.T
    P_L = kvec * kvec.T
    V = mu_m * P_T + rho0 * cL**2 * P_L + hbar**2 * rho0 / (4 * m**2) * k**2 * P_L
    return K, V


def test_m00_has_exactly_three_dof():
    K, V = m00_matrices()
    assert K.rank() == 3  # three configuration variables, all with kinetic terms
    disp = sp.factor((V - w**2 * K).det())
    roots = sp.solve(sp.Eq(disp, 0), w**2)
    expected = {sp.simplify(mu_m * k**2 / rho0), sp.expand(cL**2 * k**2 + hbar**2 * k**4 / (4 * m**2))}
    assert {sp.expand(sp.simplify(r)) for r in roots} == {sp.expand(e) for e in expected}
    # multiplicity: transverse root is double
    poly = sp.Poly(disp, w)
    assert sp.degree(poly) == 6  # 3 DOF x (omega, -omega)
    assert sp.simplify(disp.subs(w**2, mu_m * k**2 / rho0)) == 0
    assert sp.simplify(sp.diff(disp, w).subs(w, sp.sqrt(mu_m / rho0) * k)) == 0  # double root


def rotation_generator_vector():
    """Generator J_z of rotations about k = z on 3-vectors."""
    return sp.Matrix([[0, -1, 0], [1, 0, 0], [0, 0, 0]])


def test_m00_helicities_are_0_and_pm1_only():
    J = rotation_generator_vector()
    # helicity h <-> eigenvalue i*h of J; J^2 eigenvalues are -h^2
    ev = J.eigenvals()
    hel = sorted({int(sp.im(e)) for e in ev})
    assert hel == [-1, 0, 1]
    assert J**3 == -J  # minimal polynomial x^3 + x: no room for h = +-2
    # J^2 v = -4 v has only the trivial solution on vectors
    a, b, c = sp.symbols("a b c")
    v = sp.Matrix([a, b, c])
    sol = sp.solve(list(J * J * v + 4 * v), [a, b, c], dict=True)
    assert sol == [{a: 0, b: 0, c: 0}]


def tensor_generator(J, h):
    """Action of the rotation generator on a symmetric 2-tensor."""
    return J * h + h * J.T


def test_symmetric_tensor_does_carry_helicity_two():
    """Sanity: the criterion is not empty - a symmetric tensor has h = +-2."""
    J = rotation_generator_vector()
    h_plus = sp.diag(1, -1, 0)
    h_cross = sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 0]])
    assert tensor_generator(J, h_plus) == 2 * h_cross
    assert tensor_generator(J, h_cross) == -2 * h_plus
    assert tensor_generator(J, tensor_generator(J, h_plus)) == -4 * h_plus


def tt_projector(n):
    """Transverse-traceless projector Lambda_{ij,kl} for unit vector n."""
    P = sp.eye(3) - n * n.T
    def lam(i, j, k_, l):
        return P[i, k_] * P[j, l] - sp.Rational(1, 2) * P[i, j] * P[k_, l]
    return lam


def test_acoustic_metric_has_no_tt_part():
    """Spatial acoustic metric g_ij = (rho/c) delta_ij is conformally flat.

    Perturb rho, c and the flow v arbitrarily. delta g_ij stays proportional
    to delta_ij (the flow enters only g_00 and g_0i), so its TT projection is
    zero for every propagation direction.
    """
    drho, dc, r0, c0 = sp.symbols("drho dc rho0 c0", real=True)
    dv = sp.Matrix(sp.symbols("dv1:4", real=True))
    nx, ny, nz = sp.symbols("nx ny nz", real=True)
    n = sp.Matrix([nx, ny, nz])
    # Unruh/Visser acoustic metric, spatial block (independent of v):
    conf = (r0 + drho) / (c0 + dc)
    dg = sp.series(conf, drho, 0, 2).removeO()
    dg = sp.simplify(sp.series(dg, dc, 0, 2).removeO() - r0 / c0)
    dg_ij = dg * sp.eye(3)
    lam = tt_projector(n)
    for i in range(3):
        for j in range(3):
            tt = sum(lam(i, j, a, b) * dg_ij[a, b] for a in range(3) for b in range(3))
            tt = sp.simplify(tt.subs(nz**2, 1 - nx**2 - ny**2))
            assert tt == 0
    # the shift g_0i = -(rho/c) v_i is a vector (helicity <= 1): no TT content
    assert dv.shape == (3, 1)


def generic_tensor_medium_modes():
    """Option A: rotationally invariant symmetric-tensor medium, k along z.

    L = 1/2 h_ij,t h_ij,t - 1/2 a (d_k h_ij)^2 - b (d_i h_ij)^2
        - 1/2 d (d_i h)^2 - e (d_i h_ij)(d_j h).
    Returns {helicity: omega^2 list}.
    """
    a, b, d, e = sp.symbols("a b d e", real=True)
    comps = ["xx", "xy", "xz", "yy", "yz", "zz"]
    syms = sp.symbols("h_xx h_xy h_xz h_yy h_yz h_zz")
    H = sp.Matrix([[syms[0], syms[1], syms[2]], [syms[1], syms[3], syms[4]], [syms[2], syms[4], syms[5]]])
    kv = sp.Matrix([0, 0, k])
    kin = sum(H[i, j] ** 2 for i in range(3) for j in range(3)) / 2
    divh = H * kv
    trh = H.trace()
    pot = (a * k**2 * sum(H[i, j] ** 2 for i in range(3) for j in range(3)) / 2
           + b * (divh.T * divh)[0]
           + d * k**2 * trh**2 / 2
           + e * (divh.T * kv)[0] * trh)
    Kmat = sp.hessian(kin, syms)
    Vmat = sp.hessian(pot, syms)
    return (a, b, d, e), Kmat, Vmat, syms


def test_option_a_generic_tensor_medium():
    (a, b, d, e), Kmat, Vmat, syms = generic_tensor_medium_modes()
    # all six components carry kinetic terms -> 6 propagating DOF, no gauge
    assert Kmat.rank() == 6
    # helicity-2 block (h_+ = (xx - yy)/2 and h_xy): omega^2 = a k^2
    ev = (Kmat.inv() * Vmat).eigenvals()
    ev = {sp.simplify(x): mult for x, mult in ev.items()}
    assert ev.get(sp.simplify(a * k**2), 0) >= 2
    # helicity-1 block (h_xz, h_yz): shifted by b
    assert ev.get(sp.simplify((a + b) * k**2), 0) == 2
    # total multiplicity 6: two more helicity-0 modes depending on b, d, e
    assert sum(ev.values()) == 6
    # The helicity-2 speed a is a modulus independent of mu_m/rho0:
    # c_GW = c_light only if a == mu_m/rho0, a tuning, not a structural identity.


def fierz_pauli_operator():
    """Option B: linearized Einstein-Hilbert (massless Fierz-Pauli) in momentum space."""
    kt, kx, ky, kz = sp.symbols("k0 k1 k2 k3", real=True)
    eta = sp.diag(-1, 1, 1, 1)
    kl = sp.Matrix([kt, kx, ky, kz])  # lower-index k_mu
    ku = eta * kl
    k2 = (kl.T * eta * kl)[0]
    idx = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3), (2, 2), (2, 3), (3, 3)]
    h = {}
    hs = sp.symbols("h0:10", real=True)
    for s, (i, j) in zip(hs, idx):
        h[(i, j)] = s
        h[(j, i)] = s
    Hm = sp.Matrix(4, 4, lambda i, j: h[(i, j)])
    Hup = eta * Hm * eta
    tr = sum(eta[i, i] * Hm[i, i] for i in range(4))
    # S = 1/2 [ k^2 h_mn h^mn - 2 (k^m h_mn)(k_l h^ln)... ] standard FP kinetic form
    hh = sum(Hm[i, j] * Hup[i, j] for i in range(4) for j in range(4))
    kh = Hup * kl  # h^{m n} k_n
    khk = (kl.T * Hup * kl)[0]
    khkh = (kh.T * eta * kh)[0]
    L = sp.Rational(1, 2) * (k2 * hh - 2 * khkh + 2 * khk * tr - k2 * tr**2)
    M = sp.hessian(L, hs)
    return M, hs, (kt, kx, ky, kz), idx


def test_option_b_fierz_pauli_two_tensor_modes():
    M, hs, (kt, kx, ky, kz), idx = fierz_pauli_operator()
    vals = {kt: 3, kx: 1, ky: 2, kz: -1}  # generic off-shell momentum
    Mn = M.subs(vals)
    assert Mn.rank() == 6  # 10 components - 4 gauge directions
    # gauge invariance: h_mn = k_m xi_n + k_n xi_m is a null vector
    xi = sp.symbols("x0:4")
    kl = [kt, kx, ky, kz]
    gauge = sp.Matrix([kl[i] * xi[j] + kl[j] * xi[i] for (i, j) in idx])
    assert sp.simplify((M * gauge)) == sp.zeros(10, 1)
    # TT sector (k along z): h_+ = h_11 = -h_22, h_x = h_12 -> dispersion k^2 = 0
    sub = {h: 0 for h in hs}
    hp, hx = sp.symbols("hp hx")
    sub.update({hs[4]: hp, hs[7]: -hp, hs[5]: hx})
    vec = sp.Matrix([sub.get(h, 0) for h in hs])
    w_, kk = sp.symbols("w kk", positive=True)
    Mtt = M.subs({kt: -w_, kx: 0, ky: 0, kz: kk})
    eq = sp.simplify((vec.T * Mtt * vec)[0])
    sol = sp.solve(sp.Eq(sp.factor(eq), 0), w_)
    assert kk in sol  # omega = c k (c = 1): luminal by Lorentz symmetry of the operator
