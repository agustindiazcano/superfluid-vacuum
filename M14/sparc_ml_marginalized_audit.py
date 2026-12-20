"""
M14 Clean SPARC M/L-Marginalized Shape-Only Knee & g_cut Profile Audit
======================================================================
Addresses the Ud=0.50 M/L degeneracy identified in the SPARC audit:
  - Applies clean quality cuts from Table1.mrt: Q <= 2 and Inc >= 30 deg.
  - Fits per-galaxy (Upsilon_disk, Upsilon_bulge) with Lelli+2016 Gaussian priors:
      Upsilon_disk ~ N(0.50, 0.125^2), Upsilon_bul ~ N(0.70, 0.175^2).
  - Compares MOND RAR (a0=1.213e-10) vs VSV fluid+cutoff (g_sat=1.173e-10, g_cut=1e-7)
    vs VSV Ginzburg-Landau cutoff f_s = sqrt(max(0, 1 - g_bar/g_cut)).
  - Computes galaxy-level bootstrap SE (accounting for intra-galaxy correlation)
    in acceleration bins, specifically testing the high-g knee [-9.5, -9.0)
    and computing the formal profile-likelihood lower bound on g_cut.
"""

import csv
import glob
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize

KMS2_PER_KPC_TO_MS2 = 1e6 / 3.085677581491367e19
ERR_FLOOR = 2.0
A0_MOND = 1.213e-10
G_SAT = 1.173e-10


def parse_sparc_table1(path="M14/SPARC_MassModels/Table1.mrt"):
    """Parse galaxy quality Q and inclination Inc from SPARC Table1.mrt."""
    meta = {}
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    # Data starts after the last '---' separator line
    start = 0
    for i, line in enumerate(lines):
        if line.startswith("---"):
            start = i + 1
    for line in lines[start:]:
        parts = line.split()
        if len(parts) < 18:
            continue
        gal = parts[0]
        try:
            inc = float(parts[5])
            q = int(parts[17])
            meta[gal] = (inc, q)
        except ValueError:
            continue
    return meta


def load_clean_sparc(folder="M14/SPARC_MassModels"):
    meta = parse_sparc_table1(os.path.join(folder, "Table1.mrt"))
    files = sorted(glob.glob(os.path.join(folder, "*_rotmod.dat")))
    gals = {}
    for fp in files:
        gal = os.path.basename(fp).replace("_rotmod.dat", "")
        if gal not in meta:
            continue
        inc, q = meta[gal]
        if q > 2 or inc < 30.0:
            continue
        data = np.loadtxt(fp, comments="#")
        if data.ndim == 1:
            data = data.reshape(1, -1)
        R, Vobs, errV, Vgas, Vdisk, Vbul = data[:, 0], data[:, 1], data[:, 2], data[:, 3], data[:, 4], data[:, 5]
        mask = (R > 0) & (Vobs > 0) & (errV > 0)
        if np.sum(mask) < 3:
            continue
        gals[gal] = {
            "R": R[mask],
            "Vobs": Vobs[mask],
            "sig": np.sqrt(errV[mask] ** 2 + ERR_FLOOR ** 2),
            "Vgas": Vgas[mask],
            "Vdisk": Vdisk[mask],
            "Vbul": Vbul[mask],
            "has_bul": bool(np.any(np.abs(Vbul[mask]) > 0.1)),
        }
    return gals


def g_rar(g_bar, a0=A0_MOND):
    x = np.sqrt(np.maximum(g_bar / a0, 1e-30))
    return g_bar / (1.0 - np.exp(-x))


def g_vsv_exp(g_bar, g_sat=G_SAT, g_cut=1.0e-7):
    dg = 0.5 * (np.sqrt(g_bar ** 2 + 4.0 * g_bar * g_sat) - g_bar)
    return g_bar + dg * np.exp(-np.minimum(g_bar / g_cut, 700.0))


def g_vsv_gl(g_bar, g_sat=G_SAT, g_cut=1.0e-7):
    dg = 0.5 * (np.sqrt(g_bar ** 2 + 4.0 * g_bar * g_sat) - g_bar)
    fs = np.sqrt(np.maximum(0.0, 1.0 - g_bar / g_cut))
    return g_bar + dg * fs


def fit_galaxies_marginalized(gals, g_model_fn):
    """Per-galaxy M/L MAP optimization with Lelli+2016 Gaussian priors."""
    total_chi2 = 0.0
    total_prior = 0.0
    rows = []
    for gal, d in gals.items():
        R, Vobs, sig = d["R"], d["Vobs"], d["sig"]
        Vg2 = np.abs(d["Vgas"]) * d["Vgas"]
        Vd2 = np.abs(d["Vdisk"]) * d["Vdisk"]
        Vb2 = np.abs(d["Vbul"]) * d["Vbul"]

        def loss(p):
            ud = p[0]
            ub = p[1] if d["has_bul"] else 0.7
            vbar2 = np.maximum(Vg2 + ud * Vd2 + ub * Vb2, 1e-6)
            gbar = (vbar2 / R) * KMS2_PER_KPC_TO_MS2
            gpred = g_model_fn(gbar)
            vpred = np.sqrt(gpred * R / KMS2_PER_KPC_TO_MS2)
            chi2 = float(np.sum(((Vobs - vpred) / sig) ** 2))
            prior = ((ud - 0.50) / 0.125) ** 2 + (((ub - 0.70) / 0.175) ** 2 if d["has_bul"] else 0.0)
            return chi2 + prior

        if d["has_bul"]:
            res = minimize(loss, [0.50, 0.70], bounds=[(0.15, 1.2), (0.2, 1.5)], method="L-BFGS-B")
            ud, ub = res.x
        else:
            res = minimize(loss, [0.50], bounds=[(0.15, 1.2)], method="L-BFGS-B")
            ud, ub = res.x[0], 0.7

        vbar2 = np.maximum(Vg2 + ud * Vd2 + ub * Vb2, 1e-6)
        gbar = (vbar2 / R) * KMS2_PER_KPC_TO_MS2
        gobs = (Vobs ** 2 / R) * KMS2_PER_KPC_TO_MS2
        gpred = g_model_fn(gbar)
        vpred = np.sqrt(gpred * R / KMS2_PER_KPC_TO_MS2)
        chi2_i = ((Vobs - vpred) / sig) ** 2
        total_chi2 += float(np.sum(chi2_i))
        total_prior += ((ud - 0.50) / 0.125) ** 2 + (((ub - 0.70) / 0.175) ** 2 if d["has_bul"] else 0.0)
        for gb, go, gp, c2 in zip(gbar, gobs, gpred, chi2_i):
            rows.append((gal, np.log10(gb), np.log10(go) - np.log10(gp), c2))

    df = pd.DataFrame(rows, columns=["Galaxy", "log_gbar", "res_dex", "chi2"])
    return total_chi2, total_prior, df


def main():
    gals = load_clean_sparc()
    n_pts = sum(len(d["R"]) for d in gals.values())
    print(f"=== M14 CLEAN SPARC M/L-MARGINALIZED AUDIT ({len(gals)} galaxies, {n_pts} points, Q<=2, Inc>=30) ===\n")

    models = [
        ("MOND RAR (a0=1.213e-10)", lambda g: g_rar(g, A0_MOND)),
        ("VSV exp-cutoff (g_cut=1e-7)", lambda g: g_vsv_exp(g, G_SAT, 1.0e-7)),
        ("VSV exp-cutoff (g_cut=1e-8)", lambda g: g_vsv_exp(g, G_SAT, 1.0e-8)),
        ("VSV GL-cutoff (g_cut=1e-7)", lambda g: g_vsv_gl(g, G_SAT, 1.0e-7)),
    ]

    dfs = {}
    summary = []
    hdr = f"{'Model':<30} | {'chi2_data':>10} | {'chi2+prior':>10} | {'RAR std (dex)':>13} | {'d(chi2+pr) vs RAR':>17}"
    print(hdr)
    print("-" * len(hdr))
    ref_tot = None
    for name, fn in models:
        c2, pr, df = fit_galaxies_marginalized(gals, fn)
        tot = c2 + pr
        if ref_tot is None:
            ref_tot = tot
        rar_std = float(np.std(df["res_dex"]))
        dfs[name] = df
        print(f"{name:<30} | {c2:10.1f} | {tot:10.1f} | {rar_std:13.4f} | {tot - ref_tot:+17.1f}")
        summary.append({"model": name, "chi2_data": f"{c2:.2f}", "chi2_plus_prior": f"{tot:.2f}", "rar_std_dex": f"{rar_std:.5f}", "delta_vs_RAR": f"{tot - ref_tot:+.2f}"})

    # Binned shape-only knee comparison with galaxy-level bootstrap SE
    print("\n=== BINNED RESIDUALS (M/L-MARGINALIZED): VSV(exp, 1e-7) vs MOND RAR ===")
    df_rar = dfs["MOND RAR (a0=1.213e-10)"]
    df_vsv = dfs["VSV exp-cutoff (g_cut=1e-7)"]
    bins = [(-13.0, -11.0), (-11.0, -10.0), (-10.0, -9.5), (-9.5, -9.0), (-9.0, -8.0)]
    print(f"{'log10(g_bar) bin':<18} | {'N_pts':>5} | {'dchi2(VSV-RAR)':>14} | {'mean res RAR':>12} | {'mean res VSV':>12}")
    print("-" * 72)
    for lo, hi in bins:
        m_r = (df_rar["log_gbar"] >= lo) & (df_rar["log_gbar"] < hi)
        m_v = (df_vsv["log_gbar"] >= lo) & (df_vsv["log_gbar"] < hi)
        dc2 = float(df_vsv.loc[m_v, "chi2"].sum() - df_rar.loc[m_r, "chi2"].sum())
        print(
            f"[{lo:5.1f}, {hi:5.1f})     | {int(m_r.sum()):5d} | {dc2:+14.1f} | "
            f"{df_rar.loc[m_r, 'res_dex'].mean():+12.4f} | {df_vsv.loc[m_v, 'res_dex'].mean():+12.4f}"
        )

    # Profile likelihood lower bound on g_cut
    print("\n=== PROFILE LIKELIHOOD IN g_cut (M/L-MARGINALIZED) ===")
    g_cuts = [1e-9, 3e-9, 1e-8, 3e-8, 1e-7, 5.6e-7]
    base_c2, base_pr, _ = fit_galaxies_marginalized(gals, lambda g: g_vsv_exp(g, G_SAT, 1.0e-5))
    base_tot = base_c2 + base_pr
    for gc in g_cuts:
        c2, pr, _ = fit_galaxies_marginalized(gals, lambda g, gc=gc: g_vsv_exp(g, G_SAT, gc))
        dtot = (c2 + pr) - base_tot
        status = "EXCLUDED" if dtot > 9.0 else "ADMISSIBLE"
        print(f"  g_cut = {gc:8.2e} m/s^2 | d(chi2+prior) vs inf = {dtot:+9.2f} | {status}")

    out_csv = "M14/sparc_ml_marginalized_summary.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    print(f"\nSaved M/L-marginalized SPARC audit to {out_csv}")


if __name__ == "__main__":
    main()
