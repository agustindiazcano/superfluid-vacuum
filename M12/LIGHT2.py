"""
M12 VSV — Pantheon+ Cosmological Fit v4
=========================================
Agustín Diaz-Cano (UTN) · Lucas B. Diaz-Cano

FIXES v3b → v4:
  BUG 1: list(x2).index(xp) → enumerate() [float precision ValueError]
  BUG 3: mu_vsv_beta beta scalar guard [float() cast]
  BUG 4: max(chi2r+aics) → nan-safe max con np.isfinite
  BUG 5: np.fromstring sep=' ' → split() [falla con newlines en algunos OS]
  BUG 6: lambda closure en integrate.quad → default args

ARCHIVOS NECESARIOS (misma carpeta):
  Pantheon+SH0ES.dat
  Pantheon+SH0ES_STAT+SYS.cov

DESCARGA:
  git clone https://github.com/PantheonPlusSH0ES/DataRelease.git
  Archivos en: DataRelease/Pantheon+_Data/4_DISTANCES_AND_COVARIANCES/

USO:
  pip install numpy scipy matplotlib pandas
  python M12_pantheon_fit_v4.py [ruta.dat] [ruta.cov]
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy.optimize import minimize, minimize_scalar, differential_evolution
from scipy import integrate, linalg
import os, sys, warnings
warnings.filterwarnings('ignore')

C_KMS = 299792.458

# ══════════════════════════════════════════════════════════════════════════════
# 1. DATOS
# ══════════════════════════════════════════════════════════════════════════════

def load_dat(filepath):
    import pandas as pd
    try:
        df = pd.read_csv(filepath, sep=r'\s+', comment='#')
    except Exception:
        df = pd.read_csv(filepath, comment='#')

    print(f"  Columnas: {list(df.columns[:8])} ...")

    possible_z   = ['zHD','z_HD','REDSHIFT_FINAL','zcmb','z']
    possible_mu  = ['MU_SH0ES','mu','MU','mb','MB']
    possible_err = ['MU_SH0ES_ERR_DIAG','muerr','MU_ERR','dmb','DMB']

    col_z = col_mu = col_err = None
    for c in possible_z:
        if c in df.columns: col_z = c; break
    for c in possible_mu:
        if c in df.columns: col_mu = c; break
    for c in possible_err:
        if c in df.columns: col_err = c; break

    if None in [col_z, col_mu, col_err]:
        raise ValueError(f"Columnas no encontradas. Disponibles: {list(df.columns)}")

    print(f"  Columnas: z='{col_z}', mu='{col_mu}', err='{col_err}' (err solo para plotting)")

    mask = (df[col_z] > 0.01) & np.isfinite(df[col_mu]) & np.isfinite(df[col_err]) & (df[col_err] > 0)
    df   = df[mask].copy()
    z    = df[col_z].values.astype(float)
    mu   = df[col_mu].values.astype(float)
    sig  = df[col_err].values.astype(float)
    idx  = np.argsort(z)

    # Guardar índices originales para recortar la covarianza
    orig_idx = np.where(mask)[0][idx]
    return z[idx], mu[idx], sig[idx], orig_idx


def load_cov(cov_path, orig_idx):
    """
    Lee Pantheon+SH0ES_STAT+SYS.cov
    Formato: primera línea = N_total, luego N_total*N_total valores.
    Recorta a los índices orig_idx (SNIa que pasaron el filtro z>0.01).
    Devuelve C_inv pre-invertida por Cholesky.
    """
    print(f"[COV]  Leyendo {cov_path} ...")
    with open(cov_path, 'r') as f:
        first = f.readline().strip()
        N_total = int(first)
        print(f"  N_total en .cov = {N_total}")
        # Usar split() para manejar separadores mixtos (' ', '\n', '\t')
        raw = f.read().split()
        data = np.array(raw, dtype=float)

    if len(data) != N_total * N_total:
        # Algunos archivos incluyen N en la primera línea y el resto en filas
        # intentar reshape flexible
        side = int(np.sqrt(len(data)))
        if side * side == len(data):
            N_total = side
        else:
            raise ValueError(f"No puedo hacer reshape: {len(data)} elementos, N={N_total}")

    C_full = data.reshape(N_total, N_total)
    print(f"  Matriz completa: {C_full.shape}")

    # Recortar a los índices filtrados
    n = len(orig_idx)
    if orig_idx.max() >= N_total:
        print(f"  [WARN] índice máximo {orig_idx.max()} >= N_total {N_total}.")
        print(f"         Usando submatriz 0:n directamente.")
        C = C_full[:n, :n]
    else:
        C = C_full[np.ix_(orig_idx, orig_idx)]

    print(f"  Submatriz recortada: {C.shape}")

    # Regularización mínima
    eps = 1e-10 * np.trace(C) / n
    C  += eps * np.eye(n)

    # Inversión por Cholesky
    try:
        L     = linalg.cholesky(C, lower=True)
        C_inv = linalg.cho_solve((L, True), np.eye(n))
        print(f"  Cholesky OK. C_inv shape: {C_inv.shape}")
        return C_inv, True
    except linalg.LinAlgError as e:
        print(f"  [WARN] Cholesky falló ({e}). Usando pseudo-inversa.")
        C_inv = np.linalg.pinv(C)
        return C_inv, True


def load_data(dat_path='Pantheon+SH0ES.dat',
              cov_path='Pantheon+SH0ES_STAT+SYS.cov'):

    if not os.path.isfile(dat_path):
        raise FileNotFoundError(
            f"No encontré '{dat_path}'.\n"
            "Descargá desde:\n"
            "github.com/PantheonPlusSH0ES/DataRelease\n"
            "Pantheon+_Data/4_DISTANCES_AND_COVARIANCES/"
        )

    print(f"[DATA] Cargando: {dat_path}")
    z, mu_obs, sigma, orig_idx = load_dat(dat_path)
    n = len(z)
    print(f"[DATA] N = {n} SNIa | z: {z.min():.4f}–{z.max():.4f}")

    C_inv, has_cov = None, False
    if os.path.isfile(cov_path):
        C_inv, has_cov = load_cov(cov_path, orig_idx)
    else:
        print(f"[COV]  '{cov_path}' no encontrado — usando solo diagonal.")
        print(f"       ATENCIÓN: el README de Pantheon+ dice que la diagonal")
        print(f"       NO debe usarse para fitear parámetros cosmológicos.")

    return z, mu_obs, sigma, C_inv, has_cov


# ══════════════════════════════════════════════════════════════════════════════
# 2. CHI2
# ══════════════════════════════════════════════════════════════════════════════

def chi2_fn(residuals, sigma, C_inv, has_cov):
    if has_cov and C_inv is not None:
        return float(residuals @ C_inv @ residuals)
    return float(np.sum((residuals/sigma)**2))


# ══════════════════════════════════════════════════════════════════════════════
# 3. MODELOS
# ══════════════════════════════════════════════════════════════════════════════

def mu_vsv_pure(z, H):
    DL = (1+z)*(C_KMS/H)*np.log(1+z)
    return 5*np.log10(np.maximum(DL, 1e-10)) + 25


def mu_vsv_beta(z, H, beta):
    # Guard: beta must be scalar for the singularity check
    beta = float(beta)
    if abs(beta - 1.0) < 1e-6:
        DL = (1+z) * (C_KMS/H) * np.log(1+z)
    else:
        DL = (1+z) * (C_KMS/H) * ((1+z)**(1-beta) - 1) / (1-beta)
    return 5*np.log10(np.maximum(DL, 1e-10)) + 25


def DL_lcdm(z_arr, H0, Om):
    OL  = 1 - Om
    DH  = C_KMS / H0
    out = np.zeros_like(z_arr, dtype=float)
    for i, zi in enumerate(z_arr):
        # Pass Om and OL as default args to avoid closure capture issues
        I, _ = integrate.quad(
            lambda zp, _Om=Om, _OL=OL: 1/np.sqrt(_Om*(1+zp)**3 + _OL),
            0, zi
        )
        out[i] = (1+zi)*DH*I
    return out


def mu_lcdm(z, H0, Om):
    return 5*np.log10(DL_lcdm(z, H0, Om)) + 25


# ══════════════════════════════════════════════════════════════════════════════
# 4. FITTING
# ══════════════════════════════════════════════════════════════════════════════

def fit_vsv_pure(z, mu_obs, sigma, C_inv, has_cov):
    print("\n[FIT] VSV puro (1 param)...")
    def obj(H):
        if H <= 0: return 1e12
        return chi2_fn(mu_obs - mu_vsv_pure(z, H), sigma, C_inv, has_cov)
    res = minimize_scalar(obj, bounds=(40,150), method='bounded',
                          options={'xatol':0.001})
    H_b = res.x; c2 = res.fun
    dof = len(z)-1; aic = c2+2
    print(f"  H_VSV    = {H_b:.4f} km/s/Mpc")
    print(f"  chi2/dof = {c2/dof:.4f}  ({'covarianza completa' if has_cov else 'diagonal'})")
    print(f"  AIC      = {aic:.2f}")
    return H_b, c2, dof, aic


def fit_vsv_beta(z, mu_obs, sigma, C_inv, has_cov):
    print("\n[FIT] VSV-β (2 params)...")
    def obj(params):
        H, beta = params
        if H<=0 or beta<-3 or beta>5: return 1e12
        return chi2_fn(mu_obs - mu_vsv_beta(z, H, beta), sigma, C_inv, has_cov)
    res_de = differential_evolution(obj, [(50,120),(-2,3)], seed=42,
                                    maxiter=300, tol=0.005, workers=1, polish=True)
    H_b, beta_b = res_de.x; c2 = res_de.fun
    res_nm = minimize(obj, [H_b,beta_b], method='Nelder-Mead',
                      options={'xatol':0.001,'fatol':0.05,'maxiter':8000})
    if res_nm.fun < c2:
        H_b, beta_b = res_nm.x; c2 = res_nm.fun
    dof = len(z)-2; aic = c2+4
    print(f"  H_VSV    = {H_b:.4f} km/s/Mpc")
    print(f"  β        = {beta_b:.4f}")
    print(f"  chi2/dof = {c2/dof:.4f}  ({'covarianza completa' if has_cov else 'diagonal'})")
    print(f"  AIC      = {aic:.2f}")
    return H_b, beta_b, c2, dof, aic


def fit_lcdm(z, mu_obs, sigma, C_inv, has_cov):
    print("\n[FIT] ΛCDM (2 params, ~1–3 min)...")
    def obj(params):
        H0, Om = params
        if H0<40 or H0>120 or Om<0.05 or Om>0.95: return 1e12
        return chi2_fn(mu_obs - mu_lcdm(z, H0, Om), sigma, C_inv, has_cov)
    best_c2, bH0, bOm = 1e12, 73.0, 0.315
    for H0t in np.linspace(62,80,7):
        for Omt in np.linspace(0.25,0.42,7):
            c2 = obj([H0t,Omt])
            if c2 < best_c2:
                best_c2,bH0,bOm = c2,H0t,Omt
    res = minimize(obj, [bH0,bOm], method='Nelder-Mead',
                   options={'xatol':0.005,'fatol':0.5,'maxiter':8000})
    H0_b, Om_b = res.x; c2 = res.fun
    dof = len(z)-2; aic = c2+4
    print(f"  H0       = {H0_b:.4f} km/s/Mpc")
    print(f"  Omega_m  = {Om_b:.4f}")
    print(f"  chi2/dof = {c2/dof:.4f}  ({'covarianza completa' if has_cov else 'diagonal'})")
    print(f"  AIC      = {aic:.2f}")
    return H0_b, Om_b, c2, dof, aic


# ══════════════════════════════════════════════════════════════════════════════
# 5. FIGURA
# ══════════════════════════════════════════════════════════════════════════════

def make_figure(z, mu_obs, sigma, has_cov,
                H_pure, chi2_pure, dof_pure, aic_pure,
                H_beta, beta_b, chi2_beta, dof_beta, aic_beta,
                H0_lc, Om_lc, chi2_lc, dof_lc, aic_lc,
                outfile='M12_pantheon_fit_v4.png'):

    z_c = np.linspace(0.005, 2.4, 800)
    mu_pure_c = mu_vsv_pure(z_c, H_pure)
    mu_beta_c = mu_vsv_beta(z_c, H_beta, beta_b)
    mu_lc_c   = 5*np.log10(DL_lcdm(z_c, H0_lc, Om_lc))+25

    # Bineado ponderado
    bins = np.logspace(np.log10(0.011), np.log10(2.35), 38)
    bc, bmu, berr = [], [], []
    for i in range(len(bins)-1):
        mask = (z>=bins[i]) & (z<bins[i+1])
        if mask.sum() > 2:
            w = 1/sigma[mask]**2
            bc.append(np.median(z[mask]))
            bmu.append(np.average(mu_obs[mask], weights=w))
            berr.append(1/np.sqrt(w.sum()))
    bc, bmu, berr = np.array(bc), np.array(bmu), np.array(berr)

    DARK='#0f1117'; GRID='#1e2130'; TEXT='#c8c8d0'; MUTED='#6b7280'
    PURE='#94a3b8'; BETA='#3dd68c'; LCDC='#60a5fa'; DATAC='#f8fafc'

    fig = plt.figure(figsize=(14,10), facecolor=DARK)
    gs  = gridspec.GridSpec(3,2, figure=fig, hspace=0.06, wspace=0.32,
                            height_ratios=[3,1.2,2])
    ax_main = fig.add_subplot(gs[0,0])
    ax_res  = fig.add_subplot(gs[1,0], sharex=ax_main)
    ax_zoom = fig.add_subplot(gs[0,1])
    ax_bar  = fig.add_subplot(gs[2,:])

    for ax in [ax_main,ax_res,ax_zoom,ax_bar]:
        ax.set_facecolor(DARK)
        ax.tick_params(colors=MUTED, labelsize=9)
        for sp in ax.spines.values(): sp.set_color(GRID)

    # Hubble diagram
    ax_main.errorbar(bc, bmu, yerr=berr, fmt='o', color=DATAC,
                     ms=3.5, lw=0.8, capsize=2, alpha=0.9, zorder=2,
                     label='Pantheon+ REAL (binned, 1590 SNIa)')
    ax_main.plot(z_c, mu_pure_c, color=PURE, lw=1.4, ls=':',
                 label=f'VSV pure  $H={H_pure:.1f}$  [1p]', zorder=3)
    ax_main.plot(z_c, mu_beta_c, color=BETA, lw=2.2,
                 label=f'VSV-β  $H={H_beta:.1f}$, $\\beta={beta_b:.3f}$  [2p]', zorder=4)
    ax_main.plot(z_c, mu_lc_c,  color=LCDC, lw=1.6, ls='--',
                 label=f'$\\Lambda$CDM  $H_0={H0_lc:.1f}$, $\\Omega_m={Om_lc:.3f}$  [2p]', zorder=3)

    cov_lbl = 'Covarianza COMPLETA (STAT+SYS)' if has_cov else 'Solo diagonal — WARNING: no publicable'
    ax_main.text(0.98, 0.04, cov_lbl, transform=ax_main.transAxes,
                 ha='right', va='bottom', fontsize=7.5,
                 color='#3dd68c' if has_cov else '#ef4444', style='italic')

    ax_main.set_ylabel('Distance modulus $\\mu$', color=TEXT, fontsize=10)
    ax_main.set_xscale('log')
    ax_main.set_xlim(0.009,2.9); ax_main.set_ylim(33,47.5)
    ax_main.legend(fontsize=8, facecolor=GRID, edgecolor=GRID, labelcolor=TEXT, loc='upper left')
    ax_main.set_title('M12 VSV — Pantheon+ (STAT+SYS covariance)', color=TEXT, fontsize=11, pad=8)
    ax_main.grid(True, color=GRID, lw=0.5, alpha=0.6)
    plt.setp(ax_main.get_xticklabels(), visible=False)

    # Residuals
    res_pure = bmu - np.interp(bc, z_c, mu_pure_c)
    res_beta = bmu - np.interp(bc, z_c, mu_beta_c)
    res_lc   = bmu - np.interp(bc, z_c, mu_lc_c)
    ax_res.axhline(0, color=MUTED, lw=0.8)
    ax_res.errorbar(bc, res_pure, yerr=berr, fmt='o', color=PURE, ms=2.5, lw=0.6, capsize=1.5, alpha=0.7, label='VSV pure')
    ax_res.errorbar(bc, res_beta, yerr=berr, fmt='D', color=BETA, ms=3,   lw=0.7, capsize=2,   alpha=0.9, label='VSV-β')
    ax_res.errorbar(bc, res_lc,   yerr=berr, fmt='s', color=LCDC, ms=2.5, lw=0.6, capsize=1.5, alpha=0.5, label='ΛCDM')
    ax_res.set_xlabel('Redshift $z$', color=TEXT, fontsize=10)
    ax_res.set_ylabel('$\\Delta\\mu$', color=TEXT, fontsize=9)
    ax_res.set_ylim(-0.65,0.65)
    ax_res.legend(fontsize=7.5, facecolor=GRID, edgecolor=GRID, labelcolor=TEXT, ncol=3)
    ax_res.grid(True, color=GRID, lw=0.5, alpha=0.6)

    # Zoom
    hi = z_c > 0.5
    ax_zoom.errorbar(bc, bmu, yerr=berr, fmt='o', color=DATAC, ms=4, lw=0.9, capsize=2.5, alpha=0.9)
    ax_zoom.plot(z_c[hi], mu_pure_c[hi], color=PURE, lw=1.4, ls=':', label='VSV pure')
    ax_zoom.plot(z_c[hi], mu_beta_c[hi], color=BETA, lw=2.2,       label='VSV-β')
    ax_zoom.plot(z_c[hi], mu_lc_c[hi],  color=LCDC, lw=1.6, ls='--', label='ΛCDM')
    ax_zoom.set_xlim(0.45,2.45); ax_zoom.set_ylim(42.3,47.2)
    ax_zoom.set_xlabel('Redshift $z$', color=TEXT, fontsize=10)
    ax_zoom.set_ylabel('$\\mu$', color=TEXT, fontsize=10)
    ax_zoom.set_title('High-$z$ battleground', color=TEXT, fontsize=10, pad=8)
    ax_zoom.legend(fontsize=8.5, facecolor=GRID, edgecolor=GRID, labelcolor=TEXT)
    ax_zoom.grid(True, color=GRID, lw=0.5, alpha=0.6)

    # Bar chart
    chi2r = [chi2_pure/dof_pure, chi2_beta/dof_beta, chi2_lc/dof_lc]
    aics  = [aic_pure/100, aic_beta/100, aic_lc/100]
    grp   = ['VSV pure\n[1p]','VSV-β\n[2p]','ΛCDM\n[2p]']
    cols  = [PURE,BETA,LCDC]
    x1    = np.array([0,1.2,2.4]); x2 = x1+4.5; w=0.7

    bars1 = ax_bar.bar(x1, chi2r, width=w, color=cols, alpha=0.9, edgecolor='none')
    bars2 = ax_bar.bar(x2, aics,  width=w, color=cols, alpha=0.65, edgecolor='none')
    for bar,v in zip(list(bars1)+list(bars2), chi2r+aics):
        ax_bar.text(bar.get_x()+bar.get_width()/2, v+0.01,
                    f'{v:.3f}', ha='center', va='bottom', color=TEXT, fontsize=8.5)

    ax_bar.axhline(1.0, color='#f59e0b', lw=1.2, ls=':', alpha=0.8, label='$\\chi^2$/dof = 1')
    ax_bar.set_xticks(np.concatenate([x1,x2]))
    ax_bar.set_xticklabels([f'$\\chi^2$/dof\n{g}' for g in grp]+[f'AIC/100\n{g}' for g in grp],
                            color=TEXT, fontsize=8)
    ax_bar.set_ylabel('Value', color=TEXT, fontsize=9)
    ax_bar.set_title(f'Goodness of fit — {"covarianza COMPLETA STAT+SYS" if has_cov else "diagonal (incompleto)"}',
                     color=TEXT, fontsize=10, pad=6)
    ax_bar.set_ylim(0, max(v for v in chi2r+aics if np.isfinite(v))*1.22)
    ax_bar.legend(fontsize=8, facecolor=GRID, edgecolor=GRID, labelcolor=TEXT)
    ax_bar.grid(True, color=GRID, lw=0.4, alpha=0.5, axis='y')

    for idx, (xp, da, col) in enumerate(zip(x2[:2], [aic_pure-aic_lc, aic_beta-aic_lc], [PURE,BETA])):
        sign = '+' if da >= 0 else ''
        ax_bar.text(xp + w/2, aics[idx] + 0.05,
                    f'ΔAIC={sign}{da:.1f}', ha='center', fontsize=7.5, color=col)

    d_beta = aic_beta-aic_lc
    plt.suptitle(
        f'M12 VSV — Pantheon+ v4  '
        f'({"Covarianza COMPLETA STAT+SYS" if has_cov else "DIAGONAL — NOT FOR PUBLICATION"})\n'
        f'VSV-β: χ²/dof={chi2_beta/dof_beta:.4f}, AIC={aic_beta:.1f}  |  '
        f'ΛCDM: χ²/dof={chi2_lc/dof_lc:.4f}, AIC={aic_lc:.1f}  |  '
        f'ΔAIC={d_beta:.1f}',
        color=TEXT, fontsize=9.5, y=0.99
    )
    plt.savefig(outfile, dpi=150, bbox_inches='tight', facecolor=DARK)
    print(f"\n[OUT] Figura guardada: {outfile}")


# ══════════════════════════════════════════════════════════════════════════════
# 6. REPORTE
# ══════════════════════════════════════════════════════════════════════════════

def print_report(has_cov,
                 H_pure, chi2_pure, dof_pure, aic_pure,
                 H_beta, beta_b, chi2_beta, dof_beta, aic_beta,
                 H0_lc, Om_lc, chi2_lc, dof_lc, aic_lc):

    d_pure = aic_pure-aic_lc
    d_beta = aic_beta-aic_lc
    cov_str = 'COMPLETA STAT+SYS' if has_cov else 'DIAGONAL (WARNING: no publicable)'

    print("\n"+"═"*62)
    print(f"  M12 VSV v4 — REPORTE FINAL")
    print(f"  Covarianza: {cov_str}")
    print("═"*62)
    print(f"  {'Métrica':<26}{'VSV pure':>10}{'VSV-β':>10}{'ΛCDM':>10}")
    print(f"  {'─'*56}")
    print(f"  {'Params libres':<26}{'1':>10}{'2':>10}{'2':>10}")
    print(f"  {'H (km/s/Mpc)':<26}{H_pure:>10.3f}{H_beta:>10.3f}{H0_lc:>10.3f}")
    print(f"  {'β':<26}{'—':>10}{beta_b:>10.4f}{'—':>10}")
    print(f"  {'Ω_m':<26}{'—':>10}{'—':>10}{Om_lc:>10.4f}")
    print(f"  {'chi2':<26}{chi2_pure:>10.1f}{chi2_beta:>10.1f}{chi2_lc:>10.1f}")
    print(f"  {'chi2/dof':<26}{chi2_pure/dof_pure:>10.4f}{chi2_beta/dof_beta:>10.4f}{chi2_lc/dof_lc:>10.4f}")
    print(f"  {'AIC':<26}{aic_pure:>10.1f}{aic_beta:>10.1f}{aic_lc:>10.1f}")
    print(f"  {'ΔAIC vs ΛCDM':<26}{d_pure:>+10.1f}{d_beta:>+10.1f}{'ref':>10}")
    print("═"*62)

    print("\n  VEREDICTO:")
    if abs(d_beta) < 2:
        print(f"  ★ ΔAIC = {d_beta:.1f} — VSV-β INDISTINGUIBLE de ΛCDM. Publicable en journal.")
    elif abs(d_beta) < 10:
        print(f"  ✓ ΔAIC = {d_beta:.1f} — diferencia moderada. Publicable con discusión honesta.")
    else:
        print(f"  ! ΔAIC = {d_beta:.1f} — ΛCDM preferido. Requiere refinamiento.")

    if not has_cov:
        print("\n  *** ATENCIÓN: el README oficial de Pantheon+ dice:")
        print("      'DO NOT FIT COSMOLOGICAL PARAMETERS WITH DIAGONAL ERRORS.'")
        print("      Descargá Pantheon+SH0ES_STAT+SYS.cov para el fit correcto.")
    print("═"*62)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == '__main__':
    dat_path = sys.argv[1] if len(sys.argv) > 1 else 'Pantheon+SH0ES.dat'
    cov_path = sys.argv[2] if len(sys.argv) > 2 else 'Pantheon+SH0ES_STAT+SYS.cov'

    z, mu_obs, sigma, C_inv, has_cov = load_data(dat_path, cov_path)

    H_pure, chi2_pure, dof_pure, aic_pure                 = fit_vsv_pure(z, mu_obs, sigma, C_inv, has_cov)
    H_beta, beta_b, chi2_beta, dof_beta, aic_beta         = fit_vsv_beta(z, mu_obs, sigma, C_inv, has_cov)
    H0_lc, Om_lc, chi2_lc, dof_lc, aic_lc                = fit_lcdm(z, mu_obs, sigma, C_inv, has_cov)

    print_report(has_cov,
                 H_pure, chi2_pure, dof_pure, aic_pure,
                 H_beta, beta_b, chi2_beta, dof_beta, aic_beta,
                 H0_lc, Om_lc, chi2_lc, dof_lc, aic_lc)

    make_figure(z, mu_obs, sigma, has_cov,
                H_pure, chi2_pure, dof_pure, aic_pure,
                H_beta, beta_b, chi2_beta, dof_beta, aic_beta,
                H0_lc, Om_lc, chi2_lc, dof_lc, aic_lc,
                outfile='M12_pantheon_fit_v4.png')