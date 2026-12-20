# EXEC_08: hoja de ruta maestra de VSV

**Base:** commit `8eb148b`, actualizado el 2026-12-20. **Manifiesto para agentes:** [`plans/roadmap_manifest.json`](roadmap_manifest.json). Generado junto con este documento desde una sola lista de tareas, con validación de JSON, del DAG (sin ciclos) y de rutas.

Esta hoja de ruta lleva a VSV desde un marco efectivo verificado (Lean 4, DE421, SPARC, Pantheon+/DESI) hasta una batería de pruebas que la ponga a competir con RG + ΛCDM, o que diga en qué punto exacto queda falsada.

## Reglas

1. **Parsimonia, sin parches.** Ninguna tarea admite parámetros por objeto, funciones a medida ni términos ad hoc. Todo sale de la acción M00, o de una extensión mínima declarada como bloque aparte y auditada por separado.
2. **Kill switch por adelantado.** Cada tarea tiene una condición numérica o un teorema que la declara **Falsada** si falla.
3. **Reproducibilidad.** Toda cifra sale de un script en `experiments/` o `verification/`. Todo teorema algebraico clave compila en `formal/` (`lake build`, 0 `sorry`).
4. **Aislamiento.** Las ramas desconectadas (`exploratory/disconnected_branches/`) y las coincidencias sin derivación no entran en ninguna tarea.

Etiquetas epistémicas: `Verificado`, `Condicional`, `Coincidencia`, `Abierto`, `Falsado`, `Bloqueado`. Estados: `done`, `in_progress`, `pending`, `blocked`.

## Resultado de la primera pasada (2026-12-20)

| Tarea | Veredicto | Evidencia |
| --- | --- | --- |
| 0.1–0.3 Higiene | Verificado | `verification/test_doc_hygiene.py`, `exploratory/disconnected_branches/README.md` |
| 1.1 Luz sobre el flujo | Condicional | El cono del modo transversal advectado coincide con el cono nulo de PG en orden eikonal. La cizalla es ~1e-14 a la frecuencia de Cassini. Depende de `μ_m ∝ ρ` (1.2) |
| 1.3 WEP | Condicional | Arquímedes y la geodésica son el mismo efecto: sumarlos da 2g. La WEP exige `ρ0 V_d/m = 1` universal a 1e-12. Hoy es hipótesis, no derivación |
| 1.4 Sumidero | Condicional | `∇·v = 3H − (3/2)√(2GM) r^(−3/2)` en el vacío. Con `ρ = ρ0` hace falta una fuente distribuida; con `S = 0`, `ρ ∝ r^(−3/2)` hace variar G (LLR) |
| 1.5 Marco preferente | Condicional (corregido) | Si los flujos se suman como velocidades galileanas, aparecen `w·v_in` y `v1·v2 ∝ √(M1M2)` (17,6 × Newton a 1 UA): esa **prescripción** queda falsada. Pero no es de M00: con `c_L = c`, la acción cuadrática es exactamente invariante de Lorentz y una deriva uniforme no se observa. Falta la ley de flujo de una fuente en movimiento y comprobar que la luz siga viendo el flujo (tarea 1.7) |
| 1.6 Arrastre de marcos | Condicional (corregido) | Solo con la fase irrotacional el arrastre es nulo. Pero el sector transversal MacCullagh no es irrotacional: el campo de un par puntual es el rotlet `J×r/r³`, la forma exacta de Lense-Thirring. Además, M14 pone al Sistema Solar en fase normal. Falta derivar la amplitud `2GJ/c²` |
| 3.1 No-go de espín 2 | Verificado | `formal/VSVFormal/M00_Spin2NoGo.lean`, `verification/test_m00_dof.py`: 3 grados de libertad (helicidades 0, ±1), y la métrica acústica no tiene parte TT |
| 3.3 Extensión de espín 2 | Abierto | El tensor genérico tiene 6 modos y una velocidad de helicidad 2 independiente, así que necesita ajuste fino. Fierz–Pauli/tétrada deja 2 modos lumínicos. Ver `M00/M00_spin2_and_strong_field.md` |
| 5.2 Dispersión | Condicional | M00 cuadrático da `ω² = c²k²` exacta, sin birrefringencia. Cualquier término de gradiente en la rama fotónica debe tener l < ~2e-26 m (GRB 090510) |

**Consecuencia:** los benchmarks contra DE421 usan las ecuaciones EIH de RG para N cuerpos, no un flujo VSV de N cuerpos. La tarea 1.7 (la ley de flujo de N cuerpos con `c_L = c`) es el cuello de botella del sector gravitatorio, junto con el espín 2. **Corrección del 2026-12-20:** la primera pasada había declarado falsados 1.5 y 1.6 suponiendo un fluido galileano irrotacional, pero el medio de M00 es elástico (MacCullagh) y es invariante de Lorentz con `c_L = c`.

## Camino crítico

1. **1.7** Ley de flujo de N cuerpos con `c_L = c`, sin términos `√M`. Debe mantener el lensing, porque en un medio relativista con `c_s = c` la métrica de Bilić es conforme y la luz no vería el flujo. Si falla, el sector gravitatorio queda falsado.
2. **3.3** Extensión mínima de espín 2 con `c_GW = c` por estructura. Desbloquea 3.2, 3.4 y 3.5.
3. **2.1 / 2.2** La predicción propia (`g_cut`) y la forma de campo de M14. Son independientes de 1.7 como fenomenología, pero pierden sentido si 1.7 falla.

## Próximas 3 tareas listas para ejecutar

1. **1.7** (P0): con `c_L = c`, obtener el campo de una fuente en movimiento (la transformada de Lorentz del estático) y comprobar en SymPy que desaparece `w·v_in` sin perder la deflexión de la luz.
2. **1.2** (P1): formalizar Bernoulli–Cassini y el no-go del factor conforme en `formal/VSVFormal/M00_BernoulliCassini.lean`.
3. **2.2** (P1): solver QUMOND por FFT con EFE, el test de la masa puntual y DF2/DF4 con el estimador del virial.

## Partición en papers (tarea 6.2)

| Paper | Contenido | Depende de |
| --- | --- | --- |
| 1 | Fenomenología falsable: `g_cut`, QUMOND, Gaia, Híades | 2.1–2.4 |
| 2 | Acción M00 extendida: espín 2, PPN completo, acoplamiento de la luz | 1.x, 3.x |
| 3 | Cosmología: JWST, cúmulos, CMB | 4.x |
| 4 | Interfaz cuántica ξ: Eöt-Wash, espectroscopía | 5.x |

## Grafo de dependencias y tareas

```mermaid
graph LR
  T0_1["0.1 Verificado"]
  T0_2["0.2 Verificado"]
  T0_3["0.3 Verificado"]
  T1_1["1.1 Condicional"]
  T1_2["1.2 Abierto"]
  T1_3["1.3 Condicional"]
  T1_4["1.4 Condicional"]
  T1_5["1.5 Condicional"]
  T1_6["1.6 Condicional"]
  T1_7["1.7 Abierto"]
  T2_1["2.1 Abierto"]
  T2_2["2.2 Abierto"]
  T2_3["2.3 Abierto"]
  T2_4["2.4 Abierto"]
  T3_1["3.1 Verificado"]
  T3_3["3.3 Abierto"]
  T3_2["3.2 Bloqueado"]
  T3_4["3.4 Bloqueado"]
  T3_5["3.5 Bloqueado"]
  T4_1["4.1 Abierto"]
  T4_2["4.2 Abierto"]
  T4_3["4.3 Abierto"]
  T4_4["4.4 Abierto"]
  T4_5["4.5 Abierto"]
  T4_6["4.6 Abierto"]
  T4_7["4.7 Abierto"]
  T5_1["5.1 Abierto"]
  T5_2["5.2 Condicional"]
  T5_3["5.3 Abierto"]
  T5_4["5.4 Abierto"]
  T5_5["5.5 Abierto"]
  T6_1["6.1 Abierto"]
  T6_2["6.2 Abierto"]
  T0_1 --> T0_2
  T0_2 --> T0_3
  T0_3 --> T1_1
  T0_3 --> T1_2
  T0_3 --> T1_3
  T0_3 --> T1_4
  T0_3 --> T1_5
  T0_3 --> T1_6
  T1_5 --> T1_7
  T1_6 --> T1_7
  T0_3 --> T2_1
  T0_3 --> T2_2
  T2_2 --> T2_3
  T2_2 --> T2_4
  T0_3 --> T3_1
  T3_1 --> T3_3
  T1_7 --> T3_3
  T3_3 --> T3_2
  T3_3 --> T3_4
  T1_7 --> T3_5
  T3_3 --> T3_5
  T2_2 --> T4_1
  T1_4 --> T4_2
  T4_1 --> T4_2
  T1_4 --> T4_3
  T4_2 --> T4_4
  T2_2 --> T4_5
  T4_3 --> T4_6
  T1_4 --> T4_7
  T0_3 --> T5_1
  T0_3 --> T5_2
  T5_1 --> T5_3
  T5_1 --> T5_4
  T1_7 --> T5_5
  T1_7 --> T6_1
  T2_1 --> T6_1
  T3_3 --> T6_1
  T4_2 --> T6_1
  T6_1 --> T6_2
```

### Gate 0: higiene epistemica y aislamiento (3 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 0.1 | Aislar M04/M05 en exploratory/disconnected_branches/ | hecho | Verificado | - | Cualquier cita a M04/M05 en README o M00 hace fallar test_doc_hygiene.py | `python -m pytest verification/ -q  # test_doc_hygiene` |
| 0.2 | Retirar de tablas, briefs y README las coincidencias no derivadas listadas en exploratory/disconnected_branches/README.md; la relacion empirica de MOND solo como nota al pie | hecho | Verificado | 0.1 | Cualquier coincidencia de esa lista en README, plans/ o M00/, o la relacion de MOND fuera de una nota al pie, hace fallar el check | `python -m pytest verification/ -q` |
| 0.3 | Check automatico de higiene documental en CI | hecho | Verificado | 0.2 | El check debe fallar ante una violacion sembrada | `python verification/test_doc_hygiene.py` |

Datasets y objetivos:

- **0.1** (P0): (teorico). Archivos: -.
- **0.2** (P0): (teorico). Archivos: -.
- **0.3** (P0): (teorico). Archivos: -.

### Gate 1: coherencia interna de M00 y PPN completo (7 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 1.1 | Acoplamiento de la luz u_perp al flujo v (conos nulos PG, cizalla, birrefringencia) | en curso | Condicional | 0.3 | |gamma-1| >= 2.3e-5 (Cassini) o deflexion VLBI fuera de 1e-4 => FALSADO | `python -m pytest verification/ -q  # test_m00_audit::test_transverse_mode_on_flow_is_pg_null_cone` |
| 1.2 | Bernoulli-Cassini y no-go del factor conforme en Lean 4; s = 1 por simetria? | pendiente | Abierto | 0.3 | Si s != 1 no sale de una simetria y c_L <= c, |1-s| < 4.6e-5 es ajuste fino => marcar Condicional permanente; si ademas falla Cassini => FALSADO | `cd formal && lake build` |
| 1.3 | WEP/SEP: doble conteo Arquimedes vs geodesica; V_d/m para quarks, enlace nuclear y EM | en curso | Condicional | 0.3 | Si V_d/m depende de la composicion a > 1e-12 (diferencias de energia de enlace ~1e-3) => FALSADO por MICROSCOPE | `python -m pytest verification/ -q  # test_archimedes_and_geodesic_double_count` |
| 1.4 | Sumidero distribuido: div v = 3H - (3/2) sqrt(2GM) r^(-3/2); fuente local S(r,t) y constancia de G | en curso | Condicional | 0.3 | Si no existe S local y la alternativa rho ∝ r^(-3/2) hace variar G = K/rho => FALSADO por LLR | `python -m pytest verification/ -q  # test_divergence_of_combined_flow_requires_distributed_source` |
| 1.5 | Marco preferente: deriva w ~ 370 km/s y superposicion N-cuerpos (alpha_1..3) | en curso | Condicional | 0.3 | Prescripcion galileana (flujos sumados como velocidades galileanas): termino w.v_in de orden sqrt(M) w, 17.6 x Newton a 1 UA => FALSADA. Pero M00 con c_L = c es invariante de Lorentz (test_m00_quadratic_action_is_lorentz_invariant_at_cL_equal_c). Kill: si con c_L = c la luz deja de ver el flujo (metrica de Bilic conforme) y no hay otra fuente de lensing, o si alpha_2 >= 1.6e-9 => FALSADO | `python -m pytest verification/ -q  # test_galilean_preferred_frame_term_is_half_pn` |
| 1.6 | Gravitomagnetismo: g_tphi = -2GJ sin^2(theta)/(c^3 r) desde el sector transversal (rotlet) | en curso | Condicional | 0.3 | Solo fase irrotacional => arrastre nulo (excluido por GP-B). El sector transversal MacCullagh da exactamente la forma J x r / r^3 (rotlet), y M14 pone al Sistema Solar en fase normal. Kill: si la amplitud derivada del acople par-medio no es 2GJ/c^2 a +-1% (GP-B, LAGEOS/LARES) => FALSADO | `python -m pytest verification/ -q  # test_frame_dragging_needs_vorticity_in_vacuum` |
| 1.7 | Ley de flujo de fuentes en movimiento y de N cuerpos con c_L = c (medio Lorentz-invariante): sin terminos w.v_in ni v1.v2, manteniendo el lensing | pendiente | Abierto | 1.5, 1.6 | Si ninguna reformulacion elimina los terminos O(sqrt(M1 M2)) y O(sqrt(M) w) sin ajuste fino => el sector gravitatorio VSV queda FALSADO | `python -m pytest verification/ -q` |

Datasets y objetivos:

- **1.1** (P1): Cassini (Bertotti 2003); VLBI (Lambert & Le Poncin-Lafitte 2009/2011). Archivos: `verification/test_light_metric_coupling.py`.
- **1.2** (P1): Cassini |gamma-1| < 2.3e-5. Archivos: `formal/VSVFormal/M00_BernoulliCassini.lean`. Lean: `M00_BernoulliCassini.lean`.
- **1.3** (P1): MICROSCOPE |eta| < 1e-15; PSR J0337+1715 |Delta| < 2e-6. Archivos: `plans/AUDIT_01_M00_COHERENCE.md`.
- **1.4** (P1): LLR |Gdot/G| < 1e-13/yr; BBN. Archivos: `plans/AUDIT_01_M00_COHERENCE.md`.
- **1.5** (P0): PSR J1738+0333 |alpha_1| < 4e-5; |alpha_2| < 1.6e-9; |alpha_3| < 4e-20; LLR (orbita lunar). Archivos: `plans/AUDIT_01_M00_COHERENCE.md`.
- **1.6** (P1): Gravity Probe B (Everitt 2011); LAGEOS/LARES (Ciufolini 2019). Archivos: `plans/AUDIT_01_M00_COHERENCE.md`.
- **1.7** (P0): DE421/INPOP; LLR. Archivos: `M00/M00_unified_effective_action.tex`.

### Gate 2: filtros experimentales rapidos (prediccion propia: g_cut) (4 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 2.1 | Sistema Solar exterior 5-200 UA: ventana de g_cut y senal Sedna/ETNOs con reajuste de orbita | pendiente | Abierto | 0.3 | Si ninguna g_cut pasa Saturno/Neptuno/Pluton/Pioneer sin romper SPARC o sin volver indetectable la senal ETNO tras reajustar la orbita => no-go empirico de g_cut | `python experiments/solar_system/solar_system_benchmark_jax.py` |
| 2.2 | Ecuacion de campo QUMOND + EFE: solver 3D; DF2, DF4, enanas de Andromeda | pendiente | Abierto | 0.3 | sigma_pred fuera de 2 sigma en DF2 o DF4 con EFE autoconsistente y sin parametros por galaxia => FALSADO | `python experiments/galaxies/qumond_solver.py --test` |
| 2.3 | Binarias abiertas Gaia DR3 con g_ext ~ 1.5 g_sat | pendiente | Abierto | 2.2 | Newton puro a > 5 sigma con EFE incluido => la funcion 'simple' en g << g_cut queda FALSADA | `python experiments/galaxies/gaia_wide_binaries.py` |
| 2.4 | Asimetria de colas de marea en Hyades y Praesepe (N-cuerpos QUMOND) | pendiente | Abierto | 2.2 | Razon delantera/trasera compatible con simetria newtoniana y excluyendo la prediccion QUMOND a > 3 sigma => FALSADO | `python experiments/galaxies/tidal_tails_qumond.py` |

Datasets y objetivos:

- **2.1** (P1): JPL DE421/DE440; INPOP; Cassini (Saturno); Pioneer 10/11 (Turyshev 2012); New Horizons; MPC (Sedna, ETNOs). Archivos: `experiments/solar_system/outer_ss_bound.py`, `experiments/solar_system/outer_ss_verdict.md`.
- **2.2** (P1): van Dokkum 2018/2019; Danieli 2019 (DF2, DF4); McConnachie 2012 (enanas de M31). Archivos: `experiments/galaxies/qumond_solver.py`, `experiments/galaxies/efe_gaia_verdict.md`. Lean: `M14_QumondWellPosed.lean`.
- **2.3** (P2): El-Badry, Rix & Heintz 2021; Banik et al. 2024; Chae 2023. Archivos: `experiments/galaxies/gaia_wide_binaries.py`.
- **2.4** (P3): Gaia DR3 (Hyades, Praesepe); Kroupa et al. 2022. Archivos: `experiments/galaxies/tidal_tails_qumond.py`.

### Gate 3: espin 2, ondas gravitacionales y campo fuerte (5 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 3.1 | No-go de espin 2 de M00 en Lean 4 y SymPy | hecho | Verificado | 0.3 | Contraejemplo: un modo de M00 con J^2 v = -4 v, o una parte TT no nula de la metrica acustica | `cd formal && lake build && python -m pytest verification/ -q  # test_m00_dof` |
| 3.3 | Extension minima con espin 2: elasticidad tensorial vs tetrada emergente, con 4 filtros | en curso | Abierto | 3.1, 1.7 | Si c_GW = c solo se logra por ajuste fino, o aparecen fantasmas o modos extra no restringidos => extension FALSADA | `python -m pytest verification/ -q  # test_option_a/test_option_b` |
| 3.2 | Radiacion de fonones en binarios y acople fonon-materia (Hulse-Taylor, J1738+0333) | pendiente | Bloqueado | 3.3 | Sin sector tensorial, Pb_dot = 0 queda excluido a ~600 sigma. Con extension: canal fononico > 1.6e-3 (HT) o > 1.3e-4 (doble pulsar) del total => FALSADO | `python experiments/binaries/phonon_radiation.py` |
| 3.4 | Hellings-Downs en PTAs: cota escalar/tensorial | pendiente | Bloqueado | 3.3 | Correlacion angular incompatible con HD dentro de lo permitido por la mezcla predicha => FALSADO | `python experiments/binaries/pta_overlap.py` |
| 3.5 | Campo fuerte: sombra EHT, QNM y ecos con el nucleo finito de M07 | pendiente | Bloqueado | 1.7, 3.3 | Si el nucleo queda fuera de r = 2GM/c^2 y no hay ecos al nivel del filtro adaptado en GWOSC, o la sombra se aparta de 3 sqrt(3) GM/c^2 fuera de las barras del EHT => FALSADO | `python experiments/strong_field/shadow_echo.py` |

Datasets y objetivos:

- **3.1** (P0): (teorico). Archivos: -. Lean: `M00_Spin2NoGo.lean`.
- **3.3** (P0): GW170817 |c_GW-c|/c < 1e-15; Hulse-Taylor Pb_dot/GR = 0.9983 +- 0.0016; GW170814 polarizaciones. Archivos: `M00/M00_spin2_and_strong_field.md`. Lean: `M00_Spin2Extension.lean`.
- **3.2** (P1): PSR B1913+16 (Weisberg & Huang 2016); PSR J0737-3039 (Kramer 2021); PSR J1738+0333. Archivos: `experiments/binaries/phonon_radiation.py`.
- **3.4** (P3): NANOGrav 15-yr; EPTA DR2. Archivos: `experiments/binaries/pta_overlap.py`.
- **3.5** (P2): EHT M87* (2019) y Sgr A* (2022); GWOSC (LIGO/Virgo/KAGRA). Archivos: `M00/M00_spin2_and_strong_field.md`, `experiments/strong_field/shadow_echo.py`.

### Gate 4: fallas de LCDM (7 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 4.1 | Cumulos: comparacion con las 84 mediciones publicadas de CLASH (el factor 2.73 anterior salia de 8 filas a mano) y Bullet Cluster, con constantes de M00 | pendiente | Abierto | 2.2 | Si una componente que agrupa exige c_s < ~1e-3 c, incompatible con c_L de M00, o requiere nuevas particulas => FALSADO como reemplazo de materia oscura | `python experiments/cosmology/clusters_cmb_feasibility.py` |
| 4.2 | Perturbaciones y tercer pico del CMB: c_s^2 en z ~ 1100 | pendiente | Abierto | 1.4, 4.1 | c_s^2 de la componente sin bariones > ~1e-6 c^2 en recombinacion (cota GDM) => no reproduce el tercer pico => FALSADO | `python experiments/cosmology/clusters_cmb_feasibility.py` |
| 4.3 | Friedmann desde Euler + fuente; H0 y w(z) | pendiente | Abierto | 1.4 | Delta chi^2 > 25 frente a LCDM con el mismo numero de parametros de fondo => FALSADO | `python M12/test_cosmology_hard_filters.py` |
| 4.4 | S8 y f sigma_8(z): (mu, Sigma) desde M00/M14 | pendiente | Abierto | 4.2 | (mu, Sigma) predichos fuera de los contornos de 3 sigma combinados => FALSADO | `python experiments/cosmology/growth_mu_sigma.py` |
| 4.5 | JWST z > 10 y Tully-Fisher en evolucion con parametros fijados en SPARC | pendiente | Abierto | 2.2 | SMF o desplazamiento de Tully-Fisher fuera de 3 sigma con holdout estricto => FALSADO | `ls experiments/galactic_mass` |
| 4.6 | Bulk flows y dipolo cosmico (CosmicFlows-4, CatWISE) | pendiente | Abierto | 4.3 | Velocidad de bulk flow predicha a 150-300 Mpc fuera de 3 sigma de CF4 => FALSADO | `python experiments/cosmology/bulk_flow.py` |
| 4.7 | Constante cosmologica: Gibbs-Duhem del vacio en equilibrio (tipo Volovik) en Lean 4 | pendiente | Abierto | 1.4 | Si eps - mu n = -P = 0 no se cumple para la EoS U(rho) de M00 sin ajuste fino => FALSADO como mecanismo | `cd formal && lake build` |

Datasets y objetivos:

- **4.1** (P1): CLASH (Tian et al. 2020); Bullet Cluster (Clowe 2006). Archivos: `experiments/cosmology/clusters_cmb_feasibility.py`, `plans/AUDIT_05_CLUSTERS_CMB.md`.
- **4.2** (P1): Planck 2018 TT/TE/EE. Archivos: `experiments/cosmology/clusters_cmb_feasibility.py`.
- **4.3** (P2): Planck 2018; Pantheon+; SH0ES; DESI DR1/DR2 BAO. Archivos: `M12/test_cosmology_hard_filters.py`. Lean: `M12_FriedmannFromEuler.lean`.
- **4.4** (P2): KiDS-1000; DES Y3; eBOSS; DESI. Archivos: `experiments/cosmology/growth_mu_sigma.py`.
- **4.5** (P2): JADES; COSMOS-Web; KROSS; KMOS3D. Archivos: `experiments/galactic_mass/`.
- **4.6** (P3): CosmicFlows-4; CatWISE2020. Archivos: `experiments/cosmology/bulk_flow.py`.
- **4.7** (P2): (teorico). Archivos: `formal/VSVFormal/M00_GibbsDuhemVacuum.lean`. Lean: `M00_GibbsDuhemVacuum.lean`.

### Gate 5: escala microscopica xi (cuantica, vacio y gravedad) (5 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 5.1 | Quinta fuerza submilimetrica y Casimir: (alpha, xi) del sector Yukawa | pendiente | Abierto | 0.3 | (alpha, xi) predicho dentro de la region excluida => FALSADO | `python experiments/micro/yukawa_exclusion.py` |
| 5.2 | Dispersion de alta energia: omega(k) de M00 y cota de Fermi-LAT | en curso | Condicional | 0.3 | Cualquier longitud l en la rama fotonica con l > ~2e-26 m => FALSADO. M00 cuadratico: omega^2 = c^2 k^2 exacto (pasa) | `python -m pytest verification/ -q  # test_transverse_dispersion_is_exactly_linear_in_m00` |
| 5.3 | Espectroscopia: 1S-2S y Lamb en H y H muonico por el nucleo de M07/M13 | pendiente | Abierto | 5.1 | Corrimiento predicho > incertidumbre experimental (~1e-15 relativa) => FALSADO | `python experiments/micro/spectroscopy_shift.py` |
| 5.4 | Decoherencia/calentamiento por bano de fonones (rayos X espontaneos) | pendiente | Abierto | 5.1 | Tasa predicha de emision por encima de la cota => FALSADO | `python experiments/micro/phonon_decoherence.py` |
| 5.5 | Hawking transplanckiano con dispersion de Bogoliubov en la metrica acustica | pendiente | Abierto | 1.7 | Espectro no termal a baja frecuencia o divergencia UV con la dispersion de M00 => FALSADO | `python experiments/strong_field/hawking_bogoliubov.py` |

Datasets y objetivos:

- **5.1** (P2): Eot-Wash (Lee et al. 2020); Casimir (Decca et al.). Archivos: `experiments/micro/yukawa_exclusion.py`.
- **5.2** (P2): Fermi-LAT GRB 090510 (Abdo 2009; Vasileiou 2013). Archivos: `plans/AUDIT_01_M00_COHERENCE.md`.
- **5.3** (P3): Parthey 2011 (1S-2S); CREMA (H muonico). Archivos: `experiments/micro/spectroscopy_shift.py`.
- **5.4** (P3): Majorana Demonstrator; Gran Sasso (Donadi et al. 2021). Archivos: `experiments/micro/phonon_decoherence.py`.
- **5.5** (P3): (teorico). Archivos: `experiments/strong_field/hawking_bogoliubov.py`.

### Gate 6: scorecard y estrategia de publicacion (2 tareas)

| ID | Tarea | Estado | Etiqueta | Depende de | Kill switch | Verificacion |
| --- | --- | --- | --- | --- | --- | --- |
| 6.1 | Scorecard VSV vs RG+LCDM vs MOND en los ejes de los Gates 1-5 | en curso | Abierto | 1.7, 2.1, 3.3, 4.2 | Cada eje con estado binario, numero de parametros, archivo verificador y experimento dirimente; un eje sin archivo verificador no puede figurar como GANA | `test -f plans/VSV_VS_GR_SCORECARD.md` |
| 6.2 | Particion en 4 papers autocontenidos | pendiente | Abierto | 6.1 | Un paper que dependa de un resultado Falsado o Bloqueado no se envia | `true` |

Datasets y objetivos:

- **6.1** (P2): (teorico). Archivos: `plans/VSV_VS_GR_SCORECARD.md`.
- **6.2** (P3): (teorico). Archivos: `plans/EXEC_08_MASTER_ROADMAP.md`.
