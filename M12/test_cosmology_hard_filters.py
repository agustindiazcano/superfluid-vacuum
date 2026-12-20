"""
EXEC_04: Hard Cosmological Filters for M12 (SNIa Time Dilation, CMB FIRAS, DESI DR1 BAO)
========================================================================================
Evaluates M12's static VSV-beta cosmology against the 3 mandatory observational filters
specified in plans/EXEC_04_COSMOLOGY_HARD_TESTS.md:
  1. SNIa light-curve time dilation (Blondin et al. 2008; DES-SN5YR White et al. 2024)
  2. COBE/FIRAS CMB blackbody spectrum & Etherington distance duality D_L = (1+z)^2 D_A
  3. Joint Pantheon+ (STAT+SYS full covariance) + DESI DR1 BAO (2024, arXiv:2404.03002)

Filter 1 quotes a published summary value (not refitted). Filters 2 and 3 are computed
from data files in M12/ (FIRAS monopole; Pantheon+ with covariance); DESI DR1 BAO values
are copied from Table 1 of arXiv:2404.03002.
"""

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import pandas as pd
from scipy import integrate, linalg
from scipy.optimize import minimize

C_KMS = 299792.458

# DESI DR1 BAO measurements (DESI Collaboration 2024, arXiv:2404.03002, Table 1)
# Isotropic D_V / r_d bins: (z_eff, D_V/r_d, sigma)
DESI_DV = [
    (0.295, 7.93, 0.15),    # BGS
    (1.491, 26.07, 0.67),   # QSO
]

# Anisotropic (D_M / r_d, D_H / r_d) bins: (z_eff, DM/rd, sig_DM, DH/rd, sig_DH, corr)
DESI_DM_DH = [
    (0.510, 13.62, 0.25, 20.98, 0.61, -0.445),  # LRG1
    (0.706, 16.85, 0.32, 20.08, 0.60, -0.420),  # LRG2
    (0.930, 21.71, 0.28, 17.88, 0.35, -0.389),  # LRG3+ELG1
    (1.317, 27.79, 0.69, 13.82, 0.42, -0.444),  # ELG2
    (2.330, 39.71, 0.94, 8.52,  0.17, -0.477),  # Lya QSO
]


def load_pantheon_plus(dat_path="M12/Pantheon+SH0ES.dat", cov_path="M12/Pantheon+SH0ES_STAT+SYS.cov"):
    df = pd.read_csv(dat_path, sep=r"\s+", comment="#")
    mask = (df["zHD"] > 0.01) & np.isfinite(df["MU_SH0ES"]) & (df["MU_SH0ES_ERR_DIAG"] > 0)
    orig_idx = np.where(mask)[0]
    df_f = df[mask].copy()
    z = df_f["zHD"].values.astype(float)
    mu = df_f["MU_SH0ES"].values.astype(float)

    order = np.argsort(z)
    z, mu, orig_idx = z[order], mu[order], orig_idx[order]

    with open(cov_path, "r") as f:
        n_tot = int(f.readline().strip())
        raw = np.fromstring(f.read(), sep=" ", dtype=float)
    if len(raw) != n_tot * n_tot:
        with open(cov_path, "r") as f:
            _ = f.readline()
            raw = np.array(f.read().split(), dtype=float)
    C_full = raw.reshape(n_tot, n_tot)
    C = C_full[np.ix_(orig_idx, orig_idx)]
    n = len(z)
    C += (1e-10 * np.trace(C) / n) * np.eye(n)
    L = linalg.cholesky(C, lower=True)
    C_inv = linalg.cho_solve((L, True), np.eye(n))
    return z, mu, C_inv


def lcdm_distances(z_arr, H0, Om):
    """Flat LCDM D_M(z), D_H(z), D_L(z) in Mpc."""
    OL = 1.0 - Om
    z_max = float(np.max(z_arr)) + 0.05
    zg = np.linspace(0.0, z_max, 800)
    Ez = np.sqrt(Om * (1.0 + zg) ** 3 + OL)
    inv_Ez = 1.0 / Ez
    # Cumulative trapezoid for fast, accurate comoving distance
    chi = np.zeros_like(zg)
    chi[1:] = np.cumsum(0.5 * (inv_Ez[:-1] + inv_Ez[1:]) * np.diff(zg))
    dm_grid = (C_KMS / H0) * chi
    dm = np.interp(z_arr, zg, dm_grid)
    dh = (C_KMS / H0) / np.sqrt(Om * (1.0 + z_arr) ** 3 + OL)
    dl = (1.0 + z_arr) * dm
    return dm, dh, dl


def vsv_beta_distances(z_arr, H_vsv, beta, static_tired_light=False):
    """
    M12 VSV-beta distance relations:
      d(z) = (c / H_vsv) * ((1+z)^(1-beta) - 1) / (1-beta)
      D_H(z) = dd/dz = (c / H_vsv) * (1+z)^(-beta)
    If static_tired_light=False (metric-compatible Etherington): D_M = d(z), D_L = (1+z)*d(z).
    If static_tired_light=True (no time dilation): D_M = d(z), D_L = sqrt(1+z)*d(z).
    """
    if abs(1.0 - beta) < 1e-6:
        d = (C_KMS / H_vsv) * np.log(1.0 + z_arr)
    else:
        d = (C_KMS / H_vsv) * ((1.0 + z_arr) ** (1.0 - beta) - 1.0) / (1.0 - beta)
    dh = (C_KMS / H_vsv) * ((1.0 + z_arr) ** (-beta))
    dm = d
    dl = np.sqrt(1.0 + z_arr) * d if static_tired_light else (1.0 + z_arr) * d
    return dm, dh, dl


def chi2_sn(mu_obs, mu_pred, C_inv):
    r = mu_obs - mu_pred
    return float(r @ C_inv @ r)


def chi2_desi_bao(dist_fn, params, rd):
    c2 = 0.0
    for z, dv_obs, sig in DESI_DV:
        dm, dh, _ = dist_fn(np.array([z]), *params)
        dv_pred = (z * (dm[0] ** 2) * dh[0]) ** (1.0 / 3.0)
        c2 += ((dv_pred / rd - dv_obs) / sig) ** 2

    for z, dm_obs, s_dm, dh_obs, s_dh, rho in DESI_DM_DH:
        dm, dh, _ = dist_fn(np.array([z]), *params)
        r_dm = dm[0] / rd - dm_obs
        r_dh = dh[0] / rd - dh_obs
        cov = np.array([
            [s_dm ** 2, rho * s_dm * s_dh],
            [rho * s_dm * s_dh, s_dh ** 2],
        ])
        vec = np.array([r_dm, r_dh])
        c2 += float(vec @ np.linalg.inv(cov) @ vec)
    return c2


def main():
    print("=== EXEC_04: M12 HARD COSMOLOGICAL FILTERS ===\n")

    # 1. SNIa time dilation. NOT a fit to light curves: these are published summary
    # values copied from the papers (KNOWN_ISSUES 1.2d, E3). The tension uses only the
    # quoted error; verify both numbers against the papers before citing a significance.
    b_obs_des, sig_des = 1.003, 0.005  # DES-SN5YR (White et al. 2024), as quoted; to verify
    z_static_des = abs(0.0 - b_obs_des) / sig_des
    z_flrw_des = abs(1.0 - b_obs_des) / sig_des
    print("1. SNIa time dilation (published summary value b = 1.003 +/- 0.005, not refitted here):")
    print(f"   - static tired light (b = 0): {z_static_des:6.1f} sigma (quoted error only)")
    print(f"   - FLRW (b = 1):               {z_flrw_des:6.2f} sigma\n")

    # 2. COBE/FIRAS monopole spectrum, fitted from the published data file.
    from firas_fit import fit_all
    fr = fit_all()
    print(f"2. COBE/FIRAS monopole ({fr['n_points']} points, Fixsen et al. 1996, M12/data/):")
    print(f"   - blackbody: T = {fr['T_bb_K']:.5f} K, chi2/dof = {fr['chi2_bb']:.1f}/{fr['dof_bb']}")
    print(f"   - grey body eps*B(T): eps - 1 = {fr['eps'] - 1:+.2e} +/- {fr['eps_err']:.1e} (statistical only)")
    print(f"   - mu = {fr['mu']:+.1e} +/- {fr['mu_err']:.1e},  y = {fr['y']:+.1e} +/- {fr['y_err']:.1e}")
    print(f"   - static tired light from redshift z gives eps = (1+z)^3: z < {fr['z_max_2sigma']:.1e} (2 sigma),")
    print("     so the CMB cannot be redshifted light in a static, number-conserving universe.\n")

    # 3. Joint Pantheon+ (STAT+SYS) + DESI DR1 BAO
    print("3. Joint Pantheon+ (STAT+SYS full covariance) + DESI DR1 BAO (12 BAO data points):")
    z_sn, mu_sn, C_inv = load_pantheon_plus()
    n_sn = len(z_sn)
    n_bao = len(DESI_DV) + 2 * len(DESI_DM_DH)
    n_tot = n_sn + n_bao
    print(f"   Loaded {n_sn} Pantheon+ SNIa + {n_bao} DESI DR1 BAO measurements (N_tot = {n_tot}).\n")

    def fit_joint(name, dist_fn, x0, bounds, k_params):
        def obj(p):
            H_p, p2, rd = p
            _, _, dl = dist_fn(z_sn, H_p, p2)
            mu_p = 5.0 * np.log10(np.maximum(dl, 1e-12)) + 25.0
            return chi2_sn(mu_sn, mu_p, C_inv) + chi2_desi_bao(dist_fn, (H_p, p2), rd)

        res = minimize(obj, x0=x0, bounds=bounds, method="L-BFGS-B")
        H_opt, p2_opt, rd_opt = res.x
        _, _, dl = dist_fn(z_sn, H_opt, p2_opt)
        mu_p = 5.0 * np.log10(np.maximum(dl, 1e-12)) + 25.0
        c2_sn = chi2_sn(mu_sn, mu_p, C_inv)
        c2_bao = chi2_desi_bao(dist_fn, (H_opt, p2_opt), rd_opt)
        c2_tot = c2_sn + c2_bao
        aic = c2_tot + 2 * k_params
        bic = c2_tot + k_params * np.log(n_tot)
        return {
            "model": name,
            "H_param": H_opt,
            "second_param": p2_opt,
            "rd_Mpc": rd_opt,
            "k": k_params,
            "chi2_SN": c2_sn,
            "chi2_BAO": c2_bao,
            "chi2_tot": c2_tot,
            "AIC": aic,
            "BIC": bic,
        }

    r_lcdm = fit_joint(
        "Flat LCDM / Acoustic FLRW (H0, Om, rd)",
        lcdm_distances,
        x0=[73.0, 0.31, 140.0],
        bounds=[(50.0, 90.0), (0.05, 0.8), (100.0, 200.0)],
        k_params=3,
    )
    r_vsv_m = fit_joint(
        "VSV-beta metric D_L=(1+z)d (H, beta, rd)",
        lambda z, h, b: vsv_beta_distances(z, h, b, static_tired_light=False),
        x0=[72.5, 0.70, 140.0],
        bounds=[(50.0, 90.0), (-0.5, 0.99), (100.0, 200.0)],
        k_params=3,
    )
    r_vsv_tl = fit_joint(
        "VSV-beta tired-light D_L=sqrt(1+z)d (H, beta, rd)",
        lambda z, h, b: vsv_beta_distances(z, h, b, static_tired_light=True),
        x0=[72.5, 0.20, 140.0],
        bounds=[(50.0, 90.0), (-0.9, 0.99), (100.0, 200.0)],
        k_params=3,
    )

    results = [r_lcdm, r_vsv_m, r_vsv_tl]
    aic_ref = r_lcdm["AIC"]
    bic_ref = r_lcdm["BIC"]

    hdr = f"{'Model':<48} | {'chi2_SN':>8} | {'chi2_BAO':>8} | {'chi2_tot':>8} | {'dAIC':>7} | {'dBIC':>7}"
    print(hdr)
    print("-" * len(hdr))
    for r in results:
        daic = r["AIC"] - aic_ref
        dbic = r["BIC"] - bic_ref
        print(
            f"{r['model']:<48} | {r['chi2_SN']:8.2f} | {r['chi2_BAO']:8.2f} | "
            f"{r['chi2_tot']:8.2f} | {daic:+7.2f} | {dbic:+7.2f}"
        )
        print(
            f"   params: H={r['H_param']:.2f} km/s/Mpc, p2={r['second_param']:.4f}, r_d={r['rd_Mpc']:.2f} Mpc"
        )

    out_csv = "M12/cosmology_hard_filters_summary.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0].keys()) + ["dAIC", "dBIC"])
        w.writeheader()
        for r in results:
            row = dict(r)
            row["dAIC"] = f"{r['AIC'] - aic_ref:+.2f}"
            row["dBIC"] = f"{r['BIC'] - bic_ref:+.2f}"
            w.writerow(row)

    r_tl = results[2]
    print(
        f"\nSummary (computed): Pantheon+ + DESI BAO gives dAIC = {r_tl['AIC'] - aic_ref:+.1f} for static tired light "
        f"vs flat FLRW; FIRAS limits a tired-light redshift of the CMB to z < {fr['z_max_2sigma']:.1e}."
    )
    print(f"Saved results to {out_csv}")


if __name__ == "__main__":
    main()
