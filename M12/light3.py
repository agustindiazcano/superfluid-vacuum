import numpy as np

# Datos empíricos promediados de Blondin et al. (2008) para SNIa
# z_obs: Redshift espectroscópico
# stretch_obs: Factor de ensanchamiento de la curva de luz medido empíricamente
z_blondin = np.array([0.14, 0.28, 0.35, 0.43, 0.60])
stretch_obs = np.array([1.13, 1.29, 1.34, 1.45, 1.58])
stretch_err = np.array([0.05, 0.06, 0.06, 0.07, 0.08])

# Predicción Teórica del VSV (Topological Phase Conservation)
# N = \nu_e * \Delta t_e = \nu_o * \Delta t_o
# Como \nu_o = \nu_e / (1+z) por pérdida adiabática en los voids:
stretch_vsv = 1 + z_blondin

# Cálculo del chi-cuadrado para el test de Time Dilation en VSV
chi2_time_dilation = np.sum(((stretch_obs - stretch_vsv) / stretch_err)**2)
dof_td = len(z_blondin) - 0 # Cero parámetros libres en esta predicción

print("=== VSV Time Dilation Test (Blondin 2008) ===")
print(f"Predicción VSV: {stretch_vsv}")
print(f"Observación:    {stretch_obs}")
print(f"Chi2/dof:       {chi2_time_dilation / dof_td:.3f}")