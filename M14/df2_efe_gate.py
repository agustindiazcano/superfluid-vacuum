"""
M14 Binary Architecture Gate: NGC 1052-DF2 & DF4 Ultra-Diffuse Galaxies (EFE Test)
==================================================================================
Monte Carlo Jeans/Wolf velocity-dispersion test on NGC 1052-DF2 and NGC 1052-DF4
comparing:
  1. GR / Baryons only (0p)
  2. Isolated VSV fluid+cutoff (No EFE, g_sat=1.173e-10, g_cut=1e-7 m/s^2)
  3. Isolated MOND RAR (No EFE, a0=1.213e-10 m/s^2)
  4. Scalar-EFE VSV fluid+cutoff (external field g_ext from host NGC 1052)
  5. Scalar-EFE MOND RAR

Tests the decisive architecture gate identified by Agent 2: isolated M14
without an External Field Effect (EFE) is falsified at >3 sigma by DF2/DF4.
"""

import csv
import numpy as np

G_SI = 6.67430e-11
MSUN_KG = 1.98847e30
KPC_M = 3.085677581491367e19

G_SAT = 1.173e-10
A0_MOND = 1.213e-10
G_CUT = 1.0e-7


def g_vsv_iso(g_bar):
    dg = 0.5 * (np.sqrt(g_bar ** 2 + 4.0 * g_bar * G_SAT) - g_bar)
    return g_bar + dg * np.exp(-np.minimum(g_bar / G_CUT, 700.0))


def g_rar_iso(g_bar):
    x = np.sqrt(np.maximum(g_bar / A0_MOND, 1e-30))
    return g_bar / (1.0 - np.exp(-x))


def g_scalar_efe(g_int, g_ext, iso_fn):
    """
    Standard 1D scalar EFE proxy (Famaey & McGaugh 2012 / Chae et al. 2020):
      g_tot = sqrt(g_int^2 + g_ext^2)
      nu_eff = iso_fn(g_tot) / g_tot
      g_eff = g_int * nu_eff
    """
    g_tot = np.sqrt(g_int ** 2 + g_ext ** 2)
    return g_int * (iso_fn(g_tot) / g_tot)


def run_udg_mc(name, m_half_msun, m_half_frac_err, r_e_kpc, r_e_err, g_ext_ms2, g_ext_dex_err, sig_obs, sig_err_hi, sig_err_lo, n_mc=50000):
    rng = np.random.default_rng(42)
    m_half = np.maximum(rng.normal(m_half_msun, m_half_msun * m_half_frac_err, n_mc), 0.2 * m_half_msun)
    r_e = np.maximum(rng.normal(r_e_kpc, r_e_err, n_mc), 0.3 * r_e_kpc)
    g_ext = g_ext_ms2 * (10.0 ** rng.normal(0.0, g_ext_dex_err, n_mc))

    # Wolf et al. (2010): M_1/2 = 4 * R_e * sigma_1D^2 / G -> g_bar(R_e) = G * M_1/2 / R_e^2, sigma_1D = sqrt(g_eff * R_e / 4)
    r_m = r_e * KPC_M
    g_bar = G_SI * (m_half * MSUN_KG) / (r_m ** 2)

    preds = {
        "GR / Baryons only": g_bar,
        "VSV isolated (No EFE)": g_vsv_iso(g_bar),
        "MOND RAR isolated (No EFE)": g_rar_iso(g_bar),
        "VSV + scalar EFE": g_scalar_efe(g_bar, g_ext, g_vsv_iso),
        "MOND RAR + scalar EFE": g_scalar_efe(g_bar, g_ext, g_rar_iso),
    }

    print(f"\n=== {name} (Observed sigma_1D = {sig_obs:.1f} +{sig_err_hi:.1f}/-{sig_err_lo:.1f} km/s) ===")
    print(f"{'Model':<28} | {'Pred sigma_1D (km/s)':>20} | {'Tension (sigma)':>15} | {'Verdict'}")
    print("-" * 80)

    rows = []
    for mname, geff in preds.items():
        sig_pred = np.sqrt(geff * r_m / 4.0) / 1000.0
        med = float(np.median(sig_pred))
        std_mod = float(np.std(sig_pred))
        obs_sig = sig_err_hi if med >= sig_obs else sig_err_lo
        tot_err = np.sqrt(obs_sig ** 2 + std_mod ** 2)
        tension = abs(med - sig_obs) / tot_err
        verdict = "FALSIFIED (>3 sigma)" if tension >= 3.0 else ("TENSION" if tension >= 2.0 else "PASS")
        print(f"{mname:<28} | {med:12.2f} +/- {std_mod:4.2f} | {tension:15.2f} | {verdict}")
        rows.append({
            "galaxy": name,
            "model": mname,
            "pred_sigma_kms": f"{med:.3f}",
            "model_err_kms": f"{std_mod:.3f}",
            "obs_sigma_kms": f"{sig_obs:.2f}",
            "tension_sigma": f"{tension:.2f}",
            "verdict": verdict,
        })
    return rows


def main():
    # NGC 1052-DF2 (van Dokkum+2018; Danieli+2019; Shen+2021 D=21.7 Mpc): M_1/2 ~ 1.0e8 Msun, R_e = 2.2 kpc, sigma = 8.5 +2.3/-3.1 km/s
    # Host NGC 1052 (M ~ 2e11 Msun at d_3D ~ 100 kpc -> g_ext ~ 3.0e-11 m/s^2)
    rows = []
    rows.extend(run_udg_mc(
        "NGC 1052-DF2",
        m_half_msun=1.0e8, m_half_frac_err=0.25,
        r_e_kpc=2.2, r_e_err=0.15,
        g_ext_ms2=3.0e-11, g_ext_dex_err=0.25,
        sig_obs=8.5, sig_err_hi=2.3, sig_err_lo=3.1,
    ))
    # NGC 1052-DF4 (van Dokkum+2019; Shen+2021): M_1/2 ~ 7.7e7 Msun, R_e = 1.6 kpc, sigma = 4.2 +4.4/-2.2 km/s
    rows.extend(run_udg_mc(
        "NGC 1052-DF4",
        m_half_msun=7.7e7, m_half_frac_err=0.25,
        r_e_kpc=1.6, r_e_err=0.15,
        g_ext_ms2=2.5e-11, g_ext_dex_err=0.25,
        sig_obs=4.2, sig_err_hi=4.4, sig_err_lo=2.2,
    ))

    out_csv = "M14/df2_df4_efe_gate_summary.csv"
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nSaved EFE gate summary to {out_csv}")


if __name__ == "__main__":
    main()
