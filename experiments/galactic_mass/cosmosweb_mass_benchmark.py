"""
Clean Photometric Galactic Mass Estimator Benchmark (COSMOSWeb, 0.5 < z <= 5.0)
================================================================================
Zero data leakage: strict 50/50 train/test split; target mass_med is NEVER used
inside the prediction formula at test time.

Compares on 50% holdout for 0.5 < z <= 5.0:
  1. Model A (1p): logF444 + C
  2. Model B (1p, LCDM D_L): logF444 + 2*log10(D_L_LCDM(z)) - log10(1+z) + C
  3. Model C (1p, VSV-beta D_L from M12): logF444 + 2*log10(D_L_VSV(z)) - log10(1+z) + C
  4. Model D (3p, LCDM D_L + JWST colors F277W-F444W, F150W-F277W)
  5. Model E (3p, VSV-beta D_L + JWST colors F277W-F444W, F150W-F277W)
  6. Model F (5p, unrestricted OLS baseline)

Large FITS catalogs (~6-9 GB) are NOT tracked in Git (*.fits in .gitignore).
"""

import csv
import os
import sys
import warnings
import numpy as np
from astropy.table import Table
from scipy import integrate

warnings.filterwarnings("ignore")

C_KMS = 299792.458


def dl_lcdm_grid(z_arr, H0=73.2, Om=0.330):
    """Fast interpolated LCDM luminosity distance (Mpc) using M12 Pantheon+ best-fit params."""
    OL = 1.0 - Om
    zg = np.linspace(0.0, float(np.max(z_arr)) + 0.05, 500)
    vals = np.array([
        (1.0 + zi) * (C_KMS / H0) * integrate.quad(lambda zp: 1.0 / np.sqrt(Om * (1.0 + zp) ** 3 + OL), 0.0, zi)[0]
        for zi in zg
    ])
    return np.interp(z_arr, zg, vals)


def dl_vsv_beta(z_arr, H=72.6, beta=0.710):
    """M12 Pantheon+ best-fit VSV-beta luminosity distance (Mpc)."""
    return (1.0 + z_arr) * (C_KMS / H) * ((1.0 + z_arr) ** (1.0 - beta) - 1.0) / (1.0 - beta)


def compute_metrics(log_m_pred, log_m_true):
    res = log_m_pred - log_m_true
    bias = float(np.mean(res))
    rmse = float(np.sqrt(np.mean(res ** 2)))
    mad = float(1.4826 * np.median(np.abs(res - np.median(res))))
    return bias, rmse, mad


def fit_ols(X_tr, y_tr, X_te):
    beta, _, _, _ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    return X_te @ beta, beta


def main():
    if len(sys.argv) < 2:
        print("Usage: python cosmosweb_mass_benchmark.py <path/to/COSMOSWeb_mastercatalog_v1.fits>")
        sys.exit(1)

    fits_path = sys.argv[1]
    if not os.path.isfile(fits_path):
        raise FileNotFoundError(f"FITS catalog not found: {fits_path}")

    phot = Table.read(fits_path, hdu=1, memmap=True)
    lp = Table.read(fits_path, hdu=2, memmap=True)

    f444 = np.array(phot["flux_auto_f444w"], dtype=float)
    f277 = np.array(phot["flux_auto_f277w"], dtype=float)
    f150 = np.array(phot["flux_auto_f150w"], dtype=float)
    z = np.array(lp["zfinal"], dtype=float)
    mass_log = np.array(lp["mass_med"], dtype=float)
    chi2 = np.array(lp["zchi2"], dtype=float)
    nbf = np.array(lp["nbfilt"], dtype=float)

    mask = (
        np.isfinite(f444) & np.isfinite(f277) & np.isfinite(f150)
        & np.isfinite(z) & np.isfinite(mass_log) & np.isfinite(chi2) & np.isfinite(nbf)
        & (f444 > 0) & (f277 > 0) & (f150 > 0)
        & (z > 0.5) & (z <= 5.0) & (mass_log > 7.0)
        & (chi2 < 50) & (nbf >= 5)
    )
    f444, f277, f150, z, mass_log = f444[mask], f277[mask], f150[mask], z[mask], mass_log[mask]
    print(f"Valid COSMOSWeb galaxies (0.5 < z <= 5.0, 3 JWST bands): {len(mass_log):,}")

    rng = np.random.default_rng(42)
    idx = rng.permutation(len(mass_log))
    mid = len(mass_log) // 2
    tr, te = idx[:mid], idx[mid:]

    logF444 = np.log10(f444)
    col_277_444 = np.log10(f277 / f444)
    col_150_277 = np.log10(f150 / f277)
    log1pz = np.log10(1.0 + z)

    dl_lc = dl_lcdm_grid(z)
    dl_vs = dl_vsv_beta(z)
    geom_lc = logF444 + 2.0 * np.log10(dl_lc) - log1pz
    geom_vs = logF444 + 2.0 * np.log10(dl_vs) - log1pz

    y_tr, y_te = mass_log[tr], mass_log[te]

    results = []

    def eval_and_store(name, k, pred_te):
        b, r, m = compute_metrics(pred_te, y_te)
        results.append((name, k, b, r, m))
        print(f"  {name:<42} | k={k} | Bias={b:+.4f} | RMSE={r:.4f} | MAD={m:.4f} dex")

    print("\nOut-of-sample holdout metrics (50% test set, 0.5 < z <= 5.0):")
    # 1-parameter models
    eval_and_store("A: logF444 + C", 1, logF444[te] + np.mean(y_tr - logF444[tr]))
    eval_and_store("B: LCDM D_L(z) physical (1p)", 1, geom_lc[te] + np.mean(y_tr - geom_lc[tr]))
    eval_and_store("C: VSV-beta D_L(z) physical (1p)", 1, geom_vs[te] + np.mean(y_tr - geom_vs[tr]))

    # 3-parameter physical + JWST colors (models stellar M/L without leakage)
    X_lc_tr = np.column_stack([np.ones(len(tr)), col_277_444[tr], col_150_277[tr]])
    X_lc_te = np.column_stack([np.ones(len(te)), col_277_444[te], col_150_277[te]])
    pred_d_off, _ = fit_ols(X_lc_tr, y_tr - geom_lc[tr], X_lc_te)
    eval_and_store("D: LCDM D_L(z) + JWST colors (3p)", 3, geom_lc[te] + pred_d_off)

    pred_e_off, _ = fit_ols(X_lc_tr, y_tr - geom_vs[tr], X_lc_te)
    eval_and_store("E: VSV-beta D_L(z) + JWST colors (3p)", 3, geom_vs[te] + pred_e_off)

    # 5-parameter unrestricted OLS
    X_ols_tr = np.column_stack([np.ones(len(tr)), logF444[tr], log1pz[tr], col_277_444[tr], col_150_277[tr]])
    X_ols_te = np.column_stack([np.ones(len(te)), logF444[te], log1pz[te], col_277_444[te], col_150_277[te]])
    pred_f, _ = fit_ols(X_ols_tr, y_tr, X_ols_te)
    eval_and_store("F: Unrestricted OLS (5p)", 5, pred_f)

    out_csv = os.path.join(os.path.dirname(__file__), "results_summary.csv")
    with open(out_csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "k_params", "bias_dex", "rmse_dex", "mad_dex", "n_test", "z_range"])
        for name, k, b, r, m in results:
            w.writerow([name, k, f"{b:.5f}", f"{r:.5f}", f"{m:.5f}", len(te), "0.5-5.0"])
    print(f"\nSaved summary CSV to {out_csv}")


if __name__ == "__main__":
    main()
