"""
M14 VSV: Full SPARC Galactic Rotation Curve Benchmark (175 galaxies, 3389 points)
=================================================================================
Tests generalization across dwarf, intermediate, and massive spirals (including
blind out-of-sample cross-validation: train on massive -> predict dwarfs, and
vice versa), comparing:
  1. Newtonian baryons only (k = 0)
  2. MOND / McGaugh RAR interpolation (k = 1 global)
  3. VSV simple saturation: g*(g - g_bar) = g_bar * g_sat (k = 1 global)
  4. VSV Cassini-safe saturation (n = 2): g = g_bar * (1 + (g_sat/g_bar)^2)^(1/4) (k = 1 global)
  5. LCDM NFW dark-matter halo fit per galaxy (k = 2 * N_gal = 350 parameters)

Standard SPARC mass-to-light ratios (Lelli, McGaugh & Schombert 2016):
  Upsilon_disk = 0.5, Upsilon_bul = 0.7 (at 3.6 um).

Zero data leakage, zero golden-ratio factors.
"""

import glob
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize, minimize_scalar
from scipy.stats import linregress

KMS2_PER_KPC_TO_MS2 = 1e6 / 3.085677581491367e19
UPS_DISK = 0.5
UPS_BUL = 0.7
ERR_FLOOR = 2.0  # km/s


def load_sparc_rotmod(folder="M14/SPARC_MassModels"):
    files = sorted(glob.glob(os.path.join(folder, "*_rotmod.dat")))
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

        R, Vobs, errV, Vgas, Vdisk, Vbul = data[:, 0], data[:, 1], data[:, 2], data[:, 3], data[:, 4], data[:, 5]
        Vbar_sq = (
            np.abs(Vgas) * Vgas
            + UPS_DISK * np.abs(Vdisk) * Vdisk
            + UPS_BUL * np.abs(Vbul) * Vbul
        )
        mask = (R > 0) & (Vobs > 0) & (errV > 0) & (Vbar_sq > 0)
        if not np.any(mask):
            continue
        n_gal += 1
        vmax = float(np.max(Vobs[mask]))
        for r, vo, ev, vb2 in zip(R[mask], Vobs[mask], errV[mask], Vbar_sq[mask]):
            rows.append((gal, r, vo, ev, np.sqrt(vb2), vmax))

    df = pd.DataFrame(rows, columns=["Galaxy", "R_kpc", "Vobs", "errV", "Vbar", "Vmax_gal"])
    df["g_obs"] = (df["Vobs"] ** 2 / df["R_kpc"]) * KMS2_PER_KPC_TO_MS2
    df["g_bar"] = (df["Vbar"] ** 2 / df["R_kpc"]) * KMS2_PER_KPC_TO_MS2
    df["sig"] = np.sqrt(df["errV"] ** 2 + ERR_FLOOR ** 2)
    return df, n_gal


def v_mond_rar(R_kpc, g_bar, a0):
    x = np.sqrt(np.maximum(g_bar / a0, 1e-30))
    g_pred = g_bar / (1.0 - np.exp(-x))
    return np.sqrt(g_pred * R_kpc / KMS2_PER_KPC_TO_MS2), g_pred


def v_vsv_simple(R_kpc, g_bar, g_sat):
    g_pred = 0.5 * (g_bar + np.sqrt(g_bar ** 2 + 4.0 * g_bar * g_sat))
    return np.sqrt(g_pred * R_kpc / KMS2_PER_KPC_TO_MS2), g_pred


def v_vsv_cassini_safe(R_kpc, g_bar, g_sat, n=2.0):
    """VSV steep-transition closure: g = g_bar * (1 + (g_sat/g_bar)^n)^(1/(2n))."""
    g_pred = g_bar * (1.0 + (g_sat / g_bar) ** n) ** (1.0 / (2.0 * n))
    return np.sqrt(g_pred * R_kpc / KMS2_PER_KPC_TO_MS2), g_pred


def v_nfw_halo(R_kpc, log_v200, log_rs):
    """NFW circular velocity squared (2 free params per galaxy: V_200, r_s)."""
    v200 = 10.0 ** log_v200
    rs = 10.0 ** log_rs
    x = R_kpc / rs
    # Standard NFW profile shape: V^2(r) = V_s^2 * (ln(1+x) - x/(1+x)) / x
    f_x = np.log(1.0 + x) - x / (1.0 + x)
    return (v200 ** 2) * np.maximum(f_x / np.maximum(x, 1e-12), 0.0)


def fit_nfw_all_galaxies(df):
    v_pred = np.zeros(len(df))
    g_pred = np.zeros(len(df))
    n_gal = 0
    for gal, sub in df.groupby("Galaxy"):
        n_gal += 1
        idx = sub.index.values
        R = sub["R_kpc"].values
        Vobs = sub["Vobs"].values
        Vbar2 = sub["Vbar"].values ** 2
        sig = sub["sig"].values

        def obj(p):
            vh2 = v_nfw_halo(R, p[0], p[1])
            vp = np.sqrt(Vbar2 + vh2)
            return float(np.sum(((Vobs - vp) / sig) ** 2))

        res = minimize(
            obj,
            x0=[np.log10(max(np.max(Vobs), 30.0)), 0.8],
            bounds=[(0.5, 3.0), (-1.0, 2.5)],
            method="L-BFGS-B",
        )
        vh2 = v_nfw_halo(R, res.x[0], res.x[1])
        vp = np.sqrt(Vbar2 + vh2)
        v_pred[idx] = vp
        g_pred[idx] = (vp ** 2 / R) * KMS2_PER_KPC_TO_MS2
    return v_pred, g_pred, 2 * n_gal


def report_row(name, df, Vpred, g_pred, k_params):
    Vobs, sig, g_obs = df["Vobs"].values, df["sig"].values, df["g_obs"].values
    chi2 = float(np.sum(((Vobs - Vpred) / sig) ** 2))
    n = len(Vobs)
    dof = n - k_params
    rmse = float(np.sqrt(np.mean((Vobs - Vpred) ** 2)))
    rar = float(np.std(np.log10(g_obs) - np.log10(g_pred)))
    aic = chi2 + 2 * k_params
    bic = chi2 + k_params * np.log(n)
    print(
        f"{name:<26} | k={k_params:3d} | chi2/dof={chi2/dof:6.2f} | "
        f"RMSE={rmse:5.2f} km/s | RAR={rar:.4f} dex | AIC={aic:9.1f} | BIC={bic:9.1f}"
    )
    return chi2, rmse, rar, aic, bic


def fit_scalar_model(df, fn):
    R, Vobs, g_bar, sig = df["R_kpc"].values, df["Vobs"].values, df["g_bar"].values, df["sig"].values
    res = minimize_scalar(
        lambda lg: float(np.sum(((Vobs - fn(R, g_bar, 10 ** lg)[0]) / sig) ** 2)),
        bounds=(-11.5, -8.5),
        method="bounded",
    )
    return 10 ** res.x


def main():
    df, n_gal = load_sparc_rotmod()
    print(f"SPARC full radial dataset: {n_gal} galaxies, {len(df)} radial data points")
    print(f"Mass-to-light: Upsilon_disk={UPS_DISK}, Upsilon_bul={UPS_BUL}, err_floor={ERR_FLOOR} km/s\n")

    a0_mond = fit_scalar_model(df, v_mond_rar)
    gs_simp = fit_scalar_model(df, v_vsv_simple)
    gs_cass = fit_scalar_model(df, v_vsv_cassini_safe)

    print(
        f"Global scales: MOND a0 = {a0_mond:.3e} | "
        f"VSV-simple g_sat = {gs_simp:.3e} | VSV-n2 g_sat = {gs_cass:.3e} m/s^2\n"
    )

    R, g_bar = df["R_kpc"].values, df["g_bar"].values
    print("=== 1. GLOBAL COMPARISON (ALL 175 GALAXIES, 3389 POINTS) ===")
    report_row("Newton (baryons)", df, df["Vbar"].values, g_bar, 0)
    vm, gm = v_mond_rar(R, g_bar, a0_mond)
    report_row("MOND RAR (1p global)", df, vm, gm, 1)
    vs, gs = v_vsv_simple(R, g_bar, gs_simp)
    report_row("VSV simple (1p global)", df, vs, gs, 1)
    vc, gc = v_vsv_cassini_safe(R, g_bar, gs_cass)
    report_row("VSV Cassini-safe n=2 (1p)", df, vc, gc, 1)
    vn, gn, k_nfw = fit_nfw_all_galaxies(df)
    report_row(f"LCDM NFW ({k_nfw}p per-gal)", df, vn, gn, k_nfw)

    print("\n=== 2. SOLAR SYSTEM / CASSINI CHECK (SATURN at 9.5 AU, g_bar = 6.57e-5 m/s^2) ===")
    g_saturn = 6.57e-5
    for label, fn, scale in [
        ("MOND RAR", lambda g, s: g / (1.0 - np.exp(-np.sqrt(g / s))), a0_mond),
        ("VSV simple (n=1)", lambda g, s: 0.5 * (g + np.sqrt(g**2 + 4*g*s)), gs_simp),
        ("VSV Cassini-safe (n=2)", lambda g, s: g * (1.0 + (s / g)**2)**0.25, gs_cass),
    ]:
        dg = fn(g_saturn, scale) - g_saturn
        print(f"  {label:<24}: Delta_g(Saturn) = {dg:.3e} m/s^2  (rel = {dg/g_saturn:.2e})")

    print("\n=== 3. STRATIFIED PERFORMANCE: DWARFS vs INTERMEDIATE vs MASSIVE ===")
    bins = [
        ("Dwarfs (Vmax < 80)", df["Vmax_gal"] < 80),
        ("Interm (80 <= Vmax < 160)", (df["Vmax_gal"] >= 80) & (df["Vmax_gal"] < 160)),
        ("Massive (Vmax >= 160)", df["Vmax_gal"] >= 160),
    ]
    for bname, mask in bins:
        sub = df[mask]
        ng = sub["Galaxy"].nunique()
        rmse_m = np.sqrt(np.mean((sub["Vobs"].values - vm[mask]) ** 2))
        rmse_s = np.sqrt(np.mean((sub["Vobs"].values - vs[mask]) ** 2))
        rmse_c = np.sqrt(np.mean((sub["Vobs"].values - vc[mask]) ** 2))
        rmse_n = np.sqrt(np.mean((sub["Vobs"].values - vn[mask]) ** 2))
        print(
            f"  {bname:<26} ({ng:2d} gal, {len(sub):4d} pts) | "
            f"RMSE [km/s]: MOND={rmse_m:5.2f} | VSV-simp={rmse_s:5.2f} | VSV-n2={rmse_c:5.2f} | NFW(350p)={rmse_n:5.2f}"
        )

    print("\n=== 4. BLIND OUT-OF-SAMPLE CROSS-VALIDATION (MASSIVE <-> DWARFS) ===")
    df_mass = df[df["Vmax_gal"] >= 160]
    df_dwarf = df[df["Vmax_gal"] < 80]

    gs_from_mass = fit_scalar_model(df_mass, v_vsv_cassini_safe)
    vc_blind_dwarf, _ = v_vsv_cassini_safe(df_dwarf["R_kpc"].values, df_dwarf["g_bar"].values, gs_from_mass)
    rmse_m2d = np.sqrt(np.mean((df_dwarf["Vobs"].values - vc_blind_dwarf) ** 2))

    gs_from_dwarf = fit_scalar_model(df_dwarf, v_vsv_cassini_safe)
    vc_blind_mass, _ = v_vsv_cassini_safe(df_mass["R_kpc"].values, df_mass["g_bar"].values, gs_from_dwarf)
    rmse_d2m = np.sqrt(np.mean((df_mass["Vobs"].values - vc_blind_mass) ** 2))

    print(f"  Train Massive -> Test Dwarfs : g_sat={gs_from_mass:.3e} -> Dwarf RMSE = {rmse_m2d:.2f} km/s (vs in-sample)")
    print(f"  Train Dwarfs  -> Test Massive: g_sat={gs_from_dwarf:.3e} -> Massive RMSE = {rmse_d2m:.2f} km/s (vs in-sample)")


if __name__ == "__main__":
    main()
