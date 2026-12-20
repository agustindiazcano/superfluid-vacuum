"""
M14 galaxy-cluster benchmark against the published CLASH measurements
(Tian et al. 2020, ApJ 896, 70).

Provenance rule (KNOWN_ISSUES 1.2d): this script reads the data from a file in the
repository. It contains no measurements, prints no fixed verdict, and refuses to run
without the data file.

Expected input: M14/data/clash_tian2020.csv, one row per published measurement, with
columns
    cluster          CLASH cluster name
    r_kpc            radius (kpc)
    log10_gbar       log10 baryonic acceleration (m/s^2)
    log10_gobs       log10 total (lensing + X-ray) acceleration (m/s^2)
    err_log10_gobs   1-sigma uncertainty on log10_gobs (dex)
    source           table/figure of Tian et al. 2020 the row was taken from

Models, all with parameters fixed by SPARC (no per-cluster parameters):
  1. Newton (baryons only)
  2. MOND RAR (a0 = 1.213e-10 m/s^2)
  3. VSV fluid+cutoff (g_sat = 1.173e-10 m/s^2, g_cut = 1e-7 m/s^2)

Usage:
    python M14/cluster_benchmark_clash.py [path/to/clash_tian2020.csv]
"""

import csv
import os
import sys

import numpy as np

DEFAULT_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "clash_tian2020.csv")
REQUIRED = ["cluster", "r_kpc", "log10_gbar", "log10_gobs", "err_log10_gobs", "source"]

G_SAT_SPARC = 1.173e-10
A0_MOND_SPARC = 1.213e-10
G_CUT_SOLAR = 1.0e-7


def g_mond_rar(g_bar, a0):
    x = np.sqrt(np.maximum(g_bar / a0, 1e-30))
    return g_bar / (1.0 - np.exp(-x))


def g_vsv_fluid_cutoff(g_bar, g_sat, g_cut):
    dg = 0.5 * (np.sqrt(g_bar ** 2 + 4.0 * g_bar * g_sat) - g_bar)
    return g_bar + dg * np.exp(-np.minimum(g_bar / g_cut, 700.0))


def load_clash(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"CLASH data file not found: {path}\n"
            "Add the published Tian et al. 2020 measurements (see module docstring). "
            "This benchmark does not run on embedded values."
        )
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"{path} has no rows")
    missing = [c for c in REQUIRED if c not in rows[0]]
    if missing:
        raise ValueError(f"{path} is missing columns: {missing}")
    if any(not r["source"].strip() for r in rows):
        raise ValueError("every row needs a non-empty 'source' (table/figure of Tian et al. 2020)")
    return rows


def evaluate(rows):
    g_bar = 10.0 ** np.array([float(r["log10_gbar"]) for r in rows])
    log_gobs = np.array([float(r["log10_gobs"]) for r in rows])
    err = np.array([float(r["err_log10_gobs"]) for r in rows])
    models = {
        "Newton baryons (0p)": g_bar,
        "MOND RAR (SPARC a0)": g_mond_rar(g_bar, A0_MOND_SPARC),
        "VSV fluid+cutoff (SPARC g_sat, g_cut)": g_vsv_fluid_cutoff(g_bar, G_SAT_SPARC, G_CUT_SOLAR),
    }
    out = []
    for name, gp in models.items():
        res = log_gobs - np.log10(gp)
        out.append({
            "model": name,
            "n_points": len(rows),
            "n_clusters": len({r["cluster"] for r in rows}),
            "median_gobs_over_gpred": float(10 ** np.median(res)),
            "mean_resid_dex": float(np.mean(res)),
            "rms_dex": float(np.sqrt(np.mean(res ** 2))),
            "chi2": float(np.sum((res / err) ** 2)),
        })
    return out


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DATA
    rows = load_clash(path)
    results = evaluate(rows)
    print(f"=== M14 cluster benchmark: {results[0]['n_points']} points, {results[0]['n_clusters']} clusters ({path}) ===")
    hdr = f"{'Model':<40} | {'median gobs/gpred':>17} | {'mean resid (dex)':>16} | {'RMS (dex)':>9} | {'chi2':>9}"
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        print(f"{r['model']:<40} | {r['median_gobs_over_gpred']:17.3f} | {r['mean_resid_dex']:16.3f} | {r['rms_dex']:9.3f} | {r['chi2']:9.1f}")
    out_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clash_cluster_benchmark_summary.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        w.writeheader()
        w.writerows(results)
    print(f"Saved {out_csv}")


if __name__ == "__main__":
    main()
