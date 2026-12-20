# AGENTS.md: Volumetric Superfluid Vacuum (VSV)

Guia de contexto rapido, estructura y flujo de trabajo para agentes de IA y colaboradores en este repositorio.

---

## 0. Lectura obligatoria al iniciar CADA sesion

Antes de responder, proponer cambios o editar cualquier archivo, todo agente **debe leer siempre**:

1. [`LAST_CONTEXT.md`](LAST_CONTEXT.md): estado exacto del ultimo cierre, commits recientes y proximo paso.
2. [`PENDING.md`](PENDING.md): lista priorizada con semaforo (🔴/🟡/🟢) de lo que falta hacer.
3. Los documentos citados o relevantes para la tarea actual: [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md), [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), [`PLAN.md`](PLAN.md), [`index.md`](index.md) y los `.tex`/scripts afectados.

Al finalizar cada avance significativo, actualizar [`LAST_CONTEXT.md`](LAST_CONTEXT.md) y [`PENDING.md`](PENDING.md) antes de commitear.

---

## 1. Contexto simplificado del proyecto

**Volumetric Superfluid Vacuum (VSV)** es un programa de investigacion independiente (en desarrollo, no una teoria cerrada ni validada) que explora si fenomenos de gravedad, materia localizada, propagacion electromagnetica, cuantizacion efectiva y cosmologia pueden modelarse como distintos regimenes de un unico sustrato fisico: un **medio superfluido saturado con piso de incompresibilidad volumetrica** ($\widehat{\Pi} = 1/(D+1)$, con $\widehat{\Pi} = 1/4$ en $D=3$).

- **Autores y metadatos oficiales (verificar siempre en todo `.tex`):**
  - **Agustin Diaz-Cano**, Universidad Tecnologica Nacional (UTN), ORCID: `0009-0001-4336-490X`
  - **Lucas Benjamin Diaz-Cano** (o *Lucas Diaz-Cano*), Independent Researcher, ORCID: `0009-0003-9321-9334`
- **Principio rector:** lenguaje tecnico frio, separacion estricta entre *ontologia*, *definicion*, *ansatz*, *cierre constitutivo*, *proposicion condicional*, *ajuste empirico* y *resultado validado*. Nunca presentar un ajuste o una identidad circular como derivacion desde primeros principios.

---

## 2. Reglas de estilo y redaccion (prohibiciones estrictas)

Estas reglas aplican a todos los `.tex`, `.md`, commits y respuestas tecnicas dentro del repositorio:

1. **Prohibido usar adjetivos de IA sin sentido o relleno retorico:** nada de *flawlessly*, *profound*, *monumental*, *elegant*, *seamlessly*, *revolutionary*, *irrefutable*, *remarkable*, *groundbreaking*, *decisively*, *demystified*, ni equivalentes en espanol.
2. **Prohibido inflar texto o inflar *claims*:** no rellenar parrafos para hacer bulto, no envolver algebra trivial en entornos `Theorem` si es una sustitucion directa, y no afirmar alcances que las ecuaciones no prueban.
3. **Prohibido usar `honest`, `honestly` (ni `honesto`, `honestamente`, `honestidad`):** el rigor se demuestra etiquetando hipotesis y errores con precision, no declarando que el texto es "honesto".
4. **Prohibido usar el guion largo de IA (`—`):** no usar em-dash (`—` en texto/Markdown ni `---` como muletilla estilistica en prosa). Usar comas, parentesis, dos puntos o punto y seguido.

---

## 3. Documentacion clave del repositorio

Leer antes de editar o redactar cualquier documento:

- [`README.md`](README.md): resumen publico del programa, estructura actual y limites.
- [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md): reglas metodologicas obligatorias (18 reglas: parsimonia, falsabilidad, etiquetado de claims).
- [`PLAN.md`](PLAN.md): hoja de ruta tecnica en 4 fases (correcciones, accion unificada M00, derivaciones numericas, validacion Lean 4 / SymPy).
- [`plans/`](plans/): planes de ejecucion detallados (`EXEC_01` a `EXEC_07`; `EXEC_07` = auditoria de coherencia, teoremas candidatos y experimentos predictivos), [`plans/NEXT_SESSION_PLAN.md`](plans/NEXT_SESSION_PLAN.md) y [`plans/EXPERIMENTS_AND_MATH_ROADMAP.md`](plans/EXPERIMENTS_AND_MATH_ROADMAP.md).
- [`PENDING.md`](PENDING.md): lista priorizada con semaforo (🔴/🟡/🟢) de todo lo pendiente.
- [`LAST_CONTEXT.md`](LAST_CONTEXT.md): resumen del ultimo estado y punto de partida para retomar sesiones.
- [`index.md`](index.md): indice con resumenes/abstracts de `VSV` y la serie `M01`-`M13`.
- [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md): registro tecnico de contradicciones fisicas abiertas, errores matematicos, resultados de Pantheon+ y pendientes de higiene.
- [`CITATION.cff`](CITATION.cff): metadatos de citacion del repositorio.

---

## 4. Estructura y arbol del proyecto

```text
superfluid-vacuum/
├── AGENTS.md                           # Contexto, reglas de estilo y flujo de commits
├── README.md                           # Presentacion general del programa VSV
├── RESEARCH_PROTOCOL.md                # Protocolo metodologico (18 reglas)
├── PLAN.md                             # Hoja de ruta tecnica (4 fases)
├── PENDING.md                          # Lista de pendientes con semaforo
├── LAST_CONTEXT.md                     # Ultimo contexto y estado para retomar
├── KNOWN_ISSUES.md                     # Fallos conocidos, tensiones fisicas y pendientes
├── index.md                            # Resumenes de cada modulo M
├── CITATION.cff / LICENSE              # Citacion y licencia
├── .gitignore                          # Exclusiones de auxiliares LaTeX y cache Python
├── extract_info.py                     # Utilidad para extraer abstracts a index.md
├── bottle.py, bottle2.py, test.py      # Scripts de simulacion / prototipos numericos (videos .mp4 ignorados en git)
│
├── VSV/                                # Registros conceptuales de prior-art
│   ├── vsv_foundations_short.tex/.pdf
│   └── vsv_foundations_extended.tex/.pdf
│
├── M00/                                # M00: Accion efectiva unificada (sectores amplitud/fase/transversal)
│   └── M00_unified_effective_action.tex
├── M01/M01_v01/                        # M01: Piso de exclusion (D+1 sectores)
│   └── M01_exclusion_floor_v01.tex/.pdf
├── M02/                                # M02: Apantallamiento Yukawa (lambda = l0*sqrt(D+1))
│   └── M02_dimensional_screening.tex/.pdf
├── M03/                                # M03: Cota geometrica de Kepler/Hales
│   └── M03_kepler_void_fraction.tex/.pdf
├── M04/                                # M04: Ansatz diofantico no-resonante en T^2
│   └── M04_diophantine-vortex-nonresonance.tex/.pdf
├── M05/                                # M05: Estabilidad espectral de vortice hueco
│   ├── M05_hollow_core_spectral.tex
│   ├── M05_appendix_helicity_variational.tex
│   └── M05_utils.tex
├── M06/                                # M06: Ley de interaccion por presion y limite de contacto
│   └── M06_pressure_interaction_law.tex
├── M07/                                # M07: Potencial de Plummer y recuperacion newtoniana
│   └── M07_regularized_pressure_potential.tex
├── M08/                                # M08: No-go politropo estatico + perihelio por geodesicas acusticas (Ruta B)
│   └── M08_polytropic_perihelion.tex
├── M09/                                # M09: Sector transversal tipo MacCullagh (Maxwell)
│   └── M09_transverse_maxwell_recovery.tex
├── M10/                                # M10: Metrica acustica, lensing y frame-dragging
│   └── M10_acoustic_metric_lensing.tex
├── M11/                                # M11: Memoria gravitacional y simetria BMS
│   └── M11_gravitational_memory.tex
├── M12/                                # M12: Filtros cosmologicos duros (tired light falsado -> FLRW acustico)
│   ├── test_cosmology_hard_filters.py  # SNIa time dilation, CMB/Etherington, Pantheon+ + DESI BAO
│   ├── LIGHT2.py                       # Ajuste Pantheon+ historico (covarianza STAT+SYS)
│   ├── light3.py                       # Script auxiliar
│   ├── Pantheon+SH0ES.dat / .cov       # Dataset real Pantheon+ (cov ~33 MB)
│   └── M12_pantheon_fit_v*.png         # Graficos de resultados (ultimo: v4)
├── M13/                                # M13: Cuantizacion emergente y EoS explicita
│   └── M13_emergent_quantization.tex
├── M14/                                # M14: Cierre superfluido-normal (fluid+cutoff)
│   ├── M14_superfluid_phase_cutoff.tex # Manuscrito
│   ├── sparc_benchmark.py              # SPARC 175 galaxias; sparc_ml_marginalized_audit.py (M/L)
│   ├── cluster_benchmark_clash.py      # CLASH 20 cumulos; df2_efe_gate.py (EFE)
│   └── SPARC_MassModels/               # Catalogo real SPARC (Table1.mrt + 175 *_rotmod.dat)
├── verification/                       # pytest: test_vsv_math.py, test_ppn_m00.py; solve_m07_core_bvp.py
├── experiments/                        # JAX Sistema Solar (DE421), ETNO/Voyager, COSMOSWeb/JADES
├── plans/                              # Planes de ejecucion detallada (EXEC_01 a EXEC_07)
└── formal/                             # Lean 4 (VSVFormal, 10 modulos, 0 sorry, lake build)
```

---

## 4.1 Stack de verificacion y simulacion

- **Pruebas formales:** Lean 4 (`elan` / `lake`) en `formal/` para certificar teoremas algebraicos, de signo, cotas y optimizacion (`M00`, `M01`, `M03`, `M07`, `M08`, `M12`, `M13`, `M14`; 10 modulos).
- **Verificacion simbolica y dimensional:** Python + `SymPy` + `pytest` (en `verification/`).
- **PDEs y estabilidad espectral:** `JAX` (DNS en `test.py`) y `Dedalus` (autovalores Chebyshev para `M05`).
- **Fits empiricos:** `SciPy` / `emcee` sobre datasets reales (`Pantheon+SH0ES` + `DESI DR1 BAO` en `M12`, `SPARC` + `CLASH` en `M14`, `DE421` en `experiments/solar_system/`).

---

## 5. Catalogo de documentos (`VSV` y serie `M`)

| Modulo | Archivo principal | Titulo | Estado |
| :--- | :--- | :--- | :--- |
| **VSV (short)** | [`VSV/vsv_foundations_short.tex`](VSV/vsv_foundations_short.tex) | *Volumetric Superfluid Vacuum (VSV): A Lightweight Conceptual Prior-Art Record* | v0.5, sincronizado con M00 v0.2, M08 v0.6, M12 y M14 v0.2 (tabla de estado) |
| **VSV (ext)** | [`VSV/vsv_foundations_extended.tex`](VSV/vsv_foundations_extended.tex) | *Volumetric Superfluid Vacuum (VSV): An Extended Conceptual Prior-Art Record* | v0.5, sincronizado con M00 v0.2, M08 v0.6, M12 y M14 v0.2 (puntos vulnerables concretos) |
| **M00** | [`M00/M00_unified_effective_action.tex`](M00/M00_unified_effective_action.tex) | *An Effective Unified Action for the Saturated Superfluid Vacuum: Transverse Shear, Longitudinal Bogoliubov Dispersion, and Open Couplings* | v0.2: sectores amplitud/fase, Bernoulli = M07, condiciones de consistencia (Cassini, flujo, spin-2) |
| **M01** | [`M01/M01_v01/M01_exclusion_floor_v01.tex`](M01/M01_v01/M01_exclusion_floor_v01.tex) | *An Exclusion Floor in Incompressible Media: A Conditional Variational Closure in $D+1$ Sectors* | Compilado PDF, condicional |
| **M02** | [`M02/M02_dimensional_screening.tex`](M02/M02_dimensional_screening.tex) | *Dimensional Screening in an Effective Incompressible Medium: A Conditional Screening Law $\lambda=\ell_0\sqrt{D+1}$* | Compilado PDF, condicional |
| **M03** | [`M03/M03_kepler_void_fraction.tex`](M03/M03_kepler_void_fraction.tex) | *A Geometric Consistency Bound for an Effective Exclusion Parameter in $\mathbb{R}^3$: Admissibility of $\Pi=1/4$ under the Kepler Void Fraction* | Compilado PDF, condicional |
| **M04** | [`M04/M04_diophantine-vortex-nonresonance.tex`](M04/M04_diophantine-vortex-nonresonance.tex) | *A Diophantine Non-Resonance Ansatz for Recurrent Vortex-Ring Phase Flows on $T^2$: A Conditional Extremal Phase Partition* | Compilado PDF, ansatz |
| **M05** | [`M05/M05_hollow_core_spectral.tex`](M05/M05_hollow_core_spectral.tex) | *An Exploratory Hollow-Core Spectral Problem for Vortex Stability: A Hydrodynamic Program for Swirl Selection and Probe-Dependent Effective Radii* | Borrador tecnico + apendice variacional |
| **M06** | [`M06/M06_pressure_interaction_law.tex`](M06/M06_pressure_interaction_law.tex) | *A Pressure-Driven Interaction Law in a Regularized Incompressible Medium: Contact-Limit Consistency and a Constitutive Unification of Two Regimes* | v0.4 (sin $\phi$), revisar circularidad Prop. 7.1 |
| **M07** | [`M07/M07_regularized_pressure_potential.tex`](M07/M07_regularized_pressure_potential.tex) | *A Regularized Pressure Potential in a Superfluid-Medium Interaction Model: Newtonian Recovery, Finite-Core Behavior, and Empirical Calibration* | v0.4 (sin $\phi$), calibrado con $r_p$ |
| **M08** | [`M08/M08_polytropic_perihelion.tex`](M08/M08_polytropic_perihelion.tex) | *Mercury's Perihelion in VSV: A No-Go Theorem for Static Polytropic Closures and the Acoustic-Metric Geodesic Route* | v0.6: Ruta B, $\gamma_{\mathrm{PPN}}=\beta_{\mathrm{PPN}}=1$; abierto $\dot P_b$ y flujo PG |
| **M09** | [`M09/M09_transverse_maxwell_recovery.tex`](M09/M09_transverse_maxwell_recovery.tex) | *A MacCullagh-Type Transverse Sector in a Saturated Incompressible Medium: A Conditional Recovery of the Vacuum Maxwell Equations* | v0.3, cierre condicional |
| **M10** | [`M10/M10_acoustic_metric_lensing.tex`](M10/M10_acoustic_metric_lensing.tex) | *An Effective Acoustic Metric in a Saturated Superfluid Medium: Conditional Recovery of Light Deflection and Frame-Dragging Kinematics* | v0.4, condicional (flujos como hipotesis) |
| **M11** | [`M11/M11_gravitational_memory.tex`](M11/M11_gravitational_memory.tex) | *A Hydrodynamic Reinterpretation of Gravitational Memory: Displacement Drift, Residual Vorticity, and BMS-like Symmetry in a Saturated Medium* | v0.2, reinterpretacion efectiva |
| **M12** | [`M12/test_cosmology_hard_filters.py`](M12/test_cosmology_hard_filters.py) | *Cosmological Hard Filters (SNIa time dilation, CMB, Pantheon+ + DESI BAO)* | Tired light falsado; pivote FLRW acustico (M00 Prop. Hubble flow); manuscrito pendiente |
| **M13** | [`M13/M13_emergent_quantization.tex`](M13/M13_emergent_quantization.tex) | *Emergent Quantization Without Axiomatic Constitutive Profiles: Unifying the Dynamic-Vacuum Acoustic Model with the Volumetric Superfluid Vacuum (VSV)* | EoS explicita, signo ($0\le\beta<3/13$) y dimensiones ($w_Q$) corregidos |
| **M14** | [`M14/M14_superfluid_phase_cutoff.tex`](M14/M14_superfluid_phase_cutoff.tex) | *M14: Superfluid-Normal Phase Cutoff Closure for Galactic Rotation Curves, Solar System Bounds, and Galaxy Clusters* | v0.2: identidad con MOND "simple" declarada; pendiente ecuacion de campo con EFE |

---

## 6. Reglas de trabajo y commits para agentes

1. **Leer antes de tocar:** consultar [`LAST_CONTEXT.md`](LAST_CONTEXT.md), [`PENDING.md`](PENDING.md), [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md) y [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md) antes de modificar cualquier ecuacion o afirmacion.
2. **Higiene documental:**
   - No guardar transcripciones crudas de chats dentro de archivos `.tex`.
   - Mantener consistentes los autores y ORCIDs en todos los manuscritos.
   - Actualizar [`index.md`](index.md), [`KNOWN_ISSUES.md`](KNOWN_ISSUES.md), [`PENDING.md`](PENDING.md) y [`LAST_CONTEXT.md`](LAST_CONTEXT.md) cada vez que se cierre un avance o se agregue/renombre un modulo.
   - **Coherencia entre modulos (obligatorio):** cuando un modulo cambia un resultado, un titulo, una hipotesis o un estado (falsado, pivotado, resuelto), buscar con `grep` todas sus menciones en `M00`-`M14`, `VSV/`, `README.md` e `index.md` y actualizarlas en el mismo commit. Lectura comun: sector amplitud (corto alcance, $\xi_h$) vs. sector fase (largo alcance, $\mathbf{v}=\nabla\theta$) vs. sector transversal (luz); ver `M00` Sec. "Two Sectors". Un mismo simbolo debe significar lo mismo en todos los modulos (ej. $\mathcal{K} = G\rho_0$, signo $-2\mathbf{v}\cdot d\mathbf{x}\,dt$ de la metrica PG, $\widehat{\Pi}$ adimensional vs. $\Pi$ en m$^2$).
   - Recompilar el PDF de cada `.tex` modificado y verificar 0 referencias indefinidas.
3. **Politica de commits con avances de cambios (Git):**
   - Cada avance concreto y verificable debe quedar registrado en un **commit atomico y descriptivo** (no acumular cambios grandes sin historial).
   - Usar prefijos claros estilo Conventional Commits orientados a investigacion:
     - `docs(M10): rewrite to conditional claims per RESEARCH_PROTOCOL`
     - `fix(M13): correct first author name and ORCID link`
     - `feat(M12): add Pantheon+ STAT+SYS covariance fit script v4`
     - `chore(repo): clean chat transcript and update KNOWN_ISSUES`
     - `math(M08): remove phi factor and reconcile polytropic index`
   - Antes de hacer commit: verificar `git status` y `git diff`, y no versionar auxiliares de LaTeX (`.aux`, `.log`, `.out`, `.toc`) ni cache de Python (`__pycache__/`).
