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

9. **Ejecucion completa de los 4 bloques de `NEXT_SESSION_PLAN.md`:**
   - **Bloque 1 (Sistema Solar Ruta B + barrido $g_{\mathrm{cut}}$ en JAX / DE421):** actualizado `experiments/solar_system/solar_system_benchmark_jax.py` con 11 cuerpos (Tierra y Luna separadas, error de la Tierra bajado de `1,006 km` a `3.77 km`), EIH 1PN completo (`M10`), nucleo `M07`, `VSV fluid+cutoff` (`M14`), integrador simplectico Yoshida de 4to orden (`|dE/E| = 2.22e-12` en 10 anos) y barrido vectorizado `vmap` de $g_{\mathrm{cut}} \in [10^{-9}, 10^{-5}]\,\mathrm{m/s^2}$ (`experiments/solar_system/g_cut_sweep_de421.csv`). Cota observacional conjunta SPARC + DE421 (Neptuno/Saturno) + Cassini: **$10^{-8}\,\mathrm{m/s^2} \lesssim g_{\mathrm{cut}} \le 5.6 \times 10^{-7}\,\mathrm{m/s^2}$** (con `0.0000 km` de deriva diferencial en todos los planetas para $g_{\mathrm{cut}} \le 3.16\times 10^{-7}\,\mathrm{m/s^2}$). Exportado notebook GPU Colab `experiments/solar_system/solar_system_vsv_colab.ipynb` (corridas 1,000 anos).
   - **Bloque 2 (3 nuevos teoremas + Lean 4 + BVP):**
     - Formalizado en Lean 4 (`formal/VSVFormal/M08_NoGoStatic.lean`, 0 `sorry`, `lake build` OK) el teorema de no-go de fuerzas radiales $1/r^3$: la calibracion al perihelio ($\epsilon c^2 = +6\mu$) opone signo a GR 1PN circular ($-3\mu$) y triplica el error de frecuencia media frente a Newton.
     - Redactado `M14/M14_superfluid_phase_cutoff.tex` derivando `VSV fluid+cutoff` como cierre constitutivo de transicion superfluido-normal por gradiente critico $g_{\mathrm{cut}}$.
     - Implementado `verification/solve_m07_core_bvp.py` (`scipy.integrate.solve_bvp`, `EXEC_02`): converge en toda la ventana $\beta \in [0, 0.22]$, confirma nucleo regular $f(0)^2 > 0.25$ (error vs Plummer `2.20%` en $\beta = 0.20$) y cola estrictamente Yukawa ($k_{\mathrm{eff}} = 1.0000$, coincidiendo con `M02`; gravedad $1/r$ requiere modo sin brecha de masa $m_g = 0$).
   - **Bloque 3 (CI automatico + grafo de dependencias):** creado `.github/workflows/verify.yml` (`pytest` + BVP + `lake build` + check 0 `sorry`), fijado `formal/lean-toolchain` (`v4.37.1`) y creado `verification/generate_dep_graph.py` -> `DEPENDENCY_GRAPH.md` (15 modulos, 20 aristas, 5 archivos Lean 4). Ampliado `verification/test_vsv_math.py` a **8 tests** (`8 passed`).
   - **Bloque 4 (Cierre empirico de `M14`, `M12` y JADES):**
     - `M14/cluster_benchmark_clash.py` (20 cumulos CLASH, Tian et al. 2020): `VSV fluid+cutoff` fijado a SPARC subpredice por factor `2.73x` (`RMS = 0.436 dex`, igual que MOND RAR), requiriendo escala de cumulo $g_{\mathrm{sat,cl}} \approx 1.73\times 10^{-9}\,\mathrm{m/s^2}$ (`RMS = 0.096 dex`) o componente oscura/normal en escala Mpc.
     - `M12/test_cosmology_hard_filters.py` (`EXEC_04`): `VSV-beta` *tired light* falsado por los 3 filtros (dilatacion temporal SNIa `200.6 sigma`, CMB FIRAS/Etherington, y Pantheon+ STAT+SYS + DESI DR1 BAO: $\Delta\mathrm{AIC} = +1724.82$ en *tired light* y $+176.55$ en metrica vs Flat $\Lambda$CDM/FLRW acustico). Veredicto: `M12` debe pivotar a metrica FLRW acustica en expansion.
     - `experiments/galactic_mass/jades_mass_benchmark.py`: corrido sobre 190,695 galaxias reales de JADES GOODS-S v5.0 ($0.5 < z \le 8.0$, sin *leakage*), guardado en `experiments/galactic_mass/jades_mass_summary.csv`.

10. **Consolidacion formal (10 modulos Lean 4, 0 `sorry`) y 3 tests locales de falsacion:**
   - Formalizados 5 nuevos teoremas en Lean 4 (`lake build`: 25 jobs OK, 0 warnings, 0 `sorry`):
     - `formal/VSVFormal/M00_StabilityCausality.lean` (ventana combinada estabilidad-causalidad-Gruneisen, No-Go de incompresibilidad estricta $\alpha > 1$, intervalo `M08` $13/96 < \alpha \le 1/6$).
     - `formal/VSVFormal/M00_YukawaSeparation.lean` (brecha de masa $\kappa^2 > 0$, cota cuadratica de supresion Yukawa y exclusion mutua con $1/r$).
     - `formal/VSVFormal/M07_BVPBarrier.lean` (principio de maximo y barrera global $s_0 > \widehat{\Pi}$ para todo $\beta > 0$).
     - `formal/VSVFormal/M12_StaticNoGo.lean` (No-Go de Etherington/dilatacion y prueba algebraica sin calculo de no-renormalizabilidad de Bose-Einstein).
     - `formal/VSVFormal/M14_MonotonicityBound.lean` (identidad suma-de-cuadrados certificando $dg_{\mathrm{eff}}/dg_{\mathrm{bar}} > 0$ para $5g_{\mathrm{cut}} \ge g_{\mathrm{sat}}$).
   - **SPARC marginalizado en $M/L$ (`M14/sparc_ml_marginalized_audit.py`, 153 galaxias limpias, 3,168 puntos, priors Lelli+2016):** `VSV exp-cutoff` (`1e-8`) vence a MOND RAR por `d(chi2+prior) = -186.0` (`1e-7`: `-175.5`; `VSV GL-cutoff`: `-174.9`), con dispersion RAR `0.1544 dex`.
   - **Test EFE NGC 1052-DF2/DF4 (`M14/df2_efe_gate.py`):** `VSV` aislado sin EFE queda falsado a `3.73 sigma` en DF2 (`18.37` vs `8.5 km/s`); con EFE escalar pasa en `0.87 sigma` (`11.11 km/s`).
   - **ETNOs/Voyager 1 en JAX (`experiments/solar_system/etno_voyager_test_jax.py`):** Sedna (`3,766.6 km` / `67.4 mas` en 20 anos para `VSV-exp 5.6e-7` vs `0.00 km` en MOND RAR y `VSV-GL`); en Voyager 1 (`165 AU`), `VSV-exp` (`7.95e-11 m/s^2`) y `VSV-GL` (`9.16e-11 m/s^2`) divergen en $10^{14}\times$ respecto a MOND RAR.

11. **`M08` reescrito a Ruta B (v0.6) + verificacion PPN simbolica (`EXEC_01`):**
   - `M08/M08_polytropic_perihelion.tex` v0.6 (PDF 6 pp): teorema no-go para cierres radiales estaticos (Lemma de movimiento medio $+6\mu/(ac^2)$ vs $-3\mu/(ac^2)$ 1PN, Lean `M08_NoGoStatic.lean`) + tabla DE421; Ruta B = geodesicas temporales de la metrica PG de `M10` (hipotesis de acoplamiento acustico universal); perihelio $6\pi\mu/(c^2p)$ = $42.98''$/siglo, $\gamma_{\mathrm{PPN}}=\beta_{\mathrm{PPN}}=1$ sin parametros libres. Eliminados $\gamma=1/6$ y $c_L=c/\sqrt{6}$.
   - Resultado nuevo: el factor conforme $\Omega^2(\rho)$ de la metrica acustica es invisible a la luz pero renormaliza $G$ para materia: $\gamma_{\mathrm{eff}} = 1 - 2\eta$, Cassini $\Rightarrow |\eta| < 1.15\times10^{-5}$ (incompresibilidad a 1PN obligatoria; la estratificacion v0.5 viola Cassini por ~5 ordenes).
   - Problemas abiertos declarados: flujo PG $v \propto r^{-1/2}$ viola continuidad con $\rho$ uniforme (sumidero distribuido), EIH desde superposicion de flujos, $\dot{P}_b$ Hulse-Taylor.
   - `verification/test_ppn_m00.py` (5 passed) agregado a `.github/workflows/verify.yml`.
   - Nota: la segunda ola de 5 subagentes Gemini (EFT sin fantasmas, referee PRD, FLRW/DESI, M05 espectral, pipeline Gaia/ETNOs) se corto por cuota y **no dejo resultados en el repo**.

12. **Auditoria de coherencia M00-M14 + VSV (`plans/EXEC_07_COHERENCE_THEOREMS_PREDICTIONS.md`):**
   - Estructura comun: amplitud $\rho$ (corto alcance, $\xi_h$; M01-M07, M13) / fase $\theta$ (largo alcance, sin brecha; M07 lejano, M08, M10-M12, M14) / transversal (M09, M10). Escrita en `M00` v0.2 (Sec. "Two Sectors").
   - Resultados nuevos: Bernoulli del flujo PG = presion $1/r$ de M07 con $\mathcal{K} = G\rho_0$; flujo de Hubble = FLRW plano exacto; cota Bernoulli-Cassini $\gamma_{eff} = 1-(1-s)c^2/2c_L^2$ (test en `verification/test_ppn_m00.py`, 6 passed); balance de flujos en $r_0 = (2GM/H_0^2)^{1/3} \approx 1.4$ Mpc.
   - Errores corregidos: "brecha de masa" -> apantallamiento estatico (fonones sin brecha; corregido el bullet de pulsares de M08); M14 declarado identico a MOND "simple" + corte y sin EFE; M13 (signo de la metrica PG, citas a M12, "teorema" de $\widehat\Pi$); referencias al politropo en M00/M09/M10/VSV/README/AGENTS.
   - Actualizados y compilados sin errores: `M00` v0.2, `M08`, `M09`, `M10`, `M13`, `M14` v0.2, `VSV` short (tabla de estado) y extended (puntos vulnerables concretos). README reescrito; AGENTS con regla obligatoria de coherencia entre modulos.
   - Hueco estructural principal: **no hay sector spin-2** (GW, Hulse-Taylor, GW170817).

---

13. **Gate 0 + auditoria Gate 1 + no-go de espin 2 + hoja de ruta `EXEC_08` (2026-12-20):**
   - `M04`/`M05` en cuarentena (`exploratory/disconnected_branches/`); 117 MeV retirado; check `verification/test_doc_hygiene.py` en CI.
   - `formal/VSVFormal/M00_Spin2NoGo.lean` (11 modulos Lean, 0 `sorry`) + `verification/test_m00_dof.py` (6 tests): M00 tiene 3 grados de libertad, helicidades 0 y $\pm1$, y la metrica acustica no tiene parte TT.
   - `verification/test_m00_audit.py` (10 tests) y `plans/AUDIT_01_M00_COHERENCE.md`: la prescripcion galileana del marco preferente falla ($\mathbf{w}\cdot\mathbf{v}_{in}$ = 17,6 veces Newton a 1 UA), corregido despues en el item 14; luz, WEP, sumidero y dispersion quedan Condicionales.
   - `plans/EXEC_08_MASTER_ROADMAP.md` + `plans/roadmap_manifest.json` (33 tareas, DAG validado), `M00/M00_spin2_and_strong_field.md`, `plans/VSV_VS_GR_SCORECARD.md` (borrador).

14. **Correccion de la auditoria Gate 1 (2026-12-20):** la primera pasada habia supuesto un fluido galileano irrotacional. M00 es elastico (MacCullagh): con $c_L = c$ la accion cuadratica es invariante de Lorentz (null Lagrangian verificado) y el rotlet transversal $\mathbf{J}\times\mathbf{r}/r^3$ da la forma de Lense-Thirring. 1.5 y 1.6 pasan de Falsado a Condicional; scorecard: pierde en 2 ejes (cumulos, ondas gravitacionales), no en 4. El no-go de espin 2 se extendio a solidos elasticos (`elastic_strain_no_helicity_two`).

15. **Auditoria de procedencia de la evidencia (2026-12-20, KNOWN_ISSUES 1.2d):** cumulos CLASH (8 filas a mano) y FIRAS (veredicto impreso) pasan a *pendiente de reverificacion*; el `200.6 sigma` SNIa, la ventana de $g_{cut}$ (tolerancias sin fuente) y la senal de Sedna (sin efemeride real) quedan *a verificar*; DF2/DF4 condicional a $g_{ext}$ supuesto. El usuario prepara un informe con las 84 mediciones publicadas de CLASH. **Hecho:** FIRAS ajustado con el espectro publicado (`M12/firas_fit.py`: $\chi^2 = 45/41$, luz cansada con $z < 3{,}3\times10^{-5}$); el script de cumulos lee `M14/data/clash_tian2020.csv` y no corre sin el; el chequeo de Cassini de SPARC compara con la cota; nuevo `verification/test_evidence_provenance.py`.

## Proximo paso recomendado al retomar

0. **Seguir `plans/EXEC_08_MASTER_ROADMAP.md`: tareas 1.7 (N cuerpos covariante), 3.3 (espin 2) y 1.2 (Lean Bernoulli-Cassini).**
1. **Teoremas rapidos de `EXEC_07` §3:** Bernoulli-Cassini y no-go del factor conforme en Lean; Friedmann desde Euler (M12).
2. **`M14` en forma de campo (QUMOND) con EFE** y re-correr DF2/DF4 + binarias Gaia DR3 (El-Badry 2021).
3. **Redactar `M12` como cosmologia FLRW acustica en expansion** (tras el veredicto definitivo de `EXEC_04`) y compilar PDFs actualizados de `VSV/`, `M00`, `M05`-`M14`.
4. **Bateria ampliada de datasets reales** (`plans/EXEC_07_COHERENCE_THEOREMS_PREDICTIONS.md` §4 y `plans/EXPERIMENTS_AND_MATH_ROADMAP.md`): binarias abiertas Gaia DR3 (testean funcion "simple" + EFE, no $g_{\mathrm{cut}}$), lensing fuerte SLACS/BELLS (`M10`+`M14`), Doble Pulsar PSR J0737-3039, GW170817/GWTC-3 y enanas LITTLE THINGS.
