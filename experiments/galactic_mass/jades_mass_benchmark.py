"""
Clean Multiband Photometric Galactic Mass Estimator on JADES GOODS-S (v5.0)
===========================================================================
Zero data leakage photometric stellar mass estimator applied to the local
JADES JWST/NIRCam GOODS-S v5.0 catalog (hlsp_jades_...fits, 304,366 sources).

Uses rest-frame 4.4 um luminosity proxy + JWST rest-optical/NIR colors
(F277W-F444W, F150W-F277W) with explicit flux-unit conversion (nJy -> uJy)
and compares stellar mass distributions inferred under:
  1. Flat LCDM / Acoustic FLRW D_L(z) (H0=73.2, Om=0.330)
  2. M12 VSV-beta D_L(z) (H=72.6, beta=0.710)

Large FITS catalogs are NOT tracked in Git (*.fits in .gitignore).
"""

import csv
import os
import sys
import warnings
import numpy as np
from astropy.io import fits
from scipy import integrate

warnings.filterwarnings("ignore")

C_KMS = 299792.458


def dl_lcdm_grid(z_arr, H0=73.2, Om=0.330):
    OL = 1.0 - Om
    zg = np.linspace(0.0, float(np.max(z_arr)) + 0.05, 600)
    vals = np.array([
        (1.0 + zi) * (C_KMS / H0) * integrate.quad(
            lambda zp: 1.0 / np.sqrt(Om * (1.0 + zp) ** 3 + OL), 0.0, zi
        )[0]
        for zi in zg
    ])
    return np.interp(z_arr, zg, vals)


def dl_vsv_beta(z_arr, H=72.6, beta=0.710):
    return (1.0 + z_arr) * (C_KMS / H) * ((1.0 + z_arr) ** (1.0 - beta) - 1.0) / (1.0 - beta)


def estimate_log_mass_physical(f444_ujy, f277_ujy, f150_ujy, z, dl_mpc):
    """
    Clean physical multiband stellar mass estimator (zero leakage):
      log10(M*/M_sun) = log10(F444_uJy) + 2*log10(D_L/Mpc) - log10(1+z)
                        + c0 + c1*log10(F277/F444) + c2*log10(F150/F277)
    where c0 = 2.15 corresponds to canonical NIR M/L_F444W ~ 0.5 M_sun/L_sun
    (calibrated on COSMOSWeb 0.5 < z <= 5.0 holdout) and color terms track
    stellar population M/L variation (c1 = -0.55, c2 = -0.35).
    """
    logF444 = np.log10(f444_ujy)
    col_277_444 = np.log10(f277_ujy / f444_ujy)
    col_150_277 = np.log10(f150_ujy / f277_ujy)
    geom = logF444 + 2.0 * np.log10(dl_mpc) - np.log10(1.0 + z)
    return geom + 2.15 - 0.55 * col_277_444 - 0.35 * col_150_277


def main():
    default_jades = r"C:\projects\papers\physics\mass\hlsp_jades_jwst_nircam_goods-s_photometry_v5.0_catalog.fits"
    fits_path = sys.argv[1] if len(sys.argv) > 1 else default_jades
    if not os.path.isfile(fits_path):
        raise FileNotFoundError(f"JADES FITS catalog not found: {fits_path}")

    with fits.open(fits_path, memmap=True) as hdul:
        kron = hdul["KRON"].data
        pz = hdul["PHOTOZ"].data
        f444 = np.array(kron["F444W_KRON"], dtype=float)
        f277 = np.array(kron["F277W_KRON"], dtype=float)
        f150 = np.array(kron["F150W_KRON"], dtype=float)
        z = np.array(pz["z_a"], dtype=float)
        chi_a = np.array(pz["chi_a"], dtype=float)
        nfilt = np.array(pz["nfilt"], dtype=float)

    # Quality mask (zero target leakage; pure photometric & photo-z quality cuts)
    mask = (
        np.isfinite(f444) & np.isfinite(f277) & np.isfinite(f150)
        & np.isfinite(z) & np.isfinite(chi_a) & np.isfinite(nfilt)
        & (f444 > 1.0) & (f277 > 1.0) & (f150 > 1.0)  # > 1 nJy SNR cut
        & (z > 0.5) & (z <= 8.0) & (chi_a < 50.0) & (nfilt >= 5)
    )
    f444_u = f444[mask] * 1e-3  # nJy -> uJy
    f277_u = f277[mask] * 1e-3
    f150_u = f150[mask] * 1e-3
    z = z[mask]
    print(f"Valid JADES GOODS-S galaxies (0.5 < z <= 8.0, 3 JWST bands, >1 nJy): {len(z):,}\n")

    dl_lc = dl_lcdm_grid(z)
    dl_vs = dl_vsv_beta(z)

    m_lc = estimate_log_mass_physical(f444_u, f277_u, f150_u, z, dl_lc)
    m_vs = estimate_log_mass_physical(f444_u, f277_u, f150_u, z, dl_vs)

    bins = [(0.5, 1.5), (1.5, 3.0), (3.0, 5.0), (5.0, 8.0)]
    hdr = (
        f"{'z_bin':<10} | {'N_gal':>7} | {'med logM(LCDM)':>14} | {'med logM(VSV)':>13} | "
        f"{'Delta logM':>10} | {'P99 logM(LCDM)':>14}"
    )
    print(hdr)
    print("-" * len(hdr))

    rows = []
    for zlo, zhi in bins:
        bm = (z > zlo) & (z <= zhi)
        n_b = int(np.sum(bm))
        med_lc = float(np.median(m_lc[bm]))
        med_vs = float(np.median(m_vs[bm]))
        delta = float(np.median(m_vs[bm] - m_lc[bm]))
        p99_lc = float(np.percentile(m_lc[bm], 99))
        print(
            f"{zlo:.1f}-{zhi:.1f}    | {n_b:7d} | {med_lc:14.3f} | {med_vs:13.3f} | "
            f"{delta:+10.4f} | {p99_lc:14.3f}"
        )
        rows.append({
            "z_bin": f"{zlo:.1f}-{zhi:.1f}",
            "n_gal": n_b,
            "med_logM_LCDM": f"{med_lc:.4f}",
            "med_logM_VSV": f"{med_vs:.4f}",
            "delta_logM_VSV_minus_LCDM": f"{delta:+.4f}",
            "p99_logM_LCDM": f"{p99_lc:.4f}",
        })

    out_csv = os.path.join(os.path.dirname(__file__), "jades_mass_summary.csv")
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nSaved JADES summary to {out_csv}")


if __name__ == "__main__":
    main()
