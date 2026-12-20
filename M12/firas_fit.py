"""
Fit of the published COBE/FIRAS CMB monopole spectrum (Fixsen et al. 1996, Table 4;
file M12/data/firas_monopole_spec_v1.txt from NASA LAMBDA).

Tests computed here, from the data:
  1. Pure blackbody: chi2 of B_nu(T) with T free.
  2. Grey body: I = eps * B_nu(T). A static tired-light universe conserves photon
     number without volume dilution, so a Planck spectrum emitted at redshift z
     arrives as (1+z)^3 * B_nu(T/(1+z)): eps = (1+z)^3. The fitted eps bounds z.
  3. Chemical-potential (mu) and Compton (y) distortions, linearized.

Every fit includes the Galactic template (column 5) with a free amplitude, as in
Fixsen et al. 1996. Fixsen et al. report T = 2.725 +- 0.002 K, |mu| < 9e-5 and
|y| < 1.5e-5 (95%); this script recomputes such numbers instead of quoting them.
"""
import os

import numpy as np

H = 6.62607015e-34
KB = 1.380649e-23
C = 299792458.0
MJY = 1e-20  # W m^-2 Hz^-1 sr^-1 per MJy/sr
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "firas_monopole_spec_v1.txt")
T_REF = 2.725  # temperature of the reference blackbody used to build column 2


def load(path=DATA):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"FIRAS spectrum not found: {path}")
    d = np.loadtxt(path, comments="#")
    nu = d[:, 0] * 100.0 * C  # cm^-1 -> Hz
    resid = d[:, 2] * 1e-3  # kJy/sr -> MJy/sr
    sigma = d[:, 3] * 1e-3
    gal = d[:, 4] * 1e-3
    spec = planck(nu, T_REF) + resid  # exactly the definition of column 2, without its rounding
    return nu, spec, sigma, gal


def planck(nu, T):
    x = H * nu / (KB * T)
    return 2 * H * nu**3 / C**2 / np.expm1(x) / MJY


def dB_dT(nu, T):
    x = H * nu / (KB * T)
    return planck(nu, T) * x * np.exp(x) / np.expm1(x) / T


def mu_shape(nu, T):
    """dI/dmu at mu = 0 for n = 1/(e^(x+mu) - 1)."""
    x = H * nu / (KB * T)
    return -2 * H * nu**3 / C**2 * np.exp(x) / np.expm1(x) ** 2 / MJY


def y_shape(nu, T):
    x = H * nu / (KB * T)
    dn = x * np.exp(x) / np.expm1(x) ** 2 * (x / np.tanh(x / 2) - 4)
    return 2 * H * nu**3 / C**2 * dn / MJY


def linear_fit(spec, sigma, columns):
    """Weighted least squares spec ~ sum a_i * columns_i; returns (a, cov, chi2)."""
    A = np.column_stack(columns) / sigma[:, None]
    b = spec / sigma
    cov = np.linalg.inv(A.T @ A)
    a = cov @ A.T @ b
    chi2 = float(np.sum((A @ a - b) ** 2))
    return a, cov, chi2


def fit_all(path=DATA):
    nu, spec, sigma, gal = load(path)
    n = len(nu)
    out = {"n_points": n}
    # 1-2: grey body eps * B(T0) + dT * dB/dT linearized around T0, iterate on T0
    T0 = T_REF
    for _ in range(5):
        a, cov, chi2 = linear_fit(spec, sigma, [planck(nu, T0), dB_dT(nu, T0), gal])
        T0 = T0 + a[1] / a[0]
    a, cov, chi2_grey = linear_fit(spec, sigma, [planck(nu, T0), dB_dT(nu, T0), gal])
    out.update(T_K=T0, eps=a[0], eps_err=float(np.sqrt(cov[0, 0])), chi2_grey=chi2_grey, dof_grey=n - 3)
    # pure blackbody (eps = 1): fit residual spec - B(T0) with dT and galaxy
    a_bb, cov_bb, chi2_bb = linear_fit(spec - planck(nu, T0), sigma, [dB_dT(nu, T0), gal])
    out.update(T_bb_K=T0 + a_bb[0], T_bb_err=float(np.sqrt(cov_bb[0, 0])), chi2_bb=chi2_bb, dof_bb=n - 2)
    # 3: mu and y distortions (each with dT and galaxy free)
    for name, shape in (("mu", mu_shape), ("y", y_shape)):
        a_d, cov_d, chi2_d = linear_fit(spec - planck(nu, T0), sigma, [dB_dT(nu, T0), gal, shape(nu, T0)])
        out[name] = float(a_d[2])
        out[name + "_err"] = float(np.sqrt(cov_d[2, 2]))
    # tired light: eps = (1+z)^3  ->  bound on z at 2 sigma
    eps_hi = out["eps"] + 2 * out["eps_err"]
    out["z_max_2sigma"] = float(max(eps_hi, 1.0) ** (1 / 3) - 1)
    return out


if __name__ == "__main__":
    r = fit_all()
    for k, v in r.items():
        print(f"{k:>14}: {v}")
