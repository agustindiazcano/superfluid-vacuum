# =============================================================================
# DNS DE VÓRTICE CON SUMIDERO — VERSIÓN 2 (CORRECCIONES FÍSICAS)
# =============================================================================
#
# CORRECCIONES RESPECTO A V1:
#
# 1. FORZAMIENTO EN EL BORDE (r = R_max):
#    El fluido que entra para reemplazar lo que drena el sumidero
#    trae momento angular desde el exterior. Sin esto, Gamma decae
#    a 0 por disipación viscosa (lo que vimos en V1: todos decaen
#    proporcionalmente sin converger a ningún atractor).
#    La fuente de momento angular en el borde es: L_in = Q * Gamma_in
#    donde Gamma_in es FIJO (condición de borde, no condición inicial).
#    El sistema evoluciona libremente desde cualquier Gamma_0 inicial
#    hasta el estado estacionario. Si ese estado es independiente de
#    Gamma_0 pero depende de Q, nu, r_s, R -> hay un atractor.
#
# 2. BARRERA Pi NO-LINEAL (r = r_s):
#    En V1, el núcleo era solo una condición de borde pasiva.
#    En V2, imponemos que el fluido NO puede penetrar r < r_s:
#    la presión en r_s aumenta para repeler el flujo radial entrante.
#    Esto genera un gradiente de presión que acopla v_r y v_theta
#    de forma no-lineal -> potencialmente rompe la degeneración.
#
# 3. EXPERIMENTO LIMPIO:
#    Barremos distintos Gamma_0 INICIALES con el MISMO Gamma_in de borde.
#    Si todos convergen al mismo x_est -> hay atractor.
#    Si x_est depende de Gamma_0 -> el sistema es degenerado.
#
# Instrucciones Colab:
#   Runtime -> GPU recomendado
#   !pip install jax matplotlib numpy scipy -q
#   %run dns_vortex_v2.py
# =============================================================================

import jax
import jax.numpy as jnp
from jax import jit
import numpy as np
import matplotlib.pyplot as plt
from functools import partial

print(f"JAX backend: {jax.default_backend()}")

# =============================================================================
# PARÁMETROS
# =============================================================================

NR     = 128
NTHETA = 256
R_S    = 0.5        # r_s = sqrt(Pi=0.25)
R_MAX  = 5.0
NU     = 0.01
DT     = 2e-4
N_STEPS = 20000     # V3: tiempo extendido para ver convergencia real
SAVE_EVERY = 400
PHI_INV = (np.sqrt(5)-1)/2

# Caudal del sumidero (fijo en todos los experimentos)
Q_SINK  = 1.0

# ===== NUEVO: Gamma de entrada en el borde r=R_max =====
# Este es el momento angular que trae el fluido que reemplaza el drenaje.
# Es la condición de borde FIJA. No es la condición inicial.
# Variamos esto para ver si hay un x_estacionario independiente de Gamma_0.
GAMMA_IN = 1.0   # momento angular del fluido entrante por r=R_max

print(f"\nParámetros V2:")
print(f"  Q_sink={Q_SINK}, Gamma_IN={GAMMA_IN}, x_borde={GAMMA_IN/Q_SINK:.4f}")
print(f"  r_s={R_S}, R_max={R_MAX}, nu={NU}")
print(f"  phi^-1={PHI_INV:.4f}")

# =============================================================================
# BLOQUE 1: GRILLA
# =============================================================================

def build_grid(Nr, Ntheta, r_s, r_max):
    r = jnp.array(np.geomspace(r_s * 1.02, r_max * 0.99, Nr))
    theta = jnp.array(np.linspace(0, 2*np.pi, Ntheta, endpoint=False))
    R, THETA = jnp.meshgrid(r, theta, indexing='ij')
    return r, theta, R, THETA

r_grid, theta_grid, R, THETA = build_grid(NR, NTHETA, R_S, R_MAX)
dtheta = float(2*np.pi / NTHETA)

# Pesos de integración radial precomputados (constante global para JIT)
_r_np = np.geomspace(R_S * 1.02, R_MAX * 0.99, NR)
_dr_np = np.concatenate([_r_np[1:2]-_r_np[0:1],
                          (_r_np[2:]-_r_np[:-2])*0.5,
                          _r_np[-1:]-_r_np[-2:-1]])
PESO_INT = jnp.array(_r_np * _dr_np)  # pesos radiales sin el 2*pi


print(f"Grilla: {NR}x{NTHETA}, r=[{float(r_grid[0]):.3f}, {float(r_grid[-1]):.3f}]")

# =============================================================================
# BLOQUE 2: OPERADORES DIFERENCIALES
# =============================================================================

@jit
def grad_r(f, r):
    return jnp.gradient(f, r, axis=0)

@jit
def grad_th(f, dth):
    return jnp.gradient(f, dth, axis=1)

@jit
def laplaciano(f, r, dth):
    r_col = r[:, None]
    df_dr  = jnp.gradient(f, r, axis=0)
    d2f_dr = jnp.gradient(df_dr, r, axis=0)
    d2f_th = jnp.gradient(jnp.gradient(f, dth, axis=1), dth, axis=1)
    return d2f_dr + df_dr/r_col + d2f_th/r_col**2

@jit
def vorticidad_z(Vr, Vth, r, dth):
    r_col = r[:, None]
    drVth = jnp.gradient(r_col*Vth, r, axis=0)
    dVr_th = jnp.gradient(Vr, dth, axis=1)
    return (drVth - dVr_th) / r_col

# =============================================================================
# BLOQUE 3: CAMPO INICIAL
# =============================================================================

def campo_inicial(Gamma_0, Q, r, R_grid, THETA_grid, nu, r_s):
    """
    Campo base de Lamb-Oseen + sumidero.
    Gamma_0: circulación INICIAL (variamos esto entre experimentos).
    La circulación de estado estacionario la fija el forzamiento del borde.
    """
    r0 = r_s * 3.0
    r_col = R_grid

    Vr  = -Q / (2*np.pi * r_col)
    xi  = r_col**2 / r0**2
    Vth = (Gamma_0/(2*np.pi*r_col)) * (1 - jnp.exp(-xi))

    # Perturbación pequeña m=1 para romper simetría axial
    eps = 0.01
    Vr  = Vr  + eps*jnp.sin(THETA_grid)/r_col
    Vth = Vth + eps*jnp.cos(THETA_grid)/r_col

    return Vr, Vth

# =============================================================================
# BLOQUE 4: FORZAMIENTO — DOS MECANISMOS NUEVOS
# =============================================================================

@jit
def forzamiento_borde_exterior(Vth, r, Gamma_in, Q, r_max, width_frac=0.25):
    """
    NUEVO V2: Inyecta momento angular en r ~ R_max.
    El fluido entrante por el borde trae Gamma_in fijo.
    Implementado como una fuente suave de v_theta en la capa exterior.

    v_theta_target(R_max) = Gamma_in / (2*pi*R_max)
    Forzamiento = tau_relax * (v_target - v_actual) en la capa exterior.
    """
    r_col = r[:, None]
    width = r_max * width_frac
    # Perfil gaussiano centrado en r_max
    peso = jnp.exp(-((r_col - r_max)**2) / (2*width**2))
    # Velocidad azimutal target en el borde
    vth_target = Gamma_in / (2*np.pi*r_col)
    # Tasa de relajacion
    # V3: reducido de 5.0 a 1.0 para que el borde compita con la barrera
    tau_relax = 1.0   # ajustable: menor = borde mas rigido
    return peso * (vth_target - Vth) / tau_relax * jnp.ones((r.shape[0], NTHETA))

@jit
def forzamiento_barrera_pi(Vr, r, r_s, Q, width_frac=0.05):
    """
    NUEVO V2: Barrera de incompresibilidad en r_s.
    Impide penetración radial: v_r -> 0 para r < r_s + epsilon.
    Implementado como fuerza de repulsión en la capa interior.
    
    Esto acopla no-linealmente v_r y v_theta porque la presión
    en r_s debe equilibrar tanto el momento radial como el centrífugo.
    """
    r_col = r[:, None]
    width = r_s * width_frac
    # Zona de exclusión: r ~ r_s
    peso = jnp.exp(-((r_col - r_s)**2) / (2*width**2))
    # Fuerza que lleva v_r -> 0 en la barrera
    # V3: aumentado de 0.5 a 2.0 para no bloquear completamente el transporte
    tau_barrera = 2.0  # tiempo de relajación de la barrera
    return -peso * Vr / tau_barrera * jnp.ones((r.shape[0], NTHETA))

@jit
def forzamiento_sumidero(r, Q, r_s):
    """Mantiene el sumidero activo en el centro."""
    r_col = r[:, None]
    width = (r_s * 0.15)
    f = jnp.exp(-((r_col - r_s*1.1)**2)/(2*width**2))
    dr_approx = (r[-1] - r[0]) / (r.shape[0] - 1)
    norma = jnp.sum(f) * dr_approx * 2 * jnp.pi + 1e-14
    return -Q * f / norma * jnp.ones((r.shape[0], NTHETA))

# =============================================================================
# BLOQUE 5: ECUACIONES DE MOVIMIENTO
# =============================================================================

@partial(jit, static_argnums=())
def rhs_completo(Vr, Vth, r, dth, nu, Q, r_s, r_max, Gamma_in):
    """
    dVr/dt = -(v·∇)Vr + Vth²/r - (1/rho)dP/dr + nu*Lap(Vr) + F_barrera
    dVth/dt = -(v·∇)Vth - Vr*Vth/r + nu*Lap(Vth) + F_borde
    """
    r_col = r[:, None]
    eps = 1e-10

    # Advección
    adv_Vr  = Vr*grad_r(Vr, r)  + (Vth/r_col)*grad_th(Vr, dth)  - Vth**2/r_col
    adv_Vth = Vr*grad_r(Vth, r) + (Vth/r_col)*grad_th(Vth, dth) + Vr*Vth/r_col

    # Difusión viscosa
    # Lap(Vr) - Vr/r^2 - 2*dVth/(r^2*dtheta) (coordenadas cilíndricas)
    lap_Vr  = laplaciano(Vr, r, dth)  - Vr/r_col**2  - 2*grad_th(Vth, dth)/r_col**2
    lap_Vth = laplaciano(Vth, r, dth) - Vth/r_col**2 + 2*grad_th(Vr, dth)/r_col**2

    # Forzamientos nuevos V2
    F_barrera = forzamiento_barrera_pi(Vr, r, r_s, Q)
    F_borde   = forzamiento_borde_exterior(Vth, r, Gamma_in, Q, r_max)
    F_sink_r  = forzamiento_sumidero(r, Q, r_s)

    dVr_dt  = -adv_Vr  + nu*lap_Vr  + F_barrera + F_sink_r
    dVth_dt = -adv_Vth + nu*lap_Vth + F_borde

    return dVr_dt, dVth_dt

# =============================================================================
# BLOQUE 6: RK4
# =============================================================================

@partial(jit, static_argnums=())
def paso_rk4(Vr, Vth, r, dth, dt, nu, Q, r_s, r_max, Gamma_in):
    def rhs(vr, vth):
        return rhs_completo(vr, vth, r, dth, nu, Q, r_s, r_max, Gamma_in)

    k1r, k1t = rhs(Vr, Vth)
    k2r, k2t = rhs(Vr+0.5*dt*k1r, Vth+0.5*dt*k1t)
    k3r, k3t = rhs(Vr+0.5*dt*k2r, Vth+0.5*dt*k2t)
    k4r, k4t = rhs(Vr+dt*k3r, Vth+dt*k3t)

    Vr_new  = Vr  + (dt/6)*(k1r + 2*k2r + 2*k3r + k4r)
    Vth_new = Vth + (dt/6)*(k1t + 2*k2t + 2*k3t + k4t)
    return Vr_new, Vth_new

# =============================================================================
# BLOQUE 7: MEDICIÓN DE x
# =============================================================================

def medir_x_campo(Vr_field, Vth_field, r, r_s, r_max, n=12):
    """
    Mide x = |v_theta/v_r| en anillos entre r_s y r_max.
    Solo puntos con v_r < 0 (flujo real hacia el centro).
    """
    r_arr = np.array(r)
    Vr_arr = np.array(Vr_field)
    Vth_arr = np.array(Vth_field)

    r_test = np.geomspace(r_s*1.3, r_max*0.6, n)
    xs, rs = [], []

    for rt in r_test:
        idx = int(np.argmin(np.abs(r_arr - rt)))
        vr  = Vr_arr[idx, :]
        vth = Vth_arr[idx, :]
        mask = vr < -0.005
        if mask.sum() > 8:
            x_ring = float(np.median(np.abs(vth[mask]) / np.abs(vr[mask])))
            xs.append(x_ring)
            rs.append(float(r_arr[idx]))

    return np.array(rs), np.array(xs)

def medir_Gamma_y_Q(Vr_field, Vth_field, r, r_s, r_max):
    """Mide Gamma y Q integrados a radio intermedio."""
    r_arr = np.array(r)
    idx_mid = int(np.argmin(np.abs(r_arr - (r_s + r_max)/2)))
    r_mid = r_arr[idx_mid]

    Vth_ring = np.array(Vth_field[idx_mid, :])
    Vr_ring  = np.array(Vr_field[idx_mid, :])

    Gamma = float(np.mean(Vth_ring) * 2*np.pi*r_mid)
    Q_meas = float(-np.mean(Vr_ring[Vr_ring < 0]) * 2*np.pi*r_mid) if (Vr_ring<0).sum()>0 else 0
    return Gamma, Q_meas

# =============================================================================
# BLOQUE 8: EXPERIMENTO PRINCIPAL
# =============================================================================

# Distintos Gamma_0 INICIALES con el MISMO Gamma_IN de borde
# Lista reducida para correr más rápido con N_STEPS=20000
Gamma_0_lista = [0.2, PHI_INV, 1.0, 2.0]

print(f"\n{'='*60}")
print(f"EXPERIMENTO V2: Gamma_IN={GAMMA_IN} (fijo), Q={Q_SINK} (fijo)")
print(f"Variar Gamma_0 INICIAL: {[f'{g:.3f}' for g in Gamma_0_lista]}")
print(f"Si hay atractor: todos convergen al mismo x_est")
print(f"{'='*60}\n")

resultados_v2 = {}

for Gamma_0 in Gamma_0_lista:
    label = f"G0={Gamma_0:.3f}"
    print(f"Simulando {label} (x_ini={Gamma_0/Q_SINK:.3f})...")

    Vr, Vth = campo_inicial(Gamma_0, Q_SINK, r_grid, R, THETA, NU, R_S)

    hist_t, hist_x, hist_G, hist_Q = [], [], [], []

    for step in range(N_STEPS):
        Vr, Vth = paso_rk4(Vr, Vth, r_grid, dtheta, DT, NU,
                           Q_SINK, R_S, R_MAX, GAMMA_IN)

        if step % SAVE_EVERY == 0:
            t = step * DT
            rs_m, xs_m = medir_x_campo(Vr, Vth, r_grid, R_S, R_MAX)
            G_inst, Q_inst = medir_Gamma_y_Q(Vr, Vth, r_grid, R_S, R_MAX)

            if len(xs_m) > 0:
                x_med = float(np.median(xs_m))
                hist_t.append(t)
                hist_x.append(x_med)
                hist_G.append(G_inst)
                hist_Q.append(Q_inst)

                if step % (SAVE_EVERY*4) == 0:
                    # Verificar si Gamma convergio a Gamma_IN
                    gamma_ratio = G_inst / GAMMA_IN if GAMMA_IN > 0 else float('nan')
                    print(f"  t={t:.2f}: x={x_med:.4f}, Γ={G_inst:.4f} "
                          f"(Γ/Γ_IN={gamma_ratio:.3f}), Q={Q_inst:.4f}")

    x_est = float(np.median(hist_x[-8:])) if len(hist_x) >= 8 else np.nan
    G_est = float(np.median(hist_G[-8:])) if len(hist_G) >= 8 else np.nan
    gamma_convergio = abs(G_est - GAMMA_IN) / (GAMMA_IN + 1e-10) < 0.05 if not np.isnan(G_est) else False
    resultados_v2[label] = {
        't': np.array(hist_t), 'x': np.array(hist_x),
        'Gamma': np.array(hist_G), 'Q': np.array(hist_Q),
        'x_ini': Gamma_0/Q_SINK, 'x_est': x_est, 'G_est': G_est,
        'gamma_convergio': gamma_convergio,
        'Gamma_0': Gamma_0, 'Vr_final': Vr, 'Vth_final': Vth,
    }
    conv_str = "Γ→Γ_IN ✓" if gamma_convergio else f"Γ={G_est:.3f}≠Γ_IN={GAMMA_IN}"
    print(f"  → x_est={x_est:.4f}  φ⁻¹={PHI_INV:.4f}  diff={abs(x_est-PHI_INV):.4f}  [{conv_str}]\n")

# =============================================================================
# BLOQUE 9: EXPERIMENTO SECUNDARIO — VARIAR Gamma_IN
# =============================================================================

print(f"\n{'='*60}")
print(f"EXPERIMENTO 2: Gamma_0=phi (fijo), variar Gamma_IN")
print(f"Si x_est depende de Gamma_IN -> el sistema es lineal (no atractor)")
print(f"Si x_est es independiente -> hay seleccion no-trivial")
print(f"{'='*60}\n")

Gamma_in_lista = [0.3, PHI_INV, 1.0, 2.0]
resultados_gin = {}

for Gin in Gamma_in_lista:
    label = f"GIN={Gin:.3f}"
    print(f"Simulando Gamma_IN={Gin:.3f} (x_borde={Gin/Q_SINK:.3f})...")

    Vr, Vth = campo_inicial(PHI_INV, Q_SINK, r_grid, R, THETA, NU, R_S)
    hist_t, hist_x = [], []

    for step in range(N_STEPS):
        Vr, Vth = paso_rk4(Vr, Vth, r_grid, dtheta, DT, NU,
                           Q_SINK, R_S, R_MAX, Gin)
        if step % SAVE_EVERY == 0:
            t = step * DT
            rs_m, xs_m = medir_x_campo(Vr, Vth, r_grid, R_S, R_MAX)
            if len(xs_m) > 0:
                hist_t.append(t)
                hist_x.append(float(np.median(xs_m)))

    x_est = float(np.median(hist_x[-8:])) if len(hist_x)>=8 else np.nan
    resultados_gin[label] = {
        't': np.array(hist_t), 'x': np.array(hist_x),
        'Gin': Gin, 'x_est': x_est,
    }
    print(f"  → x_est = {x_est:.4f}  (x_borde={Gin/Q_SINK:.4f})\n")

# =============================================================================
# BLOQUE 10: GRÁFICA COMPLETA
# =============================================================================

fig, axes = plt.subplots(2, 3, figsize=(17, 10))
colors1 = plt.cm.plasma(np.linspace(0.1, 0.9, len(Gamma_0_lista)))
colors2 = plt.cm.viridis(np.linspace(0.1, 0.9, len(Gamma_in_lista)))

# Panel 1: evolución x vs t (experimento 1)
ax1 = axes[0, 0]
for (label, res), col in zip(resultados_v2.items(), colors1):
    ax1.plot(res['t'], res['x'], '-', color=col, lw=2,
             label=f"{label} (x_ini={res['x_ini']:.2f})")
ax1.axhline(PHI_INV, color='green', lw=2.5, ls='--', label=f'φ⁻¹={PHI_INV:.3f}')
ax1.set_xlabel('Tiempo'); ax1.set_ylabel('x = |v_θ/v_r|')
ax1.set_title(f'Exp 1: Gamma_IN={GAMMA_IN} fijo\nDistintos Gamma_0 iniciales')
ax1.legend(fontsize=7); ax1.grid(True, alpha=0.3)

# Panel 2: x_final vs x_inicial (¿convergen?)
ax2 = axes[0, 1]
x_inis = [res['x_ini'] for res in resultados_v2.values()]
x_ests = [res['x_est'] for res in resultados_v2.values()]
ax2.scatter(x_inis, x_ests, s=120, c=colors1, zorder=5)
for xi, xe, lab in zip(x_inis, x_ests, resultados_v2.keys()):
    ax2.annotate(f'{xe:.3f}', (xi, xe), textcoords='offset points', xytext=(5,5), fontsize=8)
ax2.plot([0,3],[0,3],'k--',lw=1,label='sin cambio')
ax2.axhline(PHI_INV, color='green', lw=2, ls='--', label=f'φ⁻¹={PHI_INV:.3f}')
ax2.set_xlabel('x_inicial = Γ₀/Q')
ax2.set_ylabel('x_estacionario')
ax2.set_title('¿Atractor? Todos deben → misma altura')
ax2.legend(fontsize=8); ax2.grid(True, alpha=0.3)

# Panel 3: x_est vs Gamma_IN (experimento 2)
ax3 = axes[0, 2]
gins  = [res['Gin']  for res in resultados_gin.values()]
xests = [res['x_est'] for res in resultados_gin.values()]
ax3.scatter(gins, xests, s=120, c=colors2, zorder=5)
for gi, xe in zip(gins, xests):
    ax3.annotate(f'{xe:.3f}', (gi, xe), textcoords='offset points', xytext=(5,5), fontsize=8)
ax3.plot([0,3],[0,3],'k--',lw=1,label='x_est = x_borde (lineal)')
ax3.axhline(PHI_INV, color='green', lw=2, ls='--', label=f'φ⁻¹={PHI_INV:.3f}')
ax3.set_xlabel('Γ_IN (momento angular del borde)')
ax3.set_ylabel('x_estacionario')
ax3.set_title('¿x_est depende de Γ_IN?\n(si sí: sistema lineal, sin atractor)')
ax3.legend(fontsize=8); ax3.grid(True, alpha=0.3)

# Panel 4: perfil radial de x estado final (exp 1)
ax4 = axes[1, 0]
for (label, res), col in zip(resultados_v2.items(), colors1):
    rs_p, xs_p = medir_x_campo(
        res['Vr_final'], res['Vth_final'],
        r_grid, R_S, R_MAX, n=20
    )
    if len(xs_p) > 0:
        ax4.plot(rs_p, xs_p, 'o-', color=col, ms=5, lw=1.5,
                 label=f"{label}")
ax4.axhline(PHI_INV, color='green', lw=2, ls='--', label=f'φ⁻¹')
ax4.axvline(R_S, color='black', lw=1, ls=':')
ax4.set_xlabel('r'); ax4.set_ylabel('x')
ax4.set_title('Perfil radial x(r)\nestado final')
ax4.legend(fontsize=7); ax4.grid(True, alpha=0.3)
ax4.set_ylim(0, 3)

# Panel 5: Gamma(t) para exp 1
ax5 = axes[1, 1]
for (label, res), col in zip(resultados_v2.items(), colors1):
    if len(res['Gamma']) > 0:
        ax5.plot(res['t'], res['Gamma'], '-', color=col, lw=2, label=label)
ax5.axhline(GAMMA_IN, color='red', lw=1.5, ls='--', label=f'Γ_IN={GAMMA_IN}')
ax5.set_xlabel('Tiempo'); ax5.set_ylabel('Γ medida')
ax5.set_title('Evolución de Γ\n¿converge a Γ_IN o a otro valor?')
ax5.legend(fontsize=7); ax5.grid(True, alpha=0.3)

# Panel 6: resumen
ax6 = axes[1, 2]
ax6.axis('off')
txt = f"RESULTADO DNS V3\n{'─'*32}\n\n"
txt += f"tau_borde=1.0, tau_barrera=2.0\n"
txt += f"Gamma_IN={GAMMA_IN}, Q={Q_SINK}, N_steps={N_STEPS}\n\n"
txt += "Exp 1: distintos Gamma_0\n"
for label, res in resultados_v2.items():
    diff = abs(res['x_est']-PHI_INV) if not np.isnan(res['x_est']) else np.nan
    conv = "Γ→ok" if res.get('gamma_convergio') else "Γ≠Γ_IN"
    txt += f"  {label}: x_ini={res['x_ini']:.2f}→x_est={res['x_est']:.4f} [{conv}]\n"
txt += "\nExp 2: distintos Gamma_IN\n"
for label, res in resultados_gin.items():
    xb = res['Gin']/Q_SINK
    txt += f"  {label}: x_borde={xb:.3f} → x_est={res['x_est']:.4f}\n"
txt += f"\nφ⁻¹ = {PHI_INV:.4f}\n\n"

# Diagnóstico automático
x_ests_exp1 = [r['x_est'] for r in resultados_v2.values() if not np.isnan(r['x_est'])]
if len(x_ests_exp1) >= 2:
    spread = np.std(x_ests_exp1)
    if spread < 0.05:
        txt += f"ATRACTOR DETECTADO (std={spread:.4f})\n"
        x_atractor = np.mean(x_ests_exp1)
        if abs(x_atractor - PHI_INV) < 0.05:
            txt += f"x_atractor ≈ φ⁻¹  ← RESULTADO POSITIVO"
        else:
            txt += f"x_atractor = {x_atractor:.4f} ≠ φ⁻¹"
    else:
        txt += f"Sin atractor universal (std={spread:.4f})\n"
        txt += "x_est depende de condiciones iniciales."

ax6.text(0.03, 0.97, txt, transform=ax6.transAxes,
         fontsize=9, va='top', fontfamily='monospace',
         bbox=dict(boxstyle='round', fc='lightyellow', alpha=0.9))

plt.suptitle(
    f'DNS V3: τ_borde=1.0, τ_barrera=2.0, width=0.25  |  ν={NU}, r_s={R_S}, {NR}×{NTHETA}',
    fontsize=13, fontweight='bold'
)
plt.tight_layout()
plt.savefig('resultado_dns_v3.png', dpi=150, bbox_inches='tight')
plt.show()
print("\nGráfica: resultado_dns_v3.png")

# =============================================================================
# BLOQUE 11: VEREDICTO FINAL
# =============================================================================

print("\n" + "="*60)
print("VEREDICTO DE LA SIMULACIÓN V2")
print("="*60)
print(f"\nφ⁻¹ = {PHI_INV:.4f}")
print(f"\nExp 1 (Γ_IN={GAMMA_IN} fijo, distintos Γ₀):")
for label, res in resultados_v2.items():
    d = abs(res['x_est']-PHI_INV) if not np.isnan(res['x_est']) else np.nan
    print(f"  {label}: x_ini={res['x_ini']:.3f} → x_est={res['x_est']:.4f}  (Δφ={d:.4f})")

if len(x_ests_exp1) >= 2:
    spread = np.std(x_ests_exp1)
    mean_x = np.mean(x_ests_exp1)
    print(f"\n  std(x_est) = {spread:.4f}")
    print(f"  mean(x_est) = {mean_x:.4f}")
    if spread < 0.05:
        print(f"\n  → ATRACTOR ENCONTRADO en x = {mean_x:.4f}")
        if abs(mean_x - PHI_INV) < 0.05:
            print(f"  → x_atractor ≈ φ⁻¹ = {PHI_INV:.4f}  ← RESULTADO POSITIVO")
        else:
            print(f"  → x_atractor = {mean_x:.4f} ≠ φ⁻¹")
    else:
        print(f"\n  → Sin atractor universal.")
        print(f"     x_est sigue dependiendo de las condiciones iniciales.")
        print(f"     El modelo 2D de NS con este forzamiento es aún degenerado.")

print(f"\nExp 2 (Γ₀=φ⁻¹, distintos Γ_IN):")
for label, res in resultados_gin.items():
    xb = res['Gin']/Q_SINK
    print(f"  {label}: x_borde={xb:.3f} → x_est={res['x_est']:.4f}")
xests2 = [r['x_est'] for r in resultados_gin.values() if not np.isnan(r['x_est'])]
if len(xests2) >= 2:
    if np.std(xests2) < 0.05:
        print(f"\n  → x_est independiente de Γ_IN: selección no-trivial")
    else:
        print(f"\n  → x_est proporcional a Γ_IN: sistema lineal, sin selección")