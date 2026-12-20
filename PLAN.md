# PLAN.md: Hoja de ruta tecnica VSV

Plan operativo para resolver los errores matematicos restantes, construir una accion efectiva unificada desde primeros principios, correr verificaciones numericas reproducibles y formalizar teoremas clave en Lean 4.

Reglas aplicables a todas las fases: [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md) y [`AGENTS.md`](AGENTS.md).

---

## Fase 1: Correcciones matematicas inmediatas y limpieza del repositorio

Objetivo: cerrar todos los bugs dimensionales/de contorno detectados y dejar el repo limpio para trabajar sobre una base sin errores conocidos.

1. **Corregir Ec. (14) en [`M05/M05_hollow_core_spectral.tex`](M05/M05_hollow_core_spectral.tex):**
   - Reemplazar la condicion de contorno exterior dimensionalmente rota ($\chi = 2V_0/(a\Omega_a)$ adimensional) por la condicion derivada de Euler linealizado en coordenadas cilindricas:
     $$\frac{1}{1 - \frac{2V_0^2}{a^2\Omega_a^2}}\left(\frac{dP_{\mathrm{ann}}}{dr}(a) - \frac{2 m V_0}{a^2 \Omega_a} P_{\mathrm{ann}}(a)\right) = \frac{dP_{\mathrm{ext}}}{dr}(a).$$
   - Verificar consistencia dimensional de todos los terminos de la matriz de dispersion $\mathcal{D}(\omega, k, m, \epsilon; \kappa) = 0$.
2. **Higiene estructural:**
   - Regenerar/limpiar [`index.md`](index.md) (corregir titulos cortados con `\textbf{` sin cerrar de `extract_info.py`).
   - Sincronizar [`VSV/vsv_foundations_short.tex`](VSV/vsv_foundations_short.tex) y [`VSV/vsv_foundations_extended.tex`](VSV/vsv_foundations_extended.tex) para quitar referencias a $\phi$ en la ley de gravedad macroscopica y verificar el estado del DOI de Zenodo (`10.5281/zenodo.19011253`).
   - Reorganizar scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) en una carpeta `experiments/`.

---

## Fase 2: Accion efectiva unificada (`M00`)

Objetivo: eliminar la fragmentacion actual (tres ecuaciones de estado distintas en M08, M09 y M13) derivando los sectores desde un unico Lagrangiano.

1. **Crear `M00/M00_unified_effective_action.tex`** partiendo de:
   $$\mathcal{L} = \frac{1}{2}\rho|\partial_t \mathbf{u}|^2 - \frac{1}{2}\mu_m|\nabla\times\mathbf{u}|^2 - \mathcal{U}(\rho) - \frac{\hbar^2}{8 m^2 \rho}|\nabla\rho|^2.$$
2. **Derivaciones variacionales objetivo:**
   - **Sector transversal ($\nabla\cdot\mathbf{u}=0$):** demostrar que $\nabla\cdot(\nabla\times\mathbf{u})=0$ preserva la transversalidad automaticamente y recupera Maxwell en vacio con $c = \sqrt{\mu_m/\rho_0}$ (`M09`).
   - **Sector longitudinal:** derivar la dispersion de Bogoliubov $\omega^2 = c_L^2 k^2 + \frac{\hbar^2}{4m^2}k^4$, la velocidad longitudinal $c_L^2 = \rho_0 \mathcal{U}''(\rho_0)$ y el rango de admisibilidad $0 \le \beta < (1-\widehat{\Pi})/(3+\widehat{\Pi}) = 3/13$ (`M13`).
   - **Sector gravitatorio post-newtoniano:** estudiar si la misma $\mathcal{U}(\rho)$ reproduce la estratificacion radial de `M08` sin requerir un $\gamma = 1/6$ separado, o establecer explicitamente los limites donde coinciden y donde divergen.

---

## Fase 3: Derivaciones propias y tests numericos falsables

Objetivo: pasar de cierres fenomenologicos a calculos derivados y comparables con datos reales.

1. **Resolver numericamente el problema espectral de `M05` (Python/SciPy):**
   - Implementar el determinante corregido $\mathcal{D}(\omega, k, m, \epsilon; \kappa) = 0$ (y luego la ODE con $\Omega(r)$ variable sin congelar en $r=a$).
   - Barrer $\epsilon \in [0, 1.5]$ y graficar $\sigma_{\max}(\epsilon)$. Reportar el resultado real, exista o no minimo en $\phi^{-2}$.
2. **Derivar el potencial regularizado de `M07`:**
   - Reemplazar el postulado de Plummer a mano por la solucion exacta de la ecuacion eliptica (Poisson/Helmholtz) para una fuente de volumen excluido de radio $r_0 = \sqrt{\Pi_c}$, y comparar su perfil asintotico con Plummer.
3. **Cerrar `M12` (Cosmologia):**
   - Redactar el manuscrito tecnico `M12/M12_cosmological_redshift.tex` documentando el ajuste real Pantheon+SH0ES (`M12/LIGHT2.py`, donde $\Lambda$CDM gana por $\Delta\mathrm{AIC} = 8.9$).
   - Evaluar cuantitativamente los 3 filtros criticos de cosmologia: dilatacion temporal $(1+z)$ en curvas de luz de SNIa, preservacion del espectro cuerpo negro del CMB y escala BAO.
4. **Derivar el flujo de fondo de `M10`:**
   - Investigar si el flujo radial $\mathbf{v}(r)$ y el flujo dipolar $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ pueden obtenerse como soluciones de contorno de las ecuaciones de fluido de `M00` en lugar de imponerse como hipotesis.

---

## Fase 4: Validacion formal (Lean 4) y verificacion simbolica (SymPy)

Objetivo: certificar formalmente los teoremas algebraicos/analiticos no triviales y automatizar pruebas dimensionales.

1. **Suite SymPy + pytest (`verification/`):**
   - Scripts automaticos que verifiquen algebra y dimensiones fisicas de las ecuaciones principales de `M01`, `M05`, `M06`, `M07`, `M08`, `M09`, `M13`.
2. **Proyecto Lean 4 + Mathlib (`formal/`):**
   - Instalar `elan` / `lake` e inicializar paquete Lean 4 con `Mathlib`.
   - Formalizar y verificar sin `sorry`:
     - `VSV/M13_Gruneisen.lean`: derivacion de $\Gamma_0(\beta, \widehat{\Pi})$ y teorema $\Gamma_0 > 0 \iff 0 \le \beta < (1-\widehat{\Pi})/(3+\widehat{\Pi})$ (corolario $\beta < 3/13$ para $\widehat{\Pi}=1/4$).
     - `VSV/M01_ExclusionFloor.lean`: minimizador unico de $\mathcal{J}[E_1,\dots,E_D,E_P]$ y $\Pi = 1/(D+1)$.
     - `VSV/M07_PlummerForce.lean`: maximo unico de $F(r) = G M_1 m_2 r / (r^2 + \Pi_c)^{3/2}$ en $r_* = \sqrt{\Pi_c/2}$ con $F(r_*) = \frac{2}{3\sqrt{3}}\frac{G M_1 m_2}{\Pi_c}$.
     - `VSV/M03_KeplerBound.lean`: cota aritmetica $1/4 < 1 - \pi/(3\sqrt{2}) < 1/3$.
