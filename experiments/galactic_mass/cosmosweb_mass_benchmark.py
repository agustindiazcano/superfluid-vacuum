"""
Clean Photometric Galactic Mass Estimator Benchmark (COSMOSWeb / JADES FITS)
=============================================================================
Zero data leakage: strict 50/50 train/test split; target mass_med is NEVER used
inside the prediction formula at test time.

Large FITS catalogs (~6-9 GB) are NOT tracked in Git (*.fits is in .gitignore).
Pass the local path to COSMOSWeb_mastercatalog_v1.fits via CLI argument:
  python experiments/galactic_mass/cosmosweb_mass_benchmark.py /path/to/COSMOSWeb_mastercatalog_v1.fits
"""

import os
import sys
import warnings
import numpy as np
from astropy.table import Table

warnings.filterwarnings("ignore")


def compute_metrics(log_m_pred, log_m_true):
    res = log_m_pred - log_m_true
    bias = float(np.mean(res))
    rmse = float(np.sqrt(np.mean(res ** 2)))
    mad = float(1.4826 * np.median(np.abs(res - np.median(res))))
    return bias, rmse, mad


def main():
    if len(sys.argv) < 2:
        print("Usage: python cosmosweb_mass_benchmark.py <path/to/COSMOSWeb_mastercatalog_v1.fits>")
        sys.exit(1)

    fits_path = sys.argv[1]
    if not os.path.isfile(fits_path):
        raise FileNotFoundError(f"FITS catalog not found: {fits_path}")

    phot = Table.read(fits_path, hdu=1, memmap=True)
    lp = Table.read(fits_path, hdu=2, memmap=True)
    f_col = "flux_model_f444w" if "flux_model_f444w" in phot.colnames else "flux_auto_f444w"

    flux = np.array(phot[f_col], dtype=float)
    z = np.array(lp["zfinal"], dtype=float)
    mass_log = np.array(lp["mass_med"], dtype=float)
    chi2 = np.array(lp["zchi2"], dtype=float)
    nbf = np.array(lp["nbfilt"], dtype=float)

    mask = (
        np.isfinite(flux) & np.isfinite(z) & np.isfinite(mass_log)
        & np.isfinite(chi2) & np.isfinite(nbf)
        & (flux > 0) & (z > 0.5) & (mass_log > 7.0)
        & (chi2 < 50) & (nbf >= 5)
    )
    flux, z, mass_log = flux[mask], z[mask], mass_log[mask]
    print(f"Valid galaxies after quality cuts: {len(mass_log):,}")

    rng = np.random.default_rng(42)
    idx = rng.permutation(len(mass_log))
    mid = len(mass_log) // 2
    tr, te = idx[:mid], idx[mid:]

    logF_tr, log1pz_tr, y_tr = np.log10(flux[tr]), np.log10(1.0 + z[tr]), mass_log[tr]
    logF_te, log1pz_te, y_te = np.log10(flux[te]), np.log10(1.0 + z[te]), mass_log[te]

    # Model A: 1-parameter offset (logM = logF + C)
    c_a = float(np.mean(y_tr - logF_tr))
    m_a = compute_metrics(logF_te + c_a, y_te)

    # Model B: fixed-exponent (logM = logF + 1.5*log(1+z) + C)
    c_b = float(np.mean(y_tr - (logF_tr + 1.5 * log1pz_tr)))
    m_b = compute_metrics(logF_te + 1.5 * log1pz_te + c_b, y_te)

    # Model C: unrestricted linear baseline (logM = a0 + a1*logF + a2*log(1+z))
    X_tr = np.column_stack([np.ones(len(tr)), logF_tr, log1pz_tr])
    X_te = np.column_stack([np.ones(len(te)), logF_te, log1pz_te])
    beta, _, _, _ = np.linalg.lstsq(X_tr, y_tr, rcond=None)
    m_c = compute_metrics(X_te @ beta, y_te)

    print("\nOut-of-sample test metrics (50% holdout, dex):")
    print(f"  Model A (1p, logF + C)              : Bias={m_a[0]:+.4f} | RMSE={m_a[1]:.4f} | MAD={m_a[2]:.4f}")
    print(f"  Model B (1p, logF + 1.5*log(1+z)+C) : Bias={m_b[0]:+.4f} | RMSE={m_b[1]:.4f} | MAD={m_b[2]:.4f}")
    print(f"  Model C (3p, OLS baseline)          : Bias={m_c[0]:+.4f} | RMSE={m_c[1]:.4f} | MAD={m_c[2]:.4f}")
    print(f"  OLS coefficients: a0={beta[0]:.4f}, a1(logF)={beta[1]:.4f}, a2(log(1+z))={beta[2]:.4f}")


if __name__ == "__main__":
    main()
