"""Exploratory-branch check (M05, disconnected from the M00 action).

Not part of the core CI suite; run manually with
    python -m pytest exploratory/disconnected_branches/test_m05_dimensions.py
"""
import numpy as np
import sympy as sp
from scipy import special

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

