# PENDING.md: Lista de pendientes con semaforo

Estado de todas las tareas pendientes para llevar el programa VSV de borrador exploratorio a estandar publicable (arXiv / *Physical Review*).

Leyenda:
- 🔴 **Critico / Bloqueante:** contradicciones fisicas entre modulos o filtros experimentales obligatorios sin pasar.
- 🟡 **Importante / Desarrollo:** derivaciones desde primeros principios, benchmarks observacionales, solvers numericos y pruebas formales.
- 🟢 **Mejora / Higiene:** orden del repositorio, metadatos, compilacion PDF y limpieza menor.

---

## 🔴 Critico / Bloqueante (Filtro arXiv / Physical Review)

- [ ] **Hoja de ruta maestra `EXEC_08` (33 tareas, Gates 0-6):** ver [`plans/EXEC_08_MASTER_ROADMAP.md`](plans/EXEC_08_MASTER_ROADMAP.md) y [`plans/roadmap_manifest.json`](plans/roadmap_manifest.json). Estado al 2026-12-20:
  - [x] Gate 0 (higiene: cuarentena M04/M05, coincidencias retiradas, check `verification/test_doc_hygiene.py`).
  - [x] 3.1 No-go de espin 2 (`formal/VSVFormal/M00_Spin2NoGo.lean`, `verification/test_m00_dof.py`).
  - [x] Auditoria Gate 1 (`plans/AUDIT_01_M00_COHERENCE.md`): 1.1/1.3/1.4/1.5/1.6/5.2 Condicionales (1.5 y 1.6 corregidos: la prescripcion galileana irrotacional falla, pero M00 es elastico e invariante de Lorentz con $c_L = c$, y el rotlet transversal da la forma de Lense-Thirring).
  - [ ] 1. 🔴 **1.7** Ley de flujo de N cuerpos con $c_L = c$, sin terminos $\sqrt{M}$ y sin perder el lensing (cuello de botella del sector gravitatorio).
  - [ ] 2. 🔴 **3.3** Extension minima de espin 2 (la tetrada emergente es la unica candidata que pasa GW170817 sin ajuste fino).
  - [ ] 3. 🟡 **1.2** Bernoulli-Cassini y no-go del factor conforme en Lean.
  - [ ] 4. 🟡 **2.1** Ventana de $g_{cut}$ en 5-200 UA con reajuste de orbita (Saturno, Neptuno, Pluton, Pioneer, New Horizons) y senal Sedna/ETNOs.
  - [ ] 5. 🟡 **2.2** Solver QUMOND con EFE (DF2, DF4, enanas de M31); 2.3 binarias Gaia; 2.4 colas de marea de las Hyades/Praesepe.
  - [ ] 6. 🟢 Gate 4 (cumulos, tercer pico del CMB, H0/w(z), S8, JWST, bulk flows, Gibbs-Duhem del vacio) y Gate 5 (Eot-Wash/Casimir, espectroscopia, decoherencia, Hawking transplanckiano).
  - [ ] 7. ⚪ Gate 6: completar el scorecard (`plans/VSV_VS_GR_SCORECARD.md`) y dividir en 4 papers.

- [x] **Migrar `M08` a Ruta B (metrica acustica 1PN) tras falsacion DE421** (v0.6, 2026-12-20; queda abierto solo $\dot{P}_b$ de Hulse-Taylor) -> ver [`plans/EXEC_01_LONGITUDINAL_AND_PPN.md`](plans/EXEC_01_LONGITUDINAL_AND_PPN.md) y [`plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md`](plans/EXEC_06_SPARC_FAIR_AND_Z5_MASS.md):
  - [x] **Falsacion numerica en JAX vs. NASA JPL DE421 (10 anos, 0p):** la fuerza radial $1/r^3$ de `M08` ($\gamma=1/6$) da `9,304.80 km` de error en Mercurio (peor que Newton `3,384.93 km`), mientras GR 1PN da `0.74 km`.
  - [x] Reescrito `M08/M08_polytropic_perihelion.tex` (v0.6): teorema no-go para cierres radiales estaticos + geodesicas temporales de la metrica acustica de `M10`; eliminados $\gamma=1/6$ y $c_L = c/\sqrt{6}$. PDF compilado (6 pp).
  - [x] Verificados $\gamma_{\mathrm{PPN}} = \beta_{\mathrm{PPN}} = 1$, perihelio $42.98''$/siglo y nueva cota Cassini del factor conforme $|\eta| < 1.15\times 10^{-5}$ (`verification/test_ppn_m00.py`, 5 passed, agregado al CI).
  - [ ] Hulse-Taylor: calcular $\dot{P}_b$ con modo longitudinal con brecha ($m_L = 1/\xi_h$) y confirmar supresion de radiacion dipolar escalar.
  - [ ] Derivar el flujo PG $\mathbf{v}(r) \propto r^{-1/2}$ desde `M00` (hoy viola continuidad con $\rho$ uniforme: requiere sumidero distribuido).
- [ ] **Sector spin-2 ausente en `M00`** (ver [`plans/EXEC_07_COHERENCE_THEOREMS_PREDICTIONS.md`](plans/EXEC_07_COHERENCE_THEOREMS_PREDICTIONS.md) §3.6): sin el, no hay ondas gravitacionales tensoriales, formula de cuadrupolo (Hulse-Taylor) ni GW170817. Bloquea todo test de pulsares y GW.
- [ ] **Condicion Bernoulli-Cassini** (`M00` Remark consistency, `M08` Remark Bernoulli): justificar $\mu_m \propto \rho$ (velocidad de la luz independiente de la estratificacion) o aceptar $c_L \gtrsim 147\,c$ y revisar `M00_StabilityCausality.lean`.
- [ ] **`M14` como ecuacion de campo (QUMOND) con EFE:** hoy es algebraica e identica a MOND "simple" para $g \ll g_{\mathrm{cut}}$; re-correr DF2/DF4 y SPARC con la version de campo.
- [x] **Derivar el perfil de nucleo finito sin postular Plummer a mano (`M07` + `M00`)** -> ver [`plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md`](plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md):
  - [x] Resuelta la BVP no lineal (`verification/solve_m07_core_bvp.py`, `scipy.integrate.solve_bvp`) para $\beta \in [0, 0.22]$: confirma nucleo finito regular $f(0)^2 > 0.25$ y error relativo de Plummer `2.20%` en $\beta = 0.20$.
  - [x] Verificada cola asintotica estrictamente Yukawa ($k_{\mathrm{eff}} = 1.0000$, coincidiendo con `M02`); gravedad $1/r$ requiere modo hidrodinamico/acustico sin brecha de masa ($m_g = 0$).
- [x] **Enfrentar los 3 filtros cosmologicos duros en `M12` (pivote decidido a FLRW acustico)** -> ver [`plans/EXEC_04_COSMOLOGY_HARD_TESTS.md`](plans/EXEC_04_COSMOLOGY_HARD_TESTS.md) y `M12/test_cosmology_hard_filters.py`:
  - [ ] Dilatacion temporal SNIa: el `200.6 sigma` sale de dos valores de resumen escritos en el codigo; verificar con DES-SN5YR (White et al. 2024) incluyendo el error sistematico (KNOWN_ISSUES 1.2d, E3).
  - [x] Espectro de cuerpo negro de FIRAS: ajuste al monopolo publicado (`M12/firas_fit.py`, 43 puntos): $\chi^2 = 45/41$, $T = 2{,}7250$ K, luz cansada con $z < 3{,}3\times10^{-5}$ (KNOWN_ISSUES 1.2d, E2).
  - [x] Ajuste conjunto `Pantheon+ (STAT+SYS, 1590 SNIa) + DESI DR1 BAO (12 puntos)`: `VSV-beta` pierde por $\Delta\mathrm{AIC} = +1724.82$ (*tired light*) y $+176.55$ (metrico) frente a Flat $\Lambda$CDM / FLRW acustico.

---

## 🟡 Importante / Desarrollo

- [x] **Implementar Sistema Solar VSV Ruta B (EIH 1PN + Luna + Yoshida + barrido $g_{\mathrm{cut}}$)** -> ver [`plans/NEXT_SESSION_PLAN.md`](plans/NEXT_SESSION_PLAN.md):
  - [x] Agregada la Luna como cuerpo separado en `experiments/solar_system/solar_system_benchmark_jax.py` (error de la Tierra reducido de `1,006 km` a `3.77 km`).
  - [x] Implementado EIH 1PN completo (`M10`) + nucleo `M07` + `VSV fluid+cutoff` (`M14`) con Yoshida 4to orden (`|dE/E| = 2.22e-12`).
  - [x] Barrido $g_{\mathrm{cut}} \in [10^{-9}, 10^{-5}]\,\mathrm{m/s^2}$ contra DE421 (`experiments/solar_system/g_cut_sweep_de421.csv`): cota conjunta SPARC + DE421 + Cassini **$10^{-8} \lesssim g_{\mathrm{cut}} \le 5.6\times 10^{-7}\,\mathrm{m/s^2}$**; exportado Colab GPU notebook `experiments/solar_system/solar_system_vsv_colab.ipynb`.
- [x] **Formalizar y derivar los 3 nuevos teoremas candidatos:**
  - [x] Teorema de no-go para fuerzas centrales $1/r^3$ en efemerides DE421 (`formal/VSVFormal/M08_NoGoStatic.lean`, 0 `sorry`, `lake build` OK).
  - [x] Derivacion constitutiva de `VSV fluid+cutoff` (`M14/M14_superfluid_phase_cutoff.tex`) desde transicion superfluido-normal por gradiente critico $g_{\mathrm{cut}}$.
  - [x] Existencia de nucleo finito regular y cola Yukawa en la BVP no lineal de `M00`/`M07` (`verification/solve_m07_core_bvp.py`).
- [x] **Completar benchmark galactico SPARC (`M14`) y extender a cumulos:**
  - [x] Benchmark justo global (`M14/sparc_benchmark.py`, 175 galaxias, 3389 puntos): `VSV fluid+cutoff` supera a $\Lambda$CDM Abundance Matching ($\Delta\mathrm{BIC}=-543{,}920$) y a MOND RAR ($\Delta\mathrm{BIC}=-191.5$), y pasa Cassini.
  - [x] Redactado manuscrito base `M14/M14_superfluid_phase_cutoff.tex`.
  - [ ] Test de cumulos de galaxias (`M14/cluster_benchmark_clash.py`): el factor `2.73x` salia de 8 filas escritas a mano; rehacer con las 84 mediciones publicadas de CLASH (KNOWN_ISSUES 1.2d, E1).
- [x] **Completar benchmarks del Sistema Solar (JAX/DE421) y masa galactica $z \le 5$ (JADES/COSMOSWeb):**
  - [x] Corrido `experiments/solar_system/solar_system_benchmark_jax.py` contra DE421 (10 anos, Ruta B + barrido $g_{\mathrm{cut}}$).
  - [x] Corrido `experiments/galactic_mass/cosmosweb_mass_benchmark.py` sobre 496,730 galaxias COSMOSWeb (`experiments/galactic_mass/results_summary.csv`).
  - [x] Corrido `experiments/galactic_mass/jades_mass_benchmark.py` sobre 190,695 galaxias JADES GOODS-S v5.0 (`experiments/galactic_mass/jades_mass_summary.csv`).
- [x] **Auditoria de coherencia M00-M14 + VSV (2026-12-20):** corregidos `M00` (v0.2), `M08`, `M09`, `M10`, `M13`, `M14` (v0.2), `VSV` short/extended, README, AGENTS (regla de coherencia). Ver `plans/EXEC_07_COHERENCE_THEOREMS_PREDICTIONS.md`.
- [ ] **Teoremas candidatos de `EXEC_07` §3:** (1) Bernoulli-Cassini en Lean; (2) Friedmann desde Euler del flujo de Hubble; (3) existencia/unicidad QUMOND para `M14`; (5) no-go del factor conforme ($\rho\Gamma_0 = 2$ imposible para $\beta \ge 0$).
- [ ] Renombrar en `formal/VSVFormal/M00_YukawaSeparation.lean` "mass gap" -> "static screening" (la rama de Bogoliubov no tiene brecha).
- [ ] **Ejecutar bateria ampliada de tests con datasets reales publicos** (priorizada en `EXEC_07` §4: QUMOND+EFE, binarias Gaia DR3 El-Badry 2021, lensing KiDS-1000, ETNOs, superficie de velocidad cero) -> ver [`plans/EXPERIMENTS_AND_MATH_ROADMAP.md`](plans/EXPERIMENTS_AND_MATH_ROADMAP.md):
  - [ ] Cumulos de galaxias (CLASH / Tian et al. 2020 / HIFLUGCS) para `M14`.
  - [ ] Binarias abiertas (*Wide Binaries*, Gaia DR3: Chae 2023 / Banik et al. 2024) para testear la funcion "simple" + EFE (no acotan $g_{\mathrm{cut}}$: $g \sim 10^{-10} \ll g_{\mathrm{cut}}$).
  - [ ] Lente gravitacional fuerte galactico (SLACS / BELLS) para acoplar `M10` + `M14`.
  - [ ] Timing de pulsares binarios (Doble Pulsar PSR J0737-3039 y Hulse-Taylor PSR B1913+16).
  - [ ] Ondas gravitacionales (GWTC-3 / GW170817: $|c_{\mathrm{GW}}-c|/c < 10^{-15}$ y memoria `M11`).
  - [ ] Galaxias enanas ultra-difusas (LITTLE THINGS / McConnachie) para *out-of-sample* de `M14` en $g_{\mathrm{bar}} \sim 10^{-12}\,\mathrm{m/s^2}$.
- [ ] **Verificar cotas de invariancia de Lorentz y principio de equivalencia debil:**
  - [ ] Dispersión de fotones de alta energia (Fermi-LAT GRB) en el sector transversal de `M00`/`M09`.
  - [ ] Universalidad de caida libre (MICROSCOPE $< 10^{-15}$) para la definicion $V_d = m/\rho_m$ en `M07`.
- [ ] ⚪ *(rama exploratoria en cuarentena)* **Resolver numericamente el problema espectral de `M05`:** programar el determinante corregido de Widnall-Tsai (y version con $\Omega(r)$ variable en `Dedalus`/`SciPy`) y graficar $\sigma_{\max}(\epsilon)$.
- [ ] **Escribir el manuscrito `M12/M12_cosmological_redshift.tex`:** una vez resuelto el criterio de aceptacion/pivote de `EXEC_04`.
- [ ] **Derivar los perfiles de flujo de `M10`:** intentar obtener $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ desde las ecuaciones dinamicas de `M00` en lugar de mantenerlos como hipotesis externas.
- [ ] **Extender pruebas formales en Lean 4 (`formal/`):** agregar `Mathlib` cuando se requiera analisis real continuo (`Real.sqrt`, `Real.pi`, derivadas); la base entera/racional exacta de `M01`, `M03`, `M07` y `M13` ya compila sin `sorry`.
- [ ] ⚪ *(rama exploratoria en cuarentena)* **Determinar pesos modales no lineales $A_{mk}$ en `exploratory/disconnected_branches/M05/M05_appendix_helicity_variational.tex`:** paso pendiente para cerrar la formulacion variacional resonante.

---

## 🟢 Mejora / Higiene

- [x] **Sincronizados `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex` (v0.4):** eliminado $\phi$ de la ley macroscopica de fuerza, agregada cobertura de `M00`, `M12`-`M14`, `SymPy` y `Lean 4`, y marcado el DOI de Zenodo como `Reserved DOI`.
- [ ] **Recompilar PDFs desactualizados:** compilar PDFs actualizados de `VSV/`, `M00`, `M05`-`M11` y `M13` tras las ediciones v0.4.
- [x] **Corregido formato de titulos en `index.md`:** eliminados los `\textbf{` sin cerrar.
- [x] **Configurar herramientas de coherencia de arboles de formulas y CI:**
  - [x] GitHub Actions CI (`.github/workflows/verify.yml`) ejecutando `lake build` + `pytest verification/test_vsv_math.py` + `solve_m07_core_bvp.py` en cada commit.
  - [x] Generador automatico Mermaid (`verification/generate_dep_graph.py` -> `DEPENDENCY_GRAPH.md`) desde `\label`/`\ref`/citas de `M00`-`M14`, Lean 4 y `pytest`.
- [ ] **Limpiar guiones largos (`---`) restantes en prosa de `.tex` antiguos (`M01`-`M09`, `M11`):** alinearlos gradualmente con la regla de estilo de [`AGENTS.md`](AGENTS.md).
- [ ] **Mover scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) a `experiments/`:** ordenar la raiz del repositorio y actualizar las rutas en `AGENTS.md` y `README.md`.
