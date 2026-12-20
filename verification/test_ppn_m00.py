"""EXEC_01 deliverable: Route B (acoustic-metric geodesics) PPN checks for M08/M10.

Run: python -m pytest verification/test_ppn_m00.py -v

Checks:
1. The Painleve-Gullstrand acoustic metric of M10 (flat slices, v = -sqrt(2 mu / r))
   is Schwarzschild after t = T + f(r) r-shift (cross term removed exactly).
2. Timelike geodesics give Binet u'' + u = mu/h^2 + 3 mu u^2 / c^2 and an apsidal
   advance 6 pi mu / (c^2 p) per orbit; Mercury: 42.98 arcsec / century.
3. Isotropic expansion gives gamma_PPN = beta_PPN = 1 (no free parameter).
4. A density-dependent conformal factor Omega^2(rho) is invisible to light but
   renormalizes G for matter: gamma_eff = 1 - 2 eta + O(eta^2); Cassini => |eta| < 1.15e-5.
5. Bernoulli stratification of the inflow with c^2 = mu_m(rho)/rho gives
   gamma_eff = 1 - (1 - s) c^2 / (2 c_L^2), s = dln mu_m / dln rho.
6. Static 1/r^3 closure (v0.5 of M08): perihelion calibration eps c^2 = 6 mu shifts the
   circular mean motion by +6 mu/(a c^2) while harmonic 1PN gives -3 mu/(a c^2).
"""

import math

import sympy as sp

r, mu, c, T = sp.symbols("r mu c T", positive=True)


def test_pg_is_schwarzschild():
    v = -sp.sqrt(2 * mu / r)
    # PG: ds^2 = -(c^2 - v^2) dt^2 - 2 v dr dt + dr^2  (radial part)
    # Substitute dt = dT + f dr and demand the dT dr cross term vanish.
    f = sp.Symbol("f")
    dT, dr = sp.symbols("dT dr")
    dt = dT + f * dr
    ds2 = sp.expand(-(c**2 - v**2) * dt**2 - 2 * v * dr * dt + dr**2)
    cross = ds2.coeff(dT).coeff(dr)
    f_sol = sp.solve(sp.Eq(cross, 0), f)[0]
    ds2_s = sp.expand(ds2.subs(f, f_sol))
    g_TT = sp.simplify(ds2_s.coeff(dT, 2))
    g_rr = sp.simplify(ds2_s.coeff(dr, 2))
    assert sp.simplify(g_TT + c**2 * (1 - 2 * mu / (r * c**2))) == 0
    assert sp.simplify(g_rr - 1 / (1 - 2 * mu / (r * c**2))) == 0
    assert sp.simplify(ds2_s.coeff(dT).coeff(dr)) == 0


def test_binet_and_mercury_perihelion():
    u, h, E = sp.symbols("u h E", positive=True)
    # Schwarzschild timelike: (dr/dtau)^2 = E^2/c^2 - (1 - 2 mu u / c^2)(c^2 + h^2 u^2)
    # with dr/dtau = -h du/dphi  =>  h^2 (u')^2 = E^2/c^2 - (1 - 2mu u/c^2)(c^2 + h^2 u^2)
    rhs = E**2 / c**2 - (1 - 2 * mu * u / c**2) * (c**2 + h**2 * u**2)
    # Differentiate wrt phi: 2 h^2 u' u'' = d(rhs)/du u'  => u'' = (1/(2h^2)) d(rhs)/du
    upp = sp.diff(rhs, u) / (2 * h**2)
    binet = sp.expand(upp + u)
    target = mu / h**2 + 3 * mu * u**2 / c**2
    assert sp.simplify(binet - target) == 0

    # Linearize about the circular orbit u0 ~ mu/h^2: omega^2 = 1 - 6 mu u0 / c^2
    u0 = sp.Symbol("u0", positive=True)
    omega2 = 1 - sp.diff(3 * mu * u**2 / c**2, u).subs(u, u0)
    assert sp.simplify(omega2 - (1 - 6 * mu * u0 / c**2)) == 0
    eps = sp.Symbol("eps", positive=True)
    adv = sp.series(2 * sp.pi * (1 / sp.sqrt(1 - eps) - 1), eps, 0, 2).removeO()
    assert sp.simplify(adv - sp.pi * eps) == 0  # => 6 pi mu u0 / c^2 per orbit

    # Mercury numerics
    GM_sun = 1.32712440018e20
    c_si = 299792458.0
    a = 5.7909050e10
    e = 0.205630
    P_days = 87.9691
    p = a * (1 - e**2)
    dphi = 6 * math.pi * GM_sun / (c_si**2 * p)
    per_century = dphi * (36525.0 / P_days) * (180 / math.pi) * 3600
    assert abs(per_century - 42.98) < 0.05


def test_ppn_gamma_beta_unity():
    rho_iso, U = sp.symbols("rho_iso U", positive=True)
    # Schwarzschild in isotropic coordinates: r = rho (1 + mu/(2 rho c^2))^2
    m = mu / c**2
    g00 = -((1 - m / (2 * rho_iso)) / (1 + m / (2 * rho_iso))) ** 2
    gij = (1 + m / (2 * rho_iso)) ** 4
    x = sp.Symbol("x", positive=True)  # x = U/c^2 = mu/(rho c^2)
    g00_x = sp.simplify(g00.subs(mu, x * rho_iso * c**2))
    gij_x = sp.simplify(gij.subs(mu, x * rho_iso * c**2))
    s00 = sp.series(g00_x, x, 0, 3).removeO()
    sij = sp.series(gij_x, x, 0, 2).removeO()
    beta_ppn = sp.Symbol("beta_ppn")
    gamma_ppn = sp.Symbol("gamma_ppn")
    # PPN: g00 = -1 + 2x - 2 beta x^2 ; gij = 1 + 2 gamma x
    sol_b = sp.solve(sp.Eq(s00.coeff(x, 2), -2 * beta_ppn), beta_ppn)[0]
    sol_g = sp.solve(sp.Eq(sij.coeff(x, 1), 2 * gamma_ppn), gamma_ppn)[0]
    assert sp.simplify(s00.coeff(x, 1) - 2) == 0
    assert sol_b == 1 and sol_g == 1


def test_conformal_factor_cassini_bound():
    eta = sp.Symbol("eta")
    # Matter sees G_m = G (1 + eta); light sees the bare acoustic metric (4 G M / b c^2).
    # PPN deflection (1+gamma)/2 * 4 G_m M / (b c^2) = 4 G M / (b c^2)
    gamma_eff = sp.solve(sp.Eq((1 + sp.Symbol("g")) / 2 * (1 + eta), 1), sp.Symbol("g"))[0]
    lin = sp.series(gamma_eff, eta, 0, 2).removeO()
    assert sp.simplify(lin - (1 - 2 * eta)) == 0
    cassini = 2.3e-5
    eta_max = cassini / 2
    assert abs(eta_max - 1.15e-5) < 1e-12


def test_bernoulli_transverse_speed_cassini():
    """Bernoulli stratification of the PG inflow + c^2 = mu_m(rho)/rho (M9)."""
    cL, s, b = sp.symbols("c_L s b", positive=True)
    v2 = 2 * mu / r
    drho_over_rho = -(v2 / 2) / cL**2  # h + v^2/2 = const, dh = cL^2 drho/rho
    dln_c2 = (s - 1) * drho_over_rho
    n_minus_1 = -dln_c2 / 2  # n = c0/c
    K = sp.simplify(-n_minus_1 * r)  # n - 1 = -K/r
    extra_deflection = -2 * K / b
    total = 4 * mu / (b * c**2) + extra_deflection
    gamma_eff = sp.simplify(total / (2 * mu / (b * c**2)) - 1)
    assert sp.simplify(gamma_eff - (1 - (1 - s) * c**2 / (2 * cL**2))) == 0
    # Cassini with s = 0: c_L / c > 1/sqrt(2 * 2.3e-5) ~ 147
    assert abs(1 / math.sqrt(2 * 2.3e-5) - 147.44) < 0.01


def test_static_closure_mean_motion_mismatch():
    a, eps = sp.symbols("a eps", positive=True)
    n0sq = mu / a**3
    # static: a n^2 = mu/a^2 (1 + eps/a) with eps c^2 = 6 mu
    n_static = (mu / a**2 * (1 + eps / a)) / a
    shift_static = sp.simplify((n_static - n0sq) / n0sq).subs(eps, 6 * mu / c**2)
    # harmonic 1PN radial accel on circle: (mu/(c^2 r^3))(4 mu/r - v^2) r, v^2 = mu/a, outward
    a1pn_radial = mu / (c**2 * a**2) * (4 * mu / a - mu / a)  # outward
    n_gr = (mu / a**2 - a1pn_radial) / a
    shift_gr = sp.simplify((n_gr - n0sq) / n0sq)
    assert sp.simplify(shift_static - 6 * mu / (a * c**2)) == 0
    assert sp.simplify(shift_gr + 3 * mu / (a * c**2)) == 0
    assert sp.simplify((shift_static - shift_gr) - 3 * (0 - shift_gr)) == 0
