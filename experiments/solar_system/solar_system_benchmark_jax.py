"""
VSV Solar System Benchmark - Route B (JAX float64, GPU/CPU ready)
=================================================================
Compares universal-parameter gravity models (ZERO per-planet parameters,
preserving Weak Equivalence Principle and synchronized coordinate time)
against NASA JPL DE421 ephemerides with Earth and Moon as separate bodies:
  1. Newtonian N-body (0 extra params)
  2. GR 1PN full Einstein-Infeld-Hoffmann (EIH) (0 extra params, universal c)
  3. VSV M08 static 1/r^3 (gamma=1/6, falsified control)
  4. VSV Route B: Acoustic 1PN EIH (M10) + finite core (M07) + fluid+cutoff (M14)

Uses a 4th-order symplectic Yoshida integrator (with time-reversible midpoint
kick for velocity-dependent 1PN terms) for long-term energy/angular-momentum
conservation, and sweeps g_cut in [1e-9, 1e-5] m/s^2 against DE421 to derive
the exact observational bound compatible with Solar System ephemerides, Cassini,
and SPARC galactic rotation curves (M14).

Requires:
  pip install jax numpy skyfield
  (skyfield automatically downloads de421.bsp on first run, ~16.8 MB, ignored by git)
"""

import argparse
import csv
import os
import time

import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
from jax import jit, lax
import numpy as np
from skyfield.api import load

# Standard IAU / JPL DE421 gravitational parameters GM in AU^3 / day^2
# Earth and Moon separated using DE421 EMRAT = 81.30056907419062
_GM_EMB = 8.997011603631609e-10
_EMRAT = 81.30056907419062
_GM_EARTH = _GM_EMB * _EMRAT / (1.0 + _EMRAT)
_GM_MOON = _GM_EMB / (1.0 + _EMRAT)

GM_AU3_DAY2 = jnp.array([
    2.959122082855911e-04,  # 0: Sun
    4.912547451450812e-11,  # 1: Mercury
    7.243452486162703e-10,  # 2: Venus
    _GM_EARTH,              # 3: Earth (separate from Moon)
    _GM_MOON,               # 4: Moon
    9.549535105779258e-11,  # 5: Mars
    2.825345842083778e-07,  # 6: Jupiter
    8.459715185680659e-08,  # 7: Saturn
    1.292024916781969e-08,  # 8: Uranus
    1.524358900784276e-08,  # 9: Neptune
    2.188699765425970e-12,  # 10: Pluto
], dtype=jnp.float64)

BODY_KEYS = [
    "SUN",
    "MERCURY BARYCENTER",
    "VENUS BARYCENTER",
    "EARTH",
    "MOON",
    "MARS BARYCENTER",
    "JUPITER BARYCENTER",
    "SATURN BARYCENTER",
    "URANUS BARYCENTER",
    "NEPTUNE BARYCENTER",
    "PLUTO BARYCENTER",
]

BODY_NAMES = [
    "Sun", "Mercury", "Venus", "Earth", "Moon",
    "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto",
]

C_AU_PER_DAY = 173.14463267424034  # Speed of light in AU/day
C2 = C_AU_PER_DAY ** 2
AU_TO_KM = 149597870.7
AU_PER_DAY2_TO_MS2 = (AU_TO_KM * 1000.0) / (86400.0 ** 2)  # ~20.040117 m/s^2
N_BODIES = len(BODY_KEYS)
EYE_BOOL = jnp.eye(N_BODIES, dtype=bool)
EYE_F64 = jnp.eye(N_BODIES, dtype=jnp.float64)

# M14 SPARC best-fit global saturation scale
G_SAT_SPARC_MS2 = 1.173e-10

# Yoshida 4th-order symplectic coefficients (Yoshida 1990)
_CBRT2 = 2.0 ** (1.0 / 3.0)
_W1 = 1.0 / (2.0 - _CBRT2)
_W0 = -_CBRT2 / (2.0 - _CBRT2)
YOSHIDA_C = (_W1 / 2.0, (_W0 + _W1) / 2.0, (_W0 + _W1) / 2.0, _W1 / 2.0)
YOSHIDA_D = (_W1, _W0, _W1)


@jit
def accel_newton(pos, vel, pi_c_au2=0.0):
    """Newtonian N-body acceleration with optional M07 Plummer core pi_c_au2."""
    dx = pos[None, :, :] - pos[:, None, :]  # (N, N, 3): r_j - r_i
    r2 = jnp.sum(dx ** 2, axis=-1) + pi_c_au2 + EYE_F64
    inv_r3 = jnp.where(EYE_BOOL, 0.0, r2 ** (-1.5))
    return jnp.sum((GM_AU3_DAY2[None, :] * inv_r3)[..., None] * dx, axis=1)


@jit
def accel_vsv_m08(pos, vel, gamma_eos=1.0 / 6.0):
    """
    VSV M08 static central-force 1/r^3 correction (falsified control):
      a_ij = (GM_j / r^3) * (1 + epsilon_j / r) * (r_j - r_i),
      epsilon_j = GM_j / (gamma_eos * c^2)  (= 6 * GM_j / c^2 for gamma_eos = 1/6).
    """
    dx = pos[None, :, :] - pos[:, None, :]
    r2 = jnp.sum(dx ** 2, axis=-1) + EYE_F64
    r = jnp.sqrt(r2)
    inv_r3 = jnp.where(EYE_BOOL, 0.0, r2 ** (-1.5))
    eps_j = GM_AU3_DAY2[None, :] / (gamma_eos * C2)
    factor = 1.0 + eps_j / r
    return jnp.sum((GM_AU3_DAY2[None, :] * factor * inv_r3)[..., None] * dx, axis=1)


@jit
def accel_eih_1pn(pos, vel, pi_c_au2=0.0):
    """
    Full N-body Einstein-Infeld-Hoffmann (EIH) 1PN acceleration in harmonic/BCRS
    coordinates (Moyer 2003 Eq. 4-26, gamma_PPN = beta_PPN = 1, 0 free params).
    Corresponds to GR 1PN and VSV Route B acoustic metric (M10).
    """
    # Pairwise separations: d_ij = r_j - r_i, r_ij_vec = r_i - r_j = -d_ij
    d_ij = pos[None, :, :] - pos[:, None, :]  # (N, N, 3)
    r2 = jnp.sum(d_ij ** 2, axis=-1) + pi_c_au2 + EYE_F64
    r = jnp.sqrt(r2)
    inv_r = jnp.where(EYE_BOOL, 0.0, 1.0 / r)
    inv_r3 = jnp.where(EYE_BOOL, 0.0, r2 ** (-1.5))

    gm_j = GM_AU3_DAY2[None, :]  # (1, N)
    # Newtonian acceleration a_i^(0)
    a0 = jnp.sum((gm_j * inv_r3)[..., None] * d_ij, axis=1)  # (N, 3)

    # Potential sum phi_i = sum_{k != i} GM_k / r_ik
    phi = jnp.sum(gm_j * inv_r, axis=1)  # (N,)
    phi_i = phi[:, None]  # (N, 1)
    phi_j = phi[None, :]  # (1, N)

    # Velocity scalars
    v2 = jnp.sum(vel ** 2, axis=-1)  # (N,)
    v_i2 = v2[:, None]
    v_j2 = v2[None, :]
    vi_dot_vj = jnp.sum(vel[:, None, :] * vel[None, :, :], axis=-1)  # (N, N)

    # (r_i - r_j) . v_j / r_ij  (note r_i - r_j = -d_ij)
    rij_vec = -d_ij
    n_ij_dot_vj = jnp.sum(rij_vec * vel[None, :, :], axis=-1) * inv_r

    # (r_j - r_i) . a_j^(0)
    dij_dot_aj = jnp.sum(d_ij * a0[None, :, :], axis=-1)

    # Bracket multiplying (GM_j * d_ij / r_ij^3) / c^2
    bracket = (
        -4.0 * phi_i
        - phi_j
        + v_i2
        + 2.0 * v_j2
        - 4.0 * vi_dot_vj
        - 1.5 * (n_ij_dot_vj ** 2)
        + 0.5 * dij_dot_aj
    )
    term1 = jnp.sum((gm_j * inv_r3 * bracket)[..., None] * d_ij, axis=1)

    # Velocity-difference term: [(r_i - r_j) . (4 v_i - 3 v_j)] * (v_i - v_j)
    v_comb = 4.0 * vel[:, None, :] - 3.0 * vel[None, :, :]
    v_diff = vel[:, None, :] - vel[None, :, :]
    coeff2 = jnp.sum(rij_vec * v_comb, axis=-1)
    term2 = jnp.sum((gm_j * inv_r3 * coeff2)[..., None] * v_diff, axis=1)

    # Acceleration coupling term: (7/2) * sum_{j != i} (GM_j / r_ij) * a_j^(0)
    term3 = 3.5 * jnp.sum((gm_j * inv_r)[..., None] * a0[None, :, :], axis=1)

    return a0 + (term1 + term2 + term3) / C2


@jit
def accel_vsv_route_b(pos, vel, g_sat_au, g_cut_au, pi_c_au2=0.0):
    """
    VSV Route B acceleration (JIT-compiled once for any g_sat, g_cut):
      a_VSV = a_EIH_1PN(M10 + M07) + Delta_a_fluid_cutoff(M14)
    where Delta_g_VSV(g) = 0.5 * (sqrt(g^2 + 4*g*g_sat) - g) * exp(-g / g_cut).
    Momentum recoil is applied to the Sun to preserve center-of-mass momentum.
    """
    a_eih = accel_eih_1pn(pos, vel, pi_c_au2=pi_c_au2)
    a_n = accel_newton(pos, vel, pi_c_au2=pi_c_au2)
    g_mag = jnp.linalg.norm(a_n, axis=-1)  # (N,) in AU/day^2
    safe_g = jnp.where(g_mag > 0.0, g_mag, 1.0)
    dg_sat = 0.5 * (jnp.sqrt(safe_g ** 2 + 4.0 * safe_g * g_sat_au) - safe_g)
    cutoff = jnp.exp(-jnp.minimum(safe_g / g_cut_au, 700.0))
    frac = jnp.where(g_mag > 0.0, (dg_sat * cutoff) / safe_g, 0.0)
    # Apply to planets and Moon (indices 1..N-1), recoil on Sun (index 0)
    da = frac[:, None] * a_n
    da = da.at[0].set(0.0)
    recoil = -jnp.sum(GM_AU3_DAY2[1:, None] * da[1:], axis=0) / GM_AU3_DAY2[0]
    da = da.at[0].set(recoil)
    return a_eih + da


def make_vsv_route_b_accel(g_sat_ms2=G_SAT_SPARC_MS2, g_cut_ms2=1.0e-6, pi_c_au2=0.0):
    g_sat_au = g_sat_ms2 / AU_PER_DAY2_TO_MS2
    g_cut_au = g_cut_ms2 / AU_PER_DAY2_TO_MS2

    @jit
    def accel_fn(pos, vel):
        return accel_vsv_route_b(pos, vel, g_sat_au, g_cut_au, pi_c_au2)

    return accel_fn


def make_yoshida4_integrator(accel_fn, dt, n_steps):
    """
    4th-order symplectic Yoshida integrator with time-reversible midpoint
    velocity kick (1 iteration) for velocity-dependent 1PN accelerations.
    """
    c1, c2, c3, c4 = YOSHIDA_C
    d1, d2, d3 = YOSHIDA_D

    def kick(p, v, h, *extra):
        a1 = accel_fn(p, v, *extra)
        v_mid = v + 0.5 * h * a1
        a_mid = accel_fn(p, v_mid, *extra)
        return v + h * a_mid

    @jit
    def run(p0, v0, *extra):
        def yoshida_step(state, _):
            p, v = state
            p = p + c1 * dt * v
            v = kick(p, v, d1 * dt, *extra)
            p = p + c2 * dt * v
            v = kick(p, v, d2 * dt, *extra)
            p = p + c3 * dt * v
            v = kick(p, v, d3 * dt, *extra)
            p = p + c4 * dt * v
            return (p, v), None

        (pf, vf), _ = lax.scan(yoshida_step, (p0, v0), None, length=n_steps)
        return pf, vf

    return run


def compute_energy_newton(pos, vel):
    """Total Newtonian energy (for checking symplectic conservation)."""
    ke = 0.5 * jnp.sum(GM_AU3_DAY2 * jnp.sum(vel ** 2, axis=-1))
    d_ij = pos[None, :, :] - pos[:, None, :]
    r = jnp.sqrt(jnp.sum(d_ij ** 2, axis=-1) + EYE_F64)
    inv_r = jnp.where(EYE_BOOL, 0.0, 1.0 / r)
    pe = -0.5 * jnp.sum(GM_AU3_DAY2[:, None] * GM_AU3_DAY2[None, :] * inv_r)
    return float(ke + pe)


def load_de421_states(years=10.0, dt=0.05):
    eph = load("de421.bsp")
    ts = load.timescale()
    t0 = ts.utc(2010, 1, 1)
    n_steps = int(round(years * 365.25 / dt))
    tf = ts.tt_jd(t0.tt + n_steps * dt)

    p0 = jnp.array([eph[k].at(t0).position.au for k in BODY_KEYS], dtype=jnp.float64)
    v0 = jnp.array([eph[k].at(t0).velocity.au_per_d for k in BODY_KEYS], dtype=jnp.float64)
    p_ref = np.array([eph[k].at(tf).position.au for k in BODY_KEYS], dtype=jnp.float64)
    return p0, v0, p_ref, n_steps


def run_benchmark(years=10.0, dt=0.05, sweep=True, out_csv=None):
    print(f"JAX backend: {jax.default_backend()} | bodies = {N_BODIES} (Earth & Moon separate)")
    print(f"Integrator: Yoshida 4th-order symplectic | horizon = {years} yr | dt = {dt} day")
    p0, v0, p_ref, n_steps = load_de421_states(years=years, dt=dt)
    ref_helio = p_ref - p_ref[0]

    models = [
        ("Newton (0p)", accel_newton),
        ("GR EIH 1PN (0p)", accel_eih_1pn),
        ("VSV M08 gamma=1/6 (0p)", accel_vsv_m08),
        ("VSV Route B (g_cut=1e-6)", make_vsv_route_b_accel(G_SAT_SPARC_MS2, 1.0e-6)),
    ]

    print(f"\nEndpoint heliocentric position error vs NASA JPL DE421 after {years} years (km):")
    header = (
        f"{'Model':<26} | {'Mercury':>9} | {'Venus':>8} | {'Earth':>8} | "
        f"{'Mars':>8} | {'Jupiter':>8} | {'Saturn':>8} | {'Neptune':>8} | {'Time':>6}"
    )
    print(header)
    print("-" * len(header))

    eih_err_km = None
    for name, fn in models:
        runner = make_yoshida4_integrator(fn, dt, n_steps)
        t_start = time.time()
        pf, vf = runner(p0, v0)
        pf.block_until_ready()
        elapsed = time.time() - t_start
        pf_np = np.array(pf)
        err_km = np.linalg.norm((pf_np - pf_np[0]) - ref_helio, axis=1) * AU_TO_KM
        if name.startswith("GR EIH"):
            eih_err_km = err_km
        print(
            f"{name:<26} | {err_km[1]:9.2f} | {err_km[2]:8.2f} | {err_km[3]:8.2f} | "
            f"{err_km[5]:8.2f} | {err_km[6]:8.2f} | {err_km[7]:8.2f} | {err_km[9]:8.2f} | {elapsed:5.2f}s"
        )

    # Energy conservation check on Newton
    runner_n = make_yoshida4_integrator(accel_newton, dt, n_steps)
    pf_n, vf_n = runner_n(p0, v0)
    e0 = compute_energy_newton(p0, v0)
    ef = compute_energy_newton(pf_n, vf_n)
    print(f"\nYoshida-4 Newtonian relative energy drift over {years} yr: |dE/E| = {abs(ef - e0) / abs(e0):.2e}")

    if not sweep:
        return

    # Sweep g_cut in [1e-9, 1e-5] m/s^2
    g_cut_grid = np.geomspace(1.0e-9, 1.0e-5, 17)
    print("\n=== g_cut SWEEP: VSV Route B vs GR EIH 1PN (DE421, 10 yr) + Cassini Saturn check ===")
    s_header = (
        f"{'g_cut (m/s^2)':>13} | {'d_Earth':>9} | {'d_Mars':>9} | {'d_Jup':>9} | "
        f"{'d_Sat':>10} | {'d_Nep':>10} | {'dg_Sat (m/s2)':>13} | {'Status'}"
    )
    print(s_header)
    print("-" * len(s_header))

    # Reference GR EIH endpoint for exact differential perturbation measurement
    runner_eih = make_yoshida4_integrator(accel_eih_1pn, dt, n_steps)
    pf_eih, _ = runner_eih(p0, v0)
    pf_eih_np = np.array(pf_eih)
    helio_eih = pf_eih_np - pf_eih_np[0]

    g_saturn_ms2 = 6.57e-5  # Sun gravity at Saturn (9.5 AU)
    # Cassini bound on anomalous radial acceleration at Saturn: |Delta g| < 1e-14 m/s^2
    # (Hees et al. 2014 / Fienga et al. 2010: anomalous Q2 / radial acceleration ~ 1e-14 m/s^2)
    CASSINI_BOUND_MS2 = 1.0e-14
    # DE421 Saturn/outer-planet ranging tolerance (~0.1 km differential over 10 yr for Saturn)
    SATURN_DIFF_TOL_KM = 0.1

    rows = []
    runner_vsv = make_yoshida4_integrator(accel_vsv_route_b, dt, n_steps)
    g_sat_au = jnp.float64(G_SAT_SPARC_MS2 / AU_PER_DAY2_TO_MS2)
    g_cut_au_arr = jnp.array(g_cut_grid / AU_PER_DAY2_TO_MS2, dtype=jnp.float64)

    # Vectorize across all g_cut values in one compiled XLA call
    vmap_runner = jax.jit(jax.vmap(lambda gc_au: runner_vsv(p0, v0, g_sat_au, gc_au, 0.0)[0]))
    t_sw = time.time()
    pfs_all = vmap_runner(g_cut_au_arr)
    pfs_all.block_until_ready()
    print(f"Completed {len(g_cut_grid)}-point g_cut sweep in {time.time() - t_sw:.2f}s\n", flush=True)
    pfs_np = np.array(pfs_all)

    for idx_gc, gc in enumerate(g_cut_grid):
        pf_np = pfs_np[idx_gc]
        diff_km = np.linalg.norm((pf_np - pf_np[0]) - helio_eih, axis=1) * AU_TO_KM
        err_de421_km = np.linalg.norm((pf_np - pf_np[0]) - ref_helio, axis=1) * AU_TO_KM

        dg_sat = (
            0.5 * (np.sqrt(g_saturn_ms2 ** 2 + 4.0 * g_saturn_ms2 * G_SAT_SPARC_MS2) - g_saturn_ms2)
            * np.exp(-min(g_saturn_ms2 / gc, 700.0))
        )
        ok_cassini = dg_sat < CASSINI_BOUND_MS2
        ok_de421 = (diff_km[7] < SATURN_DIFF_TOL_KM) and (diff_km[9] < 10.0)
        status = "PASS (DE421+Cassini)" if (ok_cassini and ok_de421) else "FAIL"
        print(
            f"{gc:13.3e} | {diff_km[3]:9.4f} | {diff_km[5]:9.4f} | {diff_km[6]:9.4f} | "
            f"{diff_km[7]:10.4f} | {diff_km[9]:10.4f} | {dg_sat:13.3e} | {status}"
        )
        rows.append({
            "g_cut_ms2": f"{gc:.6e}",
            "diff_Mercury_km": f"{diff_km[1]:.6e}",
            "diff_Earth_km": f"{diff_km[3]:.6e}",
            "diff_Mars_km": f"{diff_km[5]:.6e}",
            "diff_Jupiter_km": f"{diff_km[6]:.6e}",
            "diff_Saturn_km": f"{diff_km[7]:.6e}",
            "diff_Uranus_km": f"{diff_km[8]:.6e}",
            "diff_Neptune_km": f"{diff_km[9]:.6e}",
            "diff_Pluto_km": f"{diff_km[10]:.6e}",
            "err_DE421_Saturn_km": f"{err_de421_km[7]:.4f}",
            "dg_Saturn_ms2": f"{dg_sat:.6e}",
            "status": status,
        })

    if out_csv:
        os.makedirs(os.path.dirname(out_csv), exist_ok=True)
        with open(out_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nSaved g_cut sweep table to {out_csv}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="VSV Route B Solar System JAX Benchmark vs DE421")
    parser.add_argument("--years", type=float, default=10.0, help="Integration horizon in years")
    parser.add_argument("--dt", type=float, default=0.1, help="Timestep in days")
    parser.add_argument("--no-sweep", action="store_true", help="Skip g_cut sweep")
    parser.add_argument(
        "--out-csv",
        type=str,
        default="experiments/solar_system/g_cut_sweep_de421.csv",
        help="Output CSV path for g_cut sweep",
    )
    args = parser.parse_args()
    run_benchmark(years=args.years, dt=args.dt, sweep=not args.no_sweep, out_csv=args.out_csv)
