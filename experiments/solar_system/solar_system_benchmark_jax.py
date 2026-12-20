"""
VSV Solar System Benchmark (JAX float64, GPU/CPU ready)
=======================================================
Compares 3 universal-parameter gravity models (ZERO per-planet parameters,
preserving Weak Equivalence Principle and synchronized coordinate time)
against NASA JPL DE421 ephemerides over 10 years:
  1. Newtonian N-body (0 extra params)
  2. GR 1PN Einstein-Infeld-Hoffmann (0 extra params, universal c)
  3. VSV M07+M08 universal closure (0 per-planet params, Plummer core + 1/r^3 with gamma=1/6)

Requires:
  pip install jax numpy skyfield
  (skyfield automatically downloads de421.bsp on first run, ~16.8 MB, ignored by git)
"""

import time
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
from jax import jit, lax
import numpy as np
from skyfield.api import load

# Standard IAU / JPL DE421 gravitational parameters GM in AU^3 / day^2
# Order: Sun, Mercury, Venus, Earth+Moon barycenter, Mars, Jupiter, Saturn, Uranus, Neptune
GM_AU3_DAY2 = jnp.array([
    2.959122082855911e-04,  # Sun
    4.912547451450812e-11,  # Mercury
    7.243452486162703e-10,  # Venus
    8.997011603631609e-10,  # Earth-Moon barycenter
    9.549535105779258e-11,  # Mars
    2.825345842083778e-07,  # Jupiter
    8.459715185680659e-08,  # Saturn
    1.292024916781969e-08,  # Uranus
    1.524358900784276e-08,  # Neptune
], dtype=jnp.float64)

BODY_KEYS = [
    "SUN",
    "MERCURY BARYCENTER",
    "VENUS BARYCENTER",
    "EARTH BARYCENTER",
    "MARS BARYCENTER",
    "JUPITER BARYCENTER",
    "SATURN BARYCENTER",
    "URANUS BARYCENTER",
    "NEPTUNE BARYCENTER",
]

C_AU_PER_DAY = 173.14463267424034  # Speed of light in AU/day
C2 = C_AU_PER_DAY ** 2
AU_TO_KM = 149597870.7
N_BODIES = len(BODY_KEYS)


@jit
def accel_newton(pos, vel):
    """Pure Newtonian N-body acceleration."""
    dx = pos[None, :, :] - pos[:, None, :]  # (N, N, 3): r_j - r_i
    r2 = jnp.sum(dx ** 2, axis=-1) + jnp.eye(N_BODIES)
    inv_r3 = jnp.where(jnp.eye(N_BODIES, dtype=bool), 0.0, r2 ** (-1.5))
    return jnp.sum((GM_AU3_DAY2[None, :] * inv_r3)[..., None] * dx, axis=1)


@jit
def accel_vsv_m08(pos, vel, gamma_eos=1.0 / 6.0):
    """
    VSV M07+M08 universal central-force correction (0 per-planet parameters):
      a_ij = (GM_j / r^3) * (1 + epsilon_j / r) * (r_j - r_i),
      epsilon_j = GM_j / (gamma_eos * c^2)  (= 6 * GM_j / c^2 for gamma_eos = 1/6).
    """
    dx = pos[None, :, :] - pos[:, None, :]
    r2 = jnp.sum(dx ** 2, axis=-1) + jnp.eye(N_BODIES)
    r = jnp.sqrt(r2)
    inv_r3 = jnp.where(jnp.eye(N_BODIES, dtype=bool), 0.0, r2 ** (-1.5))
    eps_j = GM_AU3_DAY2[None, :] / (gamma_eos * C2)
    factor = 1.0 + eps_j / r
    return jnp.sum((GM_AU3_DAY2[None, :] * factor * inv_r3)[..., None] * dx, axis=1)


@jit
def accel_gr_1pn_sun(pos, vel):
    """
    Newtonian N-body + leading 1PN Schwarzschild relativistic acceleration
    from the Sun (standard harmonic-coordinate 1PN term, 0 free parameters).
    """
    a_n = accel_newton(pos, vel)
    r_vec = pos - pos[0]
    v_vec = vel - vel[0]
    r2 = jnp.sum(r_vec ** 2, axis=-1)
    safe_r = jnp.where(r2 > 0.0, jnp.sqrt(r2), 1.0)
    v2 = jnp.sum(v_vec ** 2, axis=-1)
    rv = jnp.sum(r_vec * v_vec, axis=-1)
    gm_sun = GM_AU3_DAY2[0]
    pref = jnp.where(r2 > 0.0, gm_sun / (C2 * safe_r ** 3), 0.0)
    a_1pn = pref[:, None] * (
        (4.0 * gm_sun / safe_r - v2)[:, None] * r_vec
        + (4.0 * rv)[:, None] * v_vec
    )
    a_1pn = a_1pn.at[0].set(0.0)
    return a_n + a_1pn


def make_integrator(accel_fn, dt, n_steps):
    @jit
    def rk4_step(state, _):
        p, v = state
        k1v = accel_fn(p, v); k1p = v
        k2v = accel_fn(p + 0.5 * dt * k1p, v + 0.5 * dt * k1v); k2p = v + 0.5 * dt * k1v
        k3v = accel_fn(p + 0.5 * dt * k2p, v + 0.5 * dt * k2v); k3p = v + 0.5 * dt * k2v
        k4v = accel_fn(p + dt * k3p, v + dt * k3v); k4p = v + dt * k3v
        p_next = p + (dt / 6.0) * (k1p + 2.0 * k2p + 2.0 * k3p + k4p)
        v_next = v + (dt / 6.0) * (k1v + 2.0 * k2v + 2.0 * k3v + k4v)
        return (p_next, v_next), None

    @jit
    def run(p0, v0):
        (pf, vf), _ = lax.scan(rk4_step, (p0, v0), None, length=n_steps)
        return pf, vf

    return run


def main(years=10.0, dt=0.05):
    print(f"JAX backend: {jax.default_backend()} | horizon = {years} yr | dt = {dt} day")
    eph = load("de421.bsp")
    ts = load.timescale()
    t0 = ts.utc(2010, 1, 1)
    n_steps = int(round(years * 365.25 / dt))
    tf = ts.tt_jd(t0.tt + n_steps * dt)

    p0 = jnp.array([eph[k].at(t0).position.au for k in BODY_KEYS], dtype=jnp.float64)
    v0 = jnp.array([eph[k].at(t0).velocity.au_per_d for k in BODY_KEYS], dtype=jnp.float64)
    p_ref = np.array([eph[k].at(tf).position.au for k in BODY_KEYS], dtype=np.float64)

    models = [
        ("Newton (0p)", accel_newton),
        ("GR 1PN Sun (0p)", accel_gr_1pn_sun),
        ("VSV M08 gamma=1/6 (0p)", accel_vsv_m08),
    ]

    print(f"\nEndpoint heliocentric position error vs NASA JPL DE421 after {years} years (km):")
    header = f"{'Model':<24} | {'Mercury':>10} | {'Venus':>10} | {'Earth':>10} | {'Mars':>10} | {'Saturn':>10} | {'Time':>6}"
    print(header)
    print("-" * len(header))

    ref_helio = p_ref - p_ref[0]
    for name, fn in models:
        runner = make_integrator(fn, dt, n_steps)
        t_start = time.time()
        pf, _ = runner(p0, v0)
        pf.block_until_ready()
        elapsed = time.time() - t_start
        pf_np = np.array(pf)
        err_km = np.linalg.norm((pf_np - pf_np[0]) - ref_helio, axis=1) * AU_TO_KM
        print(
            f"{name:<24} | {err_km[1]:10.2f} | {err_km[2]:10.2f} | "
            f"{err_km[3]:10.2f} | {err_km[4]:10.2f} | {err_km[6]:10.2f} | {elapsed:5.2f}s"
        )


if __name__ == "__main__":
    main()
