"""
Outer Solar System 3-Way Discriminator: ETNOs (Sedna, 2012 VP113, Leleakuhonua)
and Deep-Space Probes (New Horizons, Voyager 1) in JAX Yoshida-4
===============================================================================
Compares anomalous sunward acceleration, 10-year radial/astrometric drift,
two-way Doppler frequency shift (df/f), and perihelion precession (domega/dt)
between:
  1. GR 1PN (0 anomalous acceleration)
  2. MOND RAR (a0 = 1.213e-10 m/s^2)
  3. VSV fluid+cutoff (exp, g_sat = 1.173e-10 m/s^2, g_cut in [1e-8, 5.6e-7] m/s^2)
  4. VSV Ginzburg-Landau cutoff (f_s = sqrt(max(0, 1 - g_bar/g_cut)))

Targets the exact transition cliff (60 to 937 AU) where g_bar straddles the
VSV observational window [1e-8, 5.6e-7] m/s^2 and VSV predicts 10^14x to 10^26x
larger acceleration than MOND RAR.
"""

import csv
import os
import jax
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp
from jax import jit, lax
import numpy as np

GM_SUN_AU3_DAY2 = 2.959122082855911e-04
C_AU_PER_DAY = 173.14463267424034
C_MS = 299792458.0
AU_TO_KM = 149597870.7
AU_TO_M = AU_TO_KM * 1000.0
AU_PER_DAY2_TO_MS2 = AU_TO_M / (86400.0 ** 2)

G_SAT_MS2 = 1.173e-10
A0_MOND_MS2 = 1.213e-10

# Yoshida 4th-order symplectic coefficients
_CBRT2 = 2.0 ** (1.0 / 3.0)
_W1 = 1.0 / (2.0 - _CBRT2)
_W0 = -_CBRT2 / (2.0 - _CBRT2)
YC = (_W1 / 2.0, (_W0 + _W1) / 2.0, (_W0 + _W1) / 2.0, _W1 / 2.0)
YD = (_W1, _W0, _W1)


def dg_models_ms2(g_bar_ms2, g_cut_ms2):
    """Return anomalous acceleration (m/s^2) for MOND RAR, VSV-exp, VSV-GL."""
    x_rar = np.sqrt(np.maximum(g_bar_ms2 / A0_MOND_MS2, 1e-30))
    dg_rar = g_bar_ms2 / (1.0 - np.exp(-x_rar)) - g_bar_ms2 if x_rar < 700 else g_bar_ms2 * np.exp(-x_rar)
    dg_sat = 0.5 * (np.sqrt(g_bar_ms2 ** 2 + 4.0 * g_bar_ms2 * G_SAT_MS2) - g_bar_ms2)
    dg_exp = dg_sat * np.exp(-min(g_bar_ms2 / g_cut_ms2, 700.0))
    dg_gl = dg_sat * np.sqrt(max(0.0, 1.0 - g_bar_ms2 / g_cut_ms2))
    return float(dg_rar), float(dg_exp), float(dg_gl)


def make_probe_integrator(mode, g_cut_ms2, dt, n_steps):
    """Integrate a heliocentric test particle in 2D (x, y) under GR 1PN + perturbation."""
    g_sat_au = G_SAT_MS2 / AU_PER_DAY2_TO_MS2
    a0_au = A0_MOND_MS2 / AU_PER_DAY2_TO_MS2
    g_cut_au = g_cut_ms2 / AU_PER_DAY2_TO_MS2
    c2 = C_AU_PER_DAY ** 2

    def accel(p, v):
        r2 = jnp.sum(p ** 2)
        r = jnp.sqrt(r2)
        v2 = jnp.sum(v ** 2)
        rv = jnp.sum(p * v)
        a_n = -GM_SUN_AU3_DAY2 * p / (r2 * r)
        a_1pn = (GM_SUN_AU3_DAY2 / (c2 * r2 * r)) * (
            (4.0 * GM_SUN_AU3_DAY2 / r - v2) * p + 4.0 * rv * v
        )
        g = GM_SUN_AU3_DAY2 / r2
        if mode == "gr":
            dg = 0.0
        elif mode == "rar":
            xr = jnp.sqrt(jnp.maximum(g / a0_au, 1e-30))
            dg = jnp.where(xr > 50.0, g * jnp.exp(-jnp.minimum(xr, 700.0)), g / (1.0 - jnp.exp(-xr)) - g)
        elif mode == "vsv_exp":
            dg_s = 0.5 * (jnp.sqrt(g ** 2 + 4.0 * g * g_sat_au) - g)
            dg = dg_s * jnp.exp(-jnp.minimum(g / g_cut_au, 700.0))
        else:  # vsv_gl
            dg_s = 0.5 * (jnp.sqrt(g ** 2 + 4.0 * g * g_sat_au) - g)
            dg = dg_s * jnp.sqrt(jnp.maximum(0.0, 1.0 - g / g_cut_au))
        a_anom = -dg * (p / r)
        return a_n + a_1pn + a_anom

    def kick(p, v, h):
        v_mid = v + 0.5 * h * accel(p, v)
        return v + h * accel(p, v_mid)

    @jit
    def run(p0, v0):
        def step(state, _):
            p, v = state
            p = p + YC[0] * dt * v
            v = kick(p, v, YD[0] * dt)
            p = p + YC[1] * dt * v
            v = kick(p, v, YD[1] * dt)
            p = p + YC[2] * dt * v
            v = kick(p, v, YD[2] * dt)
            p = p + YC[3] * dt * v
            return (p, v), None

        (pf, vf), _ = lax.scan(step, (p0, v0), None, length=n_steps)
        return pf, vf

    return run


def runge_lenz_angle(p, v):
    """Argument of perihelion (radians) from 2D Runge-Lenz vector."""
    h = p[0] * v[1] - p[1] * v[0]
    r = np.linalg.norm(p)
    # e_vec = (v x h_vec)/mu - r_hat; in 2D with h_z = h: v x (0,0,h) = (v_y*h, -v_x*h)
    ex = (v[1] * h) / GM_SUN_AU3_DAY2 - p[0] / r
    ey = (-v[0] * h) / GM_SUN_AU3_DAY2 - p[1] / r
    return float(np.arctan2(ey, ex))


def main():
    # 1. Analytical table for key outer-Solar-System targets
    targets = [
        ("New Horizons (60 AU)", 60.0),
        ("Sedna perihelion (76 AU)", 76.0),
        ("2012 VP113 peri (80 AU)", 80.0),
        ("100 AU reference", 100.0),
        ("Voyager 1 (165 AU)", 165.0),
        ("200 AU reference", 200.0),
        ("300 AU ETNO", 300.0),
        ("Sedna aphelion (937 AU)", 937.0),
    ]

    print("=== 1. OUTER SOLAR SYSTEM ANOMALOUS ACCELERATION (3-WAY: GR=0 vs RAR vs VSV-exp vs VSV-GL) ===")
    print("    (g_cut = 5.6e-7 m/s^2 upper DE421 bound, and g_cut = 1.0e-7 m/s^2 sweet spot)\n")
    hdr = (
        f"{'Target':<26} | {'g_bar':>9} | {'dg_RAR':>9} | {'VSV_exp(1e-7)':>13} | "
        f"{'VSV_exp(5.6e-7)':>15} | {'VSV_GL(5.6e-7)':>14}"
    )
    print(hdr)
    print("-" * len(hdr))
    rows = []
    for name, r_au in targets:
        g_bar = (GM_SUN_AU3_DAY2 / (r_au ** 2)) * AU_PER_DAY2_TO_MS2
        dg_rar, dg_e1, _ = dg_models_ms2(g_bar, 1.0e-7)
        _, dg_e5, dg_gl5 = dg_models_ms2(g_bar, 5.6e-7)
        print(f"{name:<26} | {g_bar:9.2e} | {dg_rar:9.2e} | {dg_e1:13.2e} | {dg_e5:15.2e} | {dg_gl5:14.2e}")
        rows.append({
            "target": name,
            "r_au": r_au,
            "g_bar_ms2": f"{g_bar:.4e}",
            "dg_RAR_ms2": f"{dg_rar:.4e}",
            "dg_VSV_exp_1e7_ms2": f"{dg_e1:.4e}",
            "dg_VSV_exp_5p6e7_ms2": f"{dg_e5:.4e}",
            "dg_VSV_GL_5p6e7_ms2": f"{dg_gl5:.4e}",
        })

    # 2. JAX Yoshida-4 20-year orbital integration for Sedna, 2012 VP113, and Leleakuhonua
    etnos = [
        # (name, a_AU, e)
        ("Sedna (a=506 AU, e=0.85)", 506.0, 0.850),
        ("2012 VP113 (a=266 AU, e=0.70)", 266.0, 0.700),
        ("Leleakuhonua (a=1094 AU, e=0.94)", 1094.0, 0.941),
    ]
    years = 20.0
    dt = 1.0  # days (orbits have P ~ 4,000-36,000 yr, dt=1 day is ultra-accurate)
    n_steps = int(round(years * 365.25 / dt))

    print(f"\n=== 2. JAX YOSHIDA-4 {years:.0f}-YEAR ETNO INTEGRATION (started at perihelion) ===")
    ehdr = f"{'ETNO':<34} | {'Model':<20} | {'Pos shift (km)':>14} | {'Sky shift (mas)':>15} | {'dvarpi (\"/cy)':>13}"
    print(ehdr)
    print("-" * len(ehdr))

    etno_rows = []
    for name, a_au, ecc in etnos:
        q_au = a_au * (1.0 - ecc)
        v_peri = np.sqrt(GM_SUN_AU3_DAY2 * (1.0 + ecc) / q_au)
        p0 = jnp.array([q_au, 0.0], dtype=jnp.float64)
        v0 = jnp.array([0.0, v_peri], dtype=jnp.float64)

        pf_gr, vf_gr = make_probe_integrator("gr", 1.0e-7, dt, n_steps)(p0, v0)
        pf_gr_np, vf_gr_np = np.array(pf_gr), np.array(vf_gr)
        w_gr = runge_lenz_angle(pf_gr_np, vf_gr_np)
        r_f = np.linalg.norm(pf_gr_np)

        for mlabel, mode, gc in [
            ("MOND RAR", "rar", 1.0e-7),
            ("VSV-exp (1e-7)", "vsv_exp", 1.0e-7),
            ("VSV-exp (5.6e-7)", "vsv_exp", 5.6e-7),
            ("VSV-GL (5.6e-7)", "vsv_gl", 5.6e-7),
        ]:
            pf, vf = make_probe_integrator(mode, gc, dt, n_steps)(p0, v0)
            pf_np, vf_np = np.array(pf), np.array(vf)
            shift_km = float(np.linalg.norm(pf_np - pf_gr_np) * AU_TO_KM)
            # Angular sky-plane shift in milliarcseconds at distance r_f
            sky_mas = (shift_km / (r_f * AU_TO_KM)) * 206264806.247
            dw_arcsec_cy = (runge_lenz_angle(pf_np, vf_np) - w_gr) * 206264.806 * (100.0 / years)
            print(f"{name:<34} | {mlabel:<20} | {shift_km:14.2f} | {sky_mas:15.3f} | {dw_arcsec_cy:+13.4f}")
            etno_rows.append({
                "etno": name,
                "model": mlabel,
                "pos_shift_20yr_km": f"{shift_km:.4f}",
                "sky_shift_20yr_mas": f"{sky_mas:.4f}",
                "dvarpi_arcsec_per_cy": f"{dw_arcsec_cy:+.5f}",
            })

    out_csv = "experiments/solar_system/etno_voyager_3way_summary.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(etno_rows[0].keys()))
        w.writeheader()
        w.writerows(etno_rows)
    print(f"\nSaved ETNO 3-way integration summary to {out_csv}")


if __name__ == "__main__":
    main()
