# EXPERIMENTS_AND_MATH_ROADMAP.md: Catalogo de matematica nueva y experimentos con datasets reales

Documento de referencia con los desarrollos matematicos, tests observacionales con datos publicos reales y experimentos analogicos de laboratorio propuestos para validar o falsar el programa VSV (`M00`-`M14`).

---

## 1. Desarrollos matematicos prioritarios

1. **Accion de transicion superfluido-normal (`M00` -> `M14`):**
   - Formular un parametro de orden complejo $\psi = \sqrt{\rho}\,e^{i\theta}$ con accion efectiva $P(X)$ ($X = \mu_{\mathrm{chem}} - \Phi - \frac{1}{2}|\nabla\theta|^2$) y temperatura/gradiente critico $g_{\mathrm{cut}}$ donde se rompe el condensado superfluido.
   - **Objetivo:** derivar el corte `VSV fluid+cutoff` ($\exp(-g_{\mathrm{bar}}/g_{\mathrm{cut}})$) desde una ecuacion de estado fisica que explique simultaneamente SPARC y Cassini.

2. **Teorema de no-go orbital 1PN (`M08` + `formal/VSVFormal/M08_NoGoStatic.lean`):**
   - Demostrar analiticamente y formalizar en Lean 4 que cualquier perturbacion puramente radial $+\epsilon_m GMm/r^3$ fijada para dar $43''$/siglo en Mercurio ($\epsilon_m = 6GM/c^2$) desplaza la frecuencia media orbital por $\Delta n/n \sim 3GM/(ac^2)$, violando DE421 y obligando a terminos dependientes de velocidad (metrica acustica 1PN de `M10`).

3. **Solucion BVP no lineal del nucleo finito (`M00`/`M07` -> `EXEC_02`):**
   - Resolver $-\frac{\hbar^2}{2m^2}\nabla^2 f + f\,\mathcal{U}'(\rho_0 f^2) = \mu f$ con `scipy.integrate.solve_bvp`.
   - **Objetivo:** verificar existencia de nucleo regular (sin singularidad por la barrera $1/(\rho-\widehat{\Pi}\rho_0)^2$) y determinar si la cola asintotica es $1/r$ o exponencial (Yukawa).

4. **ODE espectral completa de `M05` sin congelamiento (`Dedalus`):**
   - Reemplazar $\Omega(r) \mapsto \Omega_a$ por la ecuacion completa de Howard-Gupta / Rayleigh con coeficientes variables mediante colocacion espectral de Chebyshev para el vortice hueco anular.

5. **Metrica acustica FLRW en expansion (`M12`):**
   - Derivar $H(z)$ y $D_L(z)$ desde un flujo de Hubble radial $\mathbf{v}_0 = H(t)\mathbf{r}$ del superfluido.
   - **Objetivo:** satisfacer automaticamente la dilatacion temporal $(1+z)$ en SNIa, el espectro cuerpo negro del CMB (FIRAS) y la relacion de dualidad de Etherington, a diferencia del *tired light* estatico.

---

## 2. Experimentos con datasets reales publicos

| # | Experimento / Escala | Dataset publico real | Que prueba / falsifica en VSV | Modulo |
| :---: | :--- | :--- | :--- | :---: |
| 1 | **Cumulos de galaxias** | CLASH / Tian et al. (2020) / HIFLUGCS (Rayos X + lensing) | Prueba decisiva frente a MOND (MOND falla por factor $\sim 2$ en cumulos; evalua si la fase normal/termica del superfluido cierra la brecha). | `M14` |
| 2 | **Binarias abiertas (*Wide Binaries*)** | Gaia DR3 (Chae 2023 / Banik et al. 2024) | Regimen $g \sim 10^{-10}\,\mathrm{m/s^2}$ en la Via Lactea. Testea $g_{\mathrm{cut}}$ y el *External Field Effect* (EFE) del fluido galactico. | `M14` |
| 3 | **Lente gravitacional fuerte galactico** | SLACS / BELLS (Bolton et al.) | Acopla metrica acustica (`M10`) con perfil galactico (`M14`) para predecir radios de Einstein $\theta_E$ y medir $\gamma_{\mathrm{PPN}}$ a escala galactica. | `M10` + `M14` |
| 4 | **Timing de pulsares binarios** | Doble Pulsar PSR J0737-3039 y Hulse-Taylor PSR B1913+16 | Acota al $0.01\%$ cualquier radiacion escalar longitudinal (`M00`/`M08`) y precesion en campo fuerte (`M10`). | `M00` + `M10` |
| 5 | **Cosmologia conjunta** | Pantheon+SH0ES + DESI DR1 BAO + Planck 2018 (CMB) | Extiende `M12/LIGHT2.py` para testear si FLRW acustico (o VSV-$\beta$) sobrevive al sumar escalas BAO y primer pico del CMB. | `M12` |
| 6 | **Ondas gravitacionales** | GWTC-3 (GWOSC, LIGO/Virgo/KAGRA; GW170817) | Impone $|c_{\mathrm{GW}} - c|/c < 10^{-15}$ sobre los modulos elasticos de `M00`/`M09` y acota memoria gravitacional (`M11`). | `M00` + `M11` |
| 7 | **Galaxias enanas ultra-difusas** | LITTLE THINGS / McConnachie (satelites Via Lactea) | Generalizacion *out-of-sample* de `M14` en el extremo de aceleraciones mas bajas ($g_{\mathrm{bar}} \sim 10^{-12}\,\mathrm{m/s^2}$). | `M14` |
| 8 | **Efemerides Sistema Solar exterior** | NASA JPL DE421 (`de421.bsp`) + Cassini | Barrido de $g_{\mathrm{cut}} \in [10^{-9}, 10^{-5}]\,\mathrm{m/s^2}$ con EIH 1PN + Luna + Yoshida 4to orden (`EXEC_05`). | `M07` + `M10` + `M14` |
| 9 | **Masa fotometrica JWST ($z \le 5$)** | COSMOSWeb + JADES GOODS-S (FITS locales) | Benchmark limpio (sin *data leakage*) con colores JWST (`F277W-F444W`, `F150W-F277W`). | `experiments/` |

---

## 3. Experimentos analogicos de laboratorio y aplicaciones colaterales

1. **Superfluidos de laboratorio ($^4\text{He}$, BEC de sodio/rubidio, superfluidos de luz en cavidades):**
   - Medir inestabilidad espectral de vortices huecos anulares (`M05`) y verificar si un defecto de presion en un BEC con $0 \le \beta < 3/13$ produce niveles ligados acusticos tipo `M13`.
2. **Transferencia tecnologica directa (independiente de la ontologia del vacio):**
   - La matematica de vortices huecos, inestabilidades de Widnall-Tsai/Rayleigh-Taylor, presion cuantica de Madelung y colapso de burbujas (`M05`, `M00`, `test.py` en JAX) aplica directamente a **fusion por confinamiento inercial (ICF)**, hidrodinamica de plasmas densos y cavitacion acustica en liquidos reales.
3. **Limites energeticos claros (no especulativos):**
   - En `M00`/`M13`, $\rho = \rho_0$ es el minimo de energia de $\mathcal{U}(\rho)$ (*ground state*); no existe extraccion neta de energia del vacio por cavitacion, y perturbar no linealmente un sustrato con escala $\sqrt{\Pi_c} \sim 2\times 10^{-16}\,\mathrm{m}$ requiere densidades de energia de escala nuclear / limite de Schwinger ($E_S \sim 1.3\times 10^{18}\,\mathrm{V/m}$).
