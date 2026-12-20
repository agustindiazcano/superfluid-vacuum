# LAST_CONTEXT.md: Ultimo estado y resumen de sesion

Archivo de continuidad para retomar el trabajo en cualquier sesion nueva sin perder contexto.

- **Fecha:** 2026-12-20
- **Repositorio remoto:** `https://github.com/agustindiazcano/superfluid-vacuum` (rama `main`)
- **Carpeta local:** `C:\projects\papers\zenodo\physics\volumetric-superfluid-dynamics-v0.1`
- **Entorno instalado:** Python 3.12 (`pytest`, `sympy`, `scipy`, `numpy`), Lean `4.37.1` (`elan 4.5.0`, `lake 5.0.0` en `C:\Users\agusd\.elan\bin`).

---

## Que se hizo en la ultima sesion

1. **Correccion matematica de `M05` (`M05/M05_hollow_core_spectral.tex`):**
   - Corregido el error dimensional de Ec. (14) y matriz de contorno `M` (Ec. 16): $\chi = 2mV_0/(a^2\Omega_a)$ ($[\mathrm{m}^{-1}]$) y factor de Rayleigh adimensional $\Lambda_a = 1 - 2V_0^2/(a^2\Omega_a^2)$.
2. **Esqueleto unificado `M00` (`M00/M00_unified_effective_action.tex`):**
   - Creado `M00` con un unico Lagrangiano efectivo que combina elasticidad rotacional tipo MacCullagh, potencial de exclusion $\mathcal{U}(\rho)$ ($\widehat{\Pi}=1/4$) y presion cuantica de Madelung, derivando por descomposicion de Helmholtz tanto Maxwell en vacio (`M09`) como Bogoliubov + ventana de Gruneisen $0 \le \beta < 3/13$ (`M13`).
3. **Suite de verificacion simbolica y numerica (`verification/test_vsv_math.py`):**
   - Creados 6 tests automatizados con `SymPy` + `SciPy` cubriendo `M01`, `M03`, `M05`, `M07`, `M08` y `M13` (`python -m pytest verification/test_vsv_math.py -v` -> **6 passed**).
4. **Instalacion de Lean 4 y formalizacion (`formal/`):**
   - Instalado Lean `4.37.1` + `lake 5.0.0` via `elan`.
   - Creado el paquete `formal/` (`VSVFormal`) con 4 modulos compilados con `lake build` sin errores, sin warnings y sin `sorry`:
     - `VSVFormal/M01_ExclusionFloor.lean` (unicidad del minimizador de `imbalance` y $\Pi = 1/(D+1)$).
     - `VSVFormal/M03_KeplerBound.lean` (cota $1/4 < 1 - \pi/(3\sqrt{2}) < 1/3$ bajo cotas certificadas).
     - `VSVFormal/M07_PlummerPeak.lean` (signo de la derivada e identidad exacta $27 \Pi_c^2 r_*^2 = 4(r_*^2+\Pi_c)^3$).
     - `VSVFormal/M13_GruneisenSign.lean` (equivalencia universal de signo de $\Gamma_0$ y ventana 3D $\beta < 3/13$).
5. **Gobernanza y planes de ejecucion (estandar arXiv / PRD):**
   - Agregada seccion `0` en `AGENTS.md` obligando a leer siempre `LAST_CONTEXT.md`, `PENDING.md` y documentos citados al iniciar cada sesion, y documentado el stack Lean 4 / SymPy / JAX / Dedalus.
   - Creada la carpeta `plans/` con 4 planes ejecutables con criterios explicitos de aceptacion y falsacion:
     - `plans/EXEC_01_LONGITUDINAL_AND_PPN.md` (tension $c_L$, Cassini PPN, Hulse-Taylor).
     - `plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md` (derivar nucleo finito via BVP de `M00` sin postular Plummer).
     - `plans/EXEC_03_SPARC_GALACTIC_BENCHMARK.md` (benchmark galactico sobre SPARC vs. MOND y NFW -> candidato `M14`).
     - `plans/EXEC_04_COSMOLOGY_HARD_TESTS.md` (dilatacion temporal SNIa, CMB FIRAS, DESI BAO -> aceptar o pivotar `M12`).
   - Actualizado `PENDING.md` integrando todos los bloqueantes de nivel arXiv/PRD.

6. **Auditoria de 6 repositorios locales e importacion de SPARC (`M14`):**
   - Auditadas 6 carpetas externas (`phi-attractor`, `cosmic-fluid-mass-estimator` [vacio], `mass`, `voids`, `superfluid_theory`, `astrophysics-data-simulations`). Descartados scripts con *data leakage* (`sparc_mass15/17.py` que usaban `mass_log` dentro de la prediccion) y archivos pesados (8.99 GB FITS).
   - Importado el catalogo real completo **SPARC** (176 archivos, 194 KB) a `M14/SPARC_MassModels/` y creado [`M14/sparc_benchmark.py`](M14/sparc_benchmark.py).
   - Resultados reales sobre 175 galaxias (3389 puntos radiales, 1 parametro global, cero halos de materia oscura):
     - Newton (bariones): `chi2/dof = 188.55`, `RMSE = 58.62 km/s`, `RAR = 0.3087 dex`.
     - MOND RAR (1p, $a_0 = 1.213\times 10^{-10}\,\mathrm{m/s^2}$): `chi2/dof = 20.67`, `RMSE = 22.83 km/s`, `RAR = 0.1960 dex`, `BIC = 70033.5`.
     - VSV saturacion (1p, $g_{\mathrm{sat}} = 1.173\times 10^{-10}\,\mathrm{m/s^2}$): `chi2/dof = 20.61`, `RMSE = 22.81 km/s`, `RAR = 0.1955 dex`, `BIC = 69834.1` ($\Delta\mathrm{BIC} = -199.4$ frente a MOND RAR).
     - BTFR (`Table1.mrt`, 87 galaxias Q=1): pendiente `0.2598 +/- 0.0081`, `R = 0.9614`.
     - Alerta fisica registrada: la ley simple $g(g-g_{\mathrm{bar}})=g_{\mathrm{bar}}g_{\mathrm{sat}}$ deja $\Delta g/g \approx 2\times 10^{-8}$ en 1 AU y $\Delta g \approx 10^{-10}\,\mathrm{m/s^2}$ en Saturno (tensa cotas de Cassini; requiere interpolacion de corte mas rapido en $g \gg g_{\mathrm{sat}}$).

7. **Sincronizacion de `VSV/` (v0.4) y benchmarks limpios (`EXEC_05`):**
   - Actualizados `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex` a v0.4: eliminado $\phi$ de la fuerza macroscopica, agregada cobertura de `M00`, `M12`-`M14`, `SymPy` y `Lean 4`, DOI marcado como `Reserved DOI`, y limpiados guiones largos y `honesty`.
   - Auditado `VLU_test05/galactic_engine.py`: generaba datos sinteticos (*mock*) desde su propia formula VL para compararse contra MOND/LCDM; descartado frente al benchmark real SPARC de `M14`.
   - Agregados `*.fits` y `*.bsp` a `.gitignore`, y creados `experiments/solar_system/solar_system_benchmark_jax.py` (0 parametros por planeta contra NASA JPL DE421), `experiments/galactic_mass/cosmosweb_mass_benchmark.py` (split 50/50 sin *data leakage*) y `plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md`.

8. **Ejecucion de los 3 benchmarks reales (`EXEC_06`):**
   - **SPARC justo (`M14/sparc_benchmark.py`, 175 galaxias, 3389 puntos):** `VSV fluid+cutoff` (2p global) logra `RMSE = 22.81 km/s`, `RAR = 0.1955 dex`, `BIC = 69842.0` -> supera a $\Lambda$CDM Abundance Matching ($\Delta\mathrm{BIC} = -543{,}920$) y a MOND RAR ($\Delta\mathrm{BIC} = -191.5$), y **pasa Cassini en Saturno** ($\Delta g = 3.44\times 10^{-39}\,\mathrm{m/s^2}$).
   - **COSMOSWeb JWST ($0.5 < z \le 5.0$, 496,730 galaxias, 50% holdout sin *leakage*):** guardado en `experiments/galactic_mass/results_summary.csv`; con colores JWST baja a `MAD = 0.2089 dex` (5p) y `0.2877 dex` (3p).
   - **Sistema Solar JAX vs. NASA JPL DE421 (10 anos, 0p/planeta):** GR 1PN da `0.74 km` en Mercurio; Newton `3,384.93 km`; **VSV `M08` ($\gamma=1/6$, $1/r^3$ estatico) da `9,304.80 km` (falsado)**, confirmando que la unica via coherente es Ruta B (`M10` metrica acustica 1PN), lo que tambien resuelve la contradiccion $c_L$ con `M09`.

---

## Proximo paso recomendado al retomar

Seguir directamente [`plans/NEXT_SESSION_PLAN.md`](plans/NEXT_SESSION_PLAN.md):
1. **Bloque 1:** implementar Sistema Solar VSV Ruta B (Luna + EIH 1PN completo + Yoshida 4to orden + barrido de $g_{\mathrm{cut}}$ contra NASA JPL DE421 + notebook Colab GPU).
2. **Bloque 2:** formalizar el teorema de no-go de `M08` en Lean 4, derivar `VSV fluid+cutoff` desde transicion superfluido-normal y correr la BVP no lineal de `M00`/`M07` (`EXEC_02`).
3. **Bloque 3:** configurar GitHub Actions CI (`lake build` + `pytest`) y grafo de dependencias (`leanblueprint` / Mermaid).
4. **Bloque 4:** test de cumulos de galaxias (CLASH/Tian 2020) para `M14`, filtros cosmologicos duros (`EXEC_04`) para `M12`, y bateria ampliada de datasets publicos en [`plans/EXPERIMENTS_AND_MATH_ROADMAP.md`](plans/EXPERIMENTS_AND_MATH_ROADMAP.md) (Gaia DR3 wide binaries, SLACS/BELLS, Doble Pulsar, GWTC-3, LITTLE THINGS).
