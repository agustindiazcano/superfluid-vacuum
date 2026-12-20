"""
M14 VSV: SPARC Galactic Rotation Curve Benchmark (175 galaxies, full radial profiles)
=====================================================================================
Compares:
  1. Newtonian baryons only (0 extra parameters)
  2. MOND / McGaugh RAR interpolation (1 global parameter: a0)
  3. VSV fluid-saturation closure (1 global parameter: g_sat)
  4. BTFR power-law slope on SPARC Table1.mrt (Q = 1)

Standard SPARC mass-to-light ratios (Lelli, McGaugh & Schombert 2016):
  Upsilon_disk = 0.5, Upsilon_bul = 0.7 (at 3.6 um).

Zero per-galaxy dark-matter halo fitting, zero data leakage, zero golden-ratio factors.
"""

import glob
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import linregress

# Conversion: 1 (km/s)^2 / kpc -> m/s^2
KMS2_PER_KPC_TO_MS2 = 1e6 / 3.085677581491367e19  # ~3.24078e-14 m/s^2

UPS_DISK = 0.5
UPS_BUL = 0.7


def load_sparc_rotmod(folder="M14/SPARC_MassModels"):
    pattern = os.path.join(folder, "*_rotmod.dat")
    files = sorted(glob.glob(pattern))
    if not files:
        raise FileNotFoundError(f"No *_rotmod.dat files found in {folder}")

    rows = []
    n_gal = 0
    for fp in files:
        gal = os.path.basename(fp).replace("_rotmod.dat", "")
        try:
            data = np.loadtxt(fp, comments="#")
        except Exception:
            continue
        if data.ndim == 1:
            data = data.reshape(1, -1)
        if data.shape[1] < 6:
            continue

        R = data[:, 0]      # kpc
        Vobs = data[:, 1]   # km/s
        errV = data[:, 2]   # km/s
        Vgas = data[:, 3]   # km/s
        Vdisk = data[:, 4]  # km/s
        Vbul = data[:, 5]   # km/s

        Vbar_sq = (
            np.abs(Vgas) * Vgas
            + UPS_DISK * np.abs(Vdisk) * Vdisk
            + UPS_BUL * np.abs(Vbul) * Vbul
        )
        mask = (R > 0) & (Vobs > 0) & (errV > 0) & (Vbar_sq > 0)
        if not np.any(mask):
            continue
        n_gal += 1
        for r, vo, ev, vb2 in zip(R[mask], Vobs[mask], errV[mask], Vbar_sq[mask]):
            rows.append((gal, r, vo, ev, np.sqrt(vb2)))

    df = pd.DataFrame(rows, columns=["Galaxy", "R_kpc", "Vobs", "errV", "Vbar"])
    df["g_obs"] = (df["Vobs"] ** 2 / df["R_kpc"]) * KMS2_PER_KPC_TO_MS2
    df["g_bar"] = (df["Vbar"] ** 2 / df["R_kpc"]) * KMS2_PER_KPC_TO_MS2
    return df, n_gal


def v_mond_rar(R_kpc, g_bar, a0):
    """McGaugh et al. (2016) Radial Acceleration Relation."""
    x = np.sqrt(np.maximum(g_bar / a0, 1e-30))
    g_pred = g_bar / (1.0 - np.exp(-x))
    return np.sqrt(g_pred * R_kpc / KMS2_PER_KPC_TO_MS2), g_pred


def v_vsv_sat(R_kpc, g_bar, g_sat):
    """VSV 1-parameter fluid-saturation closure: g*(g - g_bar) = g_bar * g_sat."""
    g_pred = 0.5 * (g_bar + np.sqrt(g_bar ** 2 + 4.0 * g_bar * g_sat))
    return np.sqrt(g_pred * R_kpc / KMS2_PER_KPC_TO_MS2), g_pred


def evaluate(name, Vobs, errV, g_obs, Vpred, g_pred, k_params):
    # Standard error floor of 2 km/s to avoid single-point zero-error dominance
    sig = np.sqrt(errV ** 2 + 2.0 ** 2)
    chi2 = float(np.sum(((Vobs - Vpred) / sig) ** 2))
    n = len(Vobs)
    dof = n - k_params
    rmse_v = float(np.sqrt(np.mean((Vobs - Vpred) ** 2)))
    rar_res = np.log10(g_obs) - np.log10(g_pred)
    rar_scatter = float(np.std(rar_res))
    aic = chi2 + 2 * k_params
    bic = chi2 + k_params * np.log(n)
    print(
        f"{name:<22} | k={k_params} | chi2/dof={chi2/dof:6.3f} | "
        f"RMSE={rmse_v:5.2f} km/s | RAR={rar_scatter:.4f} dex | AIC={aic:9.1f} | BIC={bic:9.1f}"
    )
    return {"chi2": chi2, "dof": dof, "rmse": rmse_v, "rar": rar_scatter, "aic": aic, "bic": bic}


def check_btfr(folder="M14/SPARC_MassModels"):
    table_path = os.path.join(folder, "Table1.mrt")
    if not os.path.exists(table_path):
        return
    cols = [
        "Galaxy", "T", "D", "eD", "fD", "Inc", "eInc",
        "L3.6", "eL", "Reff", "SBeff", "Rdisk", "SBdisk",
        "MHI", "RHI", "Vflat", "eVflat", "Q", "Ref",
    ]
    df = pd.read_csv(table_path, sep=r"\s+", comment="#", header=None, names=cols)
    for c in ["D", "L3.6", "MHI", "Q", "Vflat"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df[(df["Q"] == 1) & (df["L3.6"] > 0) & (df["MHI"] >= 0) & (df["Vflat"] > 0)].copy()
    df["Mbar"] = (0.5 * df["L3.6"] + 1.33 * df["MHI"]) * 1e9
    res = linregress(np.log10(df["Mbar"]), np.log10(df["Vflat"]))
    print("\n--- BTFR on SPARC Table1.mrt (Q = 1) ---")
    print(f"Galaxies: {len(df)} | slope = {res.slope:.4f} +/- {res.stderr:.4f} (VSV/MOND 1/4 = 0.2500) | R = {res.rvalue:.4f}")


def main():
    df, n_gal = load_sparc_rotmod()
    print(f"Loaded SPARC radial profiles: {n_gal} galaxies, {len(df)} radial data points")
    print(f"Mass-to-light: Upsilon_disk={UPS_DISK}, Upsilon_bul={UPS_BUL}\n")

    R = df["R_kpc"].values
    Vobs = df["Vobs"].values
    errV = df["errV"].values
    Vbar = df["Vbar"].values
    g_obs = df["g_obs"].values
    g_bar = df["g_bar"].values

    sig = np.sqrt(errV ** 2 + 2.0 ** 2)

    # Fit global a0 (MOND RAR)
    res_mond = minimize_scalar(
        lambda log_a0: np.sum(((Vobs - v_mond_rar(R, g_bar, 10 ** log_a0)[0]) / sig) ** 2),
        bounds=(-11.5, -8.5),
        method="bounded",
    )
    a0_best = 10 ** res_mond.x

    # Fit global g_sat (VSV 1-param saturation)
    res_vsv = minimize_scalar(
        lambda log_gs: np.sum(((Vobs - v_vsv_sat(R, g_bar, 10 ** log_gs)[0]) / sig) ** 2),
        bounds=(-11.5, -8.5),
        method="bounded",
    )
    gsat_best = 10 ** res_vsv.x

    print(f"Fitted global scales: MOND a0 = {a0_best:.3e} m/s^2 | VSV g_sat = {gsat_best:.3e} m/s^2\n")

    evaluate("Newton (baryons)", Vobs, errV, g_obs, Vbar, g_bar, k_params=0)
    v_m, g_m = v_mond_rar(R, g_bar, a0_best)
    evaluate("MOND RAR (1p)", Vobs, errV, g_obs, v_m, g_m, k_params=1)
    v_v, g_v = v_vsv_sat(R, g_bar, gsat_best)
    evaluate("VSV saturation (1p)", Vobs, errV, g_obs, v_v, g_v, k_params=1)

    # Solar System safety check at 1 AU (g_bar ~ 5.93e-3 m/s^2)
    g_earth = 5.93e-3
    g_vsv_earth = 0.5 * (g_earth + np.sqrt(g_earth ** 2 + 4.0 * g_earth * gsat_best))
    rel_dev = (g_vsv_earth - g_earth) / g_earth
    print(f"\nSolar System check (1 AU, g_bar = 5.93e-3 m/s^2): fractional VSV deviation = {rel_dev:.2e}")

    check_btfr()


if __name__ == "__main__":
    main()
