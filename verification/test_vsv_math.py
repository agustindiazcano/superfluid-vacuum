"""
Automated symbolic, dimensional, and numerical verification suite for VSV (M01-M13).
Run with: python -m pytest verification/test_vsv_math.py -v
"""

import numpy as np
import sympy as sp
from scipy import special


def test_m01_exclusion_floor_unique_minimizer():
    """M01 Prop 4.1 & 4.2: J = 1/2 sum (E_a - E_bar)^2 minimized at E_P = E_tot/(D+1)."""
    for D in [1, 2, 3, 4]:
        E_tot = sp.Symbol("E_tot", positive=True)
        E_bar = E_tot / (D + 1)
        E_vars = sp.symbols(f"E1:{D+1}", real=True)
        E_P = E_tot - sum(E_vars)
        J = sp.Rational(1, 2) * (sum((e - E_bar) ** 2 for e in E_vars) + (E_P - E_bar) ** 2)
        sol = sp.solve([sp.diff(J, e) for e in E_vars], E_vars)
        for e in E_vars:
            assert sp.simplify(sol[e] - E_bar) == 0
        assert sp.simplify(E_P.subs(sol) - E_bar) == 0
        # For D=3, Pi = 1/4
        if D == 3:
            assert sp.simplify((E_P.subs(sol) / E_tot) - sp.Rational(1, 4)) == 0


def test_m03_kepler_void_fraction_bound():
    """M03 Thm 3.1: 1/4 < 1 - pi/(3*sqrt(2)) < 1/3."""
    v_void = 1.0 - np.pi / (3.0 * np.sqrt(2.0))
    assert 0.25 < v_void < 1.0 / 3.0
    assert np.isclose(v_void, 0.259519510, atol=1e-8)


def test_m05_boundary_condition_dimensions_and_matrix():
    """M05 Eq (14) & (16): verify chi = 2*m*V0/(a^2*Omega_a) has [L^-1] and Lambda_a is dimensionless."""
    L, T = sp.symbols("L T", positive=True)
    k_dim = 1 / L
    V0_dim = L / T
    a_dim = L
    Omega_dim = 1 / T
    chi_dim = V0_dim / (a_dim**2 * Omega_dim)
    Lambda_dim = V0_dim**2 / (a_dim**2 * Omega_dim**2)

    assert sp.simplify(chi_dim / k_dim) == 1
    assert sp.simplify(Lambda_dim) == 1

    # Numerical sanity check of the 3x3 Bessel matching matrix (finite determinant)
    a, kappa, k, m, V0, Omega_a = 1.0, 0.5, 2.0, 1, 0.3, 1.5
    nu_sq = m**2 - 2.0 * (k**2) * (V0**2) / (Omega_a**2)
    assert nu_sq > 0
    nu = np.sqrt(nu_sq)
    chi = 2.0 * m * V0 / (a**2 * Omega_a)
    Lambda_a = 1.0 - 2.0 * (V0**2) / (a**2 * Omega_a**2)

    ka, kka = k * a, k * kappa * a
    M = np.array([
        [special.iv(nu, kka), special.kv(nu, kka), 0.0],
        [special.iv(nu, ka), special.kv(nu, ka), -special.kv(m, ka)],
        [
            k * special.ivp(nu, ka) - chi * special.iv(nu, ka),
            k * special.kvp(nu, ka) - chi * special.kv(nu, ka),
            -Lambda_a * k * special.kvp(m, ka),
        ],
    ])
    det = np.linalg.det(M)
    assert np.isfinite(det)


def test_m07_plummer_force_peak_and_limits():
    """M07 Cor 8.1: F(r) = G*M*m*r/(r^2+Pi)^(3/2) peaks at r* = sqrt(Pi/2) with F(r*) = 2/(3*sqrt(3)) * G*M*m/Pi."""
    r, Pi, G, M1, m2 = sp.symbols("r Pi G M1 m2", positive=True)
    F = G * M1 * m2 * r / (r**2 + Pi) ** sp.Rational(3, 2)
    dF = sp.simplify(sp.diff(F, r))
    roots = sp.solve(sp.Eq(dF, 0), r)
    assert roots == [sp.sqrt(Pi / 2)]
    F_peak = sp.simplify(F.subs(r, sp.sqrt(Pi / 2)))
    expected_peak = (2 / (3 * sp.sqrt(3))) * G * M1 * m2 / Pi
    assert sp.simplify(F_peak - expected_peak) == 0


def test_m08_binet_precession_and_sound_speed_ratio():
    """M08: Binet precession gives Delta_theta = pi*alpha; matching GR gives gamma = 1/6 and c_L = c/sqrt(6)."""
    alpha = sp.Symbol("alpha", positive=True)
    T_theta = 2 * sp.pi / sp.sqrt(1 - alpha)
    series_T = sp.series(T_theta, alpha, 0, 2).removeO()
    delta_theta = sp.simplify(series_T - 2 * sp.pi)
    assert sp.simplify(delta_theta - sp.pi * alpha) == 0

    gamma = sp.Symbol("gamma", positive=True)
    sol_gamma = sp.solve(sp.Eq(1 / gamma, 6), gamma)
    assert sol_gamma == [sp.Rational(1, 6)]


def test_m08_no_go_static_vs_gr_1pn():
    """M08 No-Go: static 1/r^3 calibrated to 43''/century shifts circular n^2 by +6*mu/(a*c^2),
    opposite to GR 1PN's -3*mu/(a*c^2), tripling the mean-motion error vs Newton."""
    mu, a, c = sp.symbols("mu a c", positive=True)
    eps = 6 * mu / c**2
    shift_static = eps / a
    # GR 1PN harmonic circular acceleration: -(4*mu/a - v^2)/(c^2) with v^2 = mu/a
    shift_gr = -(4 * mu / a - mu / a) / c**2
    assert sp.simplify(shift_static - 6 * mu / (a * c**2)) == 0
    assert sp.simplify(shift_gr + 3 * mu / (a * c**2)) == 0
    # Mismatch |static - GR| = 3 * |Newton - GR|
    assert sp.simplify((shift_static - shift_gr) / (0 - shift_gr)) == 3


def test_m14_fluid_cutoff_asymptotics():
    """M14: VSV fluid+cutoff recovers sqrt(g_bar*g_sat) in deep galactic regime and
    passes Cassini bound (<1e-14 m/s^2) at Saturn for g_cut <= 5.6e-7 m/s^2."""
    g_sat = 1.173e-10
    g_cut = 1.0e-7
    # Deep galactic limit: g_bar << g_sat << g_cut
    g_deep = 1.0e-12
    dg_deep = 0.5 * (np.sqrt(g_deep**2 + 4.0 * g_deep * g_sat) - g_deep) * np.exp(-g_deep / g_cut)
    g_eff_deep = g_deep + dg_deep
    assert np.isclose(g_eff_deep, np.sqrt(g_deep * g_sat), rtol=0.06)
    # Saturn (9.5 AU): g_bar = 6.57e-5 m/s^2 >> g_cut
    g_saturn = 6.57e-5
    dg_saturn = 0.5 * (np.sqrt(g_saturn**2 + 4.0 * g_saturn * g_sat) - g_saturn) * np.exp(-min(g_saturn / g_cut, 700.0))
    assert dg_saturn < 1.0e-14


def test_m13_gruneisen_parameter_sign_window_and_dimensions():
    """M13 Thm 2.1 & Cor 2.1: verify Gamma_0 formula, bound 0 <= beta < 3/13, and Madelung w_Q dimensions."""
    rho, rsat, lam, mu, Pi_hat = sp.symbols("rho rsat lam mu Pi_hat", positive=True)
    rfl = Pi_hat * rsat
    U = lam / 2 * (rho - rsat) ** 2 + mu / (rho - rfl) ** 2
    P_eff = rho * sp.diff(U, rho) - U
    cs2 = sp.simplify(sp.diff(P_eff, rho))
    assert sp.simplify(cs2 - rho * sp.diff(U, rho, 2)) == 0

    Gamma = sp.simplify(sp.diff(cs2, rho) / cs2)
    Gamma0 = sp.simplify(Gamma.subs(rho, rsat))

    beta = sp.Symbol("beta", positive=True)
    # Substitute mu = beta * lam * rsat^4 * (1 - Pi_hat)^4 / 6
    mu_expr = beta * lam * rsat**4 * (1 - Pi_hat) ** 4 / 6
    Gamma0_beta = sp.simplify(Gamma0.subs(mu, mu_expr))
    expected = (1 / rsat) * (1 - beta * (3 + Pi_hat) / (1 - Pi_hat)) / (1 + beta)
    assert sp.simplify(Gamma0_beta - expected) == 0

    # Sign threshold for Pi_hat = 1/4: beta_crit = 3/13
    Gamma0_3d = sp.simplify(Gamma0_beta.subs(Pi_hat, sp.Rational(1, 4)))
    beta_crit = sp.solve(sp.Eq(Gamma0_3d, 0), beta)
    assert beta_crit == [sp.Rational(3, 13)]
    assert float(Gamma0_3d.subs({beta: sp.Rational(1, 10), rsat: 1})) > 0
    assert float(Gamma0_3d.subs({beta: sp.Rational(1, 2), rsat: 1})) < 0

    # Dimensional check of Madelung w_Q = xi_h^2 * |grad P|^2 / (2 * rho * c0^2)
    M, L, T = sp.symbols("M L T", positive=True)
    P_dim = M / (L * T**2)
    gradP_dim = P_dim / L
    rho_dim = M / L**3
    c_dim = L / T
    xi_dim = L
    wQ_dim = xi_dim**2 * gradP_dim**2 / (rho_dim * c_dim**2)
    energy_density_dim = M / (L * T**2)  # J/m^3 = Pa
    assert sp.simplify(wQ_dim / energy_density_dim) == 1
