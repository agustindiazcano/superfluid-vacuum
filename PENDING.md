# PENDING.md: Lista de pendientes con semaforo

Estado de todas las tareas pendientes para llevar el programa VSV de borrador exploratorio a estandar publicable (arXiv / *Physical Review*).

Leyenda:
- 🔴 **Critico / Bloqueante:** contradicciones fisicas entre modulos o filtros experimentales obligatorios sin pasar.
- 🟡 **Importante / Desarrollo:** derivaciones desde primeros principios, benchmarks observacionales, solvers numericos y pruebas formales.
- 🟢 **Mejora / Higiene:** orden del repositorio, metadatos, compilacion PDF y limpieza menor.

---

## 🔴 Critico / Bloqueante (Filtro arXiv / Physical Review)

- [ ] **Migrar `M08` a Ruta B (metrica acustica 1PN) tras falsacion DE421** -> ver [`plans/EXEC_01_LONGITUDINAL_AND_PPN.md`](plans/EXEC_01_LONGITUDINAL_AND_PPN.md) y [`plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md`](plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md):
  - [x] **Falsacion numerica en JAX vs. NASA JPL DE421 (10 anos, 0p):** la fuerza radial $1/r^3$ de `M08` ($\gamma=1/6$) da `9,304.80 km` de error en Mercurio (peor que Newton `3,384.93 km`), mientras GR 1PN da `0.74 km`.
  - [ ] Reescribir `M08` adoptando Ruta B (geodesicas temporales de la metrica acustica 1PN de `M10`), eliminando el politropo $\gamma=1/6$ y cerrando la contradiccion $c_L = c/\sqrt{6}$ con `M09`.
  - [ ] Verificar $\gamma_{\mathrm{PPN}}, \beta_{\mathrm{PPN}}$ (Cassini/LLR) y Hulse-Taylor en la formulacion Ruta B.
- [ ] **Derivar el perfil de nucleo finito sin postular Plummer a mano (`M07` + `M00`)** -> ver [`plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md`](plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md):
  - [ ] Resolver la BVP no lineal de Euler-Lagrange de $\mathcal{U}(\rho) + \frac{\hbar^2}{8m^2\rho}|\nabla\rho|^2$ con `scipy.integrate.solve_bvp`.
  - [ ] Verificar si la cola asintotica es $1/r$ o exponencial (Yukawa) y acotar el error frente a Plummer.
- [ ] **Enfrentar los 3 filtros cosmologicos duros en `M12` (o pivotar a FLRW acustico)** -> ver [`plans/EXEC_04_COSMOLOGY_HARD_TESTS.md`](plans/EXEC_04_COSMOLOGY_HARD_TESTS.md):
  - [ ] Dilatacion temporal $(1+z)$ en curvas de luz de SNIa ($b = 1.00 \pm 0.01$, Blondin et al. 2008).
  - [ ] Espectro cuerpo negro del CMB (COBE/FIRAS, $\Delta I/I < 5\times 10^{-5}$).
  - [ ] Ajuste conjunto `Pantheon+ (STAT+SYS) + DESI DR1 BAO` y relacion de dualidad de Etherington.

---

## 🟡 Importante / Desarrollo

- [ ] **Implementar Sistema Solar VSV Ruta B (EIH 1PN + Luna + Yoshida + barrido $g_{\mathrm{cut}}$)** -> ver [`plans/NEXT_SESSION_PLAN.md`](plans/NEXT_SESSION_PLAN.md) y [`plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md`](plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md):
  - [ ] Agregar la Luna como cuerpo separado en `experiments/solar_system/solar_system_benchmark_jax.py` (para bajar error de la Tierra de `1,006 km` a `~1 km`).
  - [ ] Implementar EIH 1PN completo (`M10`) + nucleo `M07` + `VSV fluid+cutoff` (`M14`) con integrador simplectico Yoshida de 4to orden.
  - [ ] Barrer $g_{\mathrm{cut}} \in [10^{-9}, 10^{-5}]\,\mathrm{m/s^2}$ contra DE421 para fijar la cota observacional conjunta Sistema Solar + SPARC (y generar `.ipynb` para Colab GPU de 1,000 anos).
- [ ] **Formalizar y derivar los 3 nuevos teoremas candidatos:**
  - [ ] Teorema de no-go para fuerzas centrales $1/r^3$ en efemerides DE421 (`M08` + `formal/VSVFormal/M08_NoGoStatic.lean`).
  - [ ] Derivacion de `VSV fluid+cutoff` (`M14`) desde transicion de fase superfluido-normal por gradiente critico $g_{\mathrm{cut}}$.
  - [ ] Existencia de nucleo finito regular en la BVP no lineal de `M00`/`M07` (`EXEC_02`).
- [ ] **Completar benchmark galactico SPARC (`M14`) y extender a cumulos** -> ver [`plans/EXEC_03_SPARC_GALACTIC_BENCHMARK.md`](plans/EXEC_03_SPARC_GALACTIC_BENCHMARK.md) y [`plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md`](plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md):
  - [x] Benchmark justo global (`M14/sparc_benchmark.py`, 175 galaxias, 3389 puntos): `VSV fluid+cutoff` (2p global) supera a **$\Lambda$CDM Abundance Matching** ($\Delta\mathrm{BIC}=-543{,}920$, RMSE `22.81` vs `57.14 km/s`), supera a **MOND RAR** ($\Delta\mathrm{BIC}=-191.5$), y **pasa Cassini en Saturno** ($\Delta g = 3.44\times 10^{-39}\,\mathrm{m/s^2}$).
  - [ ] Derivar la ley `VSV fluid+cutoff` desde la accion de superfluido con gradiente critico (`M00`) y redactar el manuscrito `M14`.
  - [ ] Incorporar catalogo de cumulos de galaxias (Tian et al. 2020 / CLASH) para testear generalizacion a escala de cumulos.
- [ ] **Completar benchmarks del Sistema Solar (JAX/DE421) y masa galactica $z \le 5$ (JADES/COSMOSWeb)** -> ver [`plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md`](plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md):
  - [x] Corrido `experiments/solar_system/solar_system_benchmark_jax.py` contra NASA JPL DE421 (10 anos) -> falsado `M08` estatico (`9,304.80 km` vs GR 1PN `0.74 km`).
  - [x] Corrido `experiments/galactic_mass/cosmosweb_mass_benchmark.py` sobre 496,730 galaxias COSMOSWeb ($0.5 < z \le 5.0$, 50% holdout sin *leakage*): MAD `0.2089 dex` (5p OLS multibanda) y `0.2877 dex` (3p fisico + colores), guardado en `experiments/galactic_mass/results_summary.csv`.
  - [ ] Extender el estimador limpio de masa $z \le 5$ al catalogo local de JADES (`hlsp_jades_...fits`).
- [ ] **Ejecutar bateria ampliada de tests con datasets reales publicos** -> ver [`plans/EXPERIMENTS_AND_MATH_ROADMAP.md`](plans/EXPERIMENTS_AND_MATH_ROADMAP.md):
  - [ ] Cumulos de galaxias (CLASH / Tian et al. 2020 / HIFLUGCS) para `M14`.
  - [ ] Binarias abiertas (*Wide Binaries*, Gaia DR3: Chae 2023 / Banik et al. 2024) para acotar $g_{\mathrm{cut}}$ y EFE.
  - [ ] Lente gravitacional fuerte galactico (SLACS / BELLS) para acoplar `M10` + `M14`.
  - [ ] Timing de pulsares binarios (Doble Pulsar PSR J0737-3039 y Hulse-Taylor PSR B1913+16).
  - [ ] Ondas gravitacionales (GWTC-3 / GW170817: $|c_{\mathrm{GW}}-c|/c < 10^{-15}$ y memoria `M11`).
  - [ ] Galaxias enanas ultra-difusas (LITTLE THINGS / McConnachie) para *out-of-sample* de `M14` en $g_{\mathrm{bar}} \sim 10^{-12}\,\mathrm{m/s^2}$.
- [ ] **Verificar cotas de invariancia de Lorentz y principio de equivalencia debil:**
  - [ ] Dispersión de fotones de alta energia (Fermi-LAT GRB) en el sector transversal de `M00`/`M09`.
  - [ ] Universalidad de caida libre (MICROSCOPE $< 10^{-15}$) para la definicion $V_d = m/\rho_m$ en `M07`.
- [ ] **Resolver numericamente el problema espectral de `M05`:** programar el determinante corregido de Widnall-Tsai (y version con $\Omega(r)$ variable en `Dedalus`/`SciPy`) y graficar $\sigma_{\max}(\epsilon)$.
- [ ] **Escribir el manuscrito `M12/M12_cosmological_redshift.tex`:** una vez resuelto el criterio de aceptacion/pivote de `EXEC_04`.
- [ ] **Derivar los perfiles de flujo de `M10`:** intentar obtener $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ desde las ecuaciones dinamicas de `M00` en lugar de mantenerlos como hipotesis externas.
- [ ] **Extender pruebas formales en Lean 4 (`formal/`):** agregar `Mathlib` cuando se requiera analisis real continuo (`Real.sqrt`, `Real.pi`, derivadas); la base entera/racional exacta de `M01`, `M03`, `M07` y `M13` ya compila sin `sorry`.
- [ ] **Determinar pesos modales no lineales $A_{mk}$ en `M05/M05_appendix_helicity_variational.tex`:** paso pendiente para cerrar la formulacion variacional resonante.

---

## 🟢 Mejora / Higiene

- [x] **Sincronizados `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex` (v0.4):** eliminado $\phi$ de la ley macroscopica de fuerza, agregada cobertura de `M00`, `M12`-`M14`, `SymPy` y `Lean 4`, y marcado el DOI de Zenodo como `Reserved DOI`.
- [ ] **Recompilar PDFs desactualizados:** compilar PDFs actualizados de `VSV/`, `M00`, `M05`-`M11` y `M13` tras las ediciones v0.4.
- [x] **Corregido formato de titulos en `index.md`:** eliminados los `\textbf{` sin cerrar.
- [ ] **Configurar herramientas de coherencia de arboles de formulas y CI:**
  - [ ] GitHub Actions CI (`.github/workflows/verify.yml`) ejecutando `lake build` + `pytest verification/test_vsv_math.py` en cada commit.
  - [ ] Evaluar Lean 4 Blueprint (`leanblueprint` + `plasTeX`) o generador automatico Graphviz/Mermaid desde `\label`/`\ref`/`\cite` de `M00`-`M14`.
- [ ] **Limpiar guiones largos (`---`) restantes en prosa de `.tex` antiguos (`M01`-`M09`, `M11`):** alinearlos gradualmente con la regla de estilo de [`AGENTS.md`](AGENTS.md).
- [ ] **Mover scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) a `experiments/`:** ordenar la raiz del repositorio y actualizar las rutas en `AGENTS.md` y `README.md`.
