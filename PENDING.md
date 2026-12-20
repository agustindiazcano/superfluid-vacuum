# PENDING.md: Lista de pendientes con semaforo

Estado de todas las tareas pendientes para llevar el programa VSV de borrador exploratorio a estandar publicable (arXiv / *Physical Review*).

Leyenda:
- 🔴 **Critico / Bloqueante:** contradicciones fisicas entre modulos o filtros experimentales obligatorios sin pasar.
- 🟡 **Importante / Desarrollo:** derivaciones desde primeros principios, benchmarks observacionales, solvers numericos y pruebas formales.
- 🟢 **Mejora / Higiene:** orden del repositorio, metadatos, compilacion PDF y limpieza menor.

---

## 🔴 Critico / Bloqueante (Filtro arXiv / Physical Review)

- [ ] **Resolver tension del modo longitudinal $c_L = c/\sqrt{6}$ (`M08`) vs. `M09` y `M13` + cotas PPN y pulsares binarios** -> ver [`plans/EXEC_01_LONGITUDINAL_AND_PPN.md`](plans/EXEC_01_LONGITUDINAL_AND_PPN.md):
  - [ ] Calcular $\gamma_{\mathrm{PPN}}$ y $\beta_{\mathrm{PPN}}$ conjuntos de `M00` + `M08` + `M10` y contrastar contra Cassini ($|\gamma_{\mathrm{PPN}}-1| < 2.3\times 10^{-5}$) y LLR ($|\beta_{\mathrm{PPN}}-1| < 8\times 10^{-5}$).
  - [ ] Calcular potencia de radiacion escalar longitudinal en pulsares binarios (Hulse-Taylor PSR B1913+16, precision $0.2\%$ en $\dot{P}_b$).
  - [ ] Decidir entre Ruta A (brecha de masa Yukawa), Ruta B (derivar Mercurio desde la metrica acustica completa y descartar politropo $\gamma=1/6$) o Ruta C (apantallamiento no lineal).
- [ ] **Derivar el perfil de nucleo finito sin postular Plummer a mano (`M07` + `M00`)** -> ver [`plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md`](plans/EXEC_02_NONLINEAR_CORE_DERIVATION.md):
  - [ ] Resolver la BVP no lineal de Euler-Lagrange de $\mathcal{U}(\rho) + \frac{\hbar^2}{8m^2\rho}|\nabla\rho|^2$ con `scipy.integrate.solve_bvp`.
  - [ ] Verificar si la cola asintotica es $1/r$ o exponencial (Yukawa) y acotar el error frente a Plummer.
- [ ] **Enfrentar los 3 filtros cosmologicos duros en `M12` (o pivotar a FLRW acustico)** -> ver [`plans/EXEC_04_COSMOLOGY_HARD_TESTS.md`](plans/EXEC_04_COSMOLOGY_HARD_TESTS.md):
  - [ ] Dilatacion temporal $(1+z)$ en curvas de luz de SNIa ($b = 1.00 \pm 0.01$, Blondin et al. 2008).
  - [ ] Espectro cuerpo negro del CMB (COBE/FIRAS, $\Delta I/I < 5\times 10^{-5}$).
  - [ ] Ajuste conjunto `Pantheon+ (STAT+SYS) + DESI DR1 BAO` y relacion de dualidad de Etherington.

---

## 🟡 Importante / Desarrollo

- [ ] **Completar benchmark galactico SPARC (`M14`) y extender a cumulos** -> ver [`plans/EXEC_03_SPARC_GALACTIC_BENCHMARK.md`](plans/EXEC_03_SPARC_GALACTIC_BENCHMARK.md):
  - [x] Importados 176 archivos reales de SPARC (`M14/SPARC_MassModels/`) y corrido benchmark completo (`M14/sparc_benchmark.py`) con NFW (350p), MOND RAR (1p), VSV-simple (1p), VSV-n2 (1p), desglose enanas/intermedias/masivas y cross-validation ciega.
  - [ ] Evaluar NFW con *abundance matching* global (mismos grados de libertad que VSV/MOND en out-of-sample) y probar transicion exponencial tipo superfluido que pase Cassini ($\Delta g < 10^{-14}\,\mathrm{m/s^2}$ en Saturno) sin perder frente a MOND RAR en SPARC.
  - [ ] Incorporar catalogo de cumulos de galaxias (ej. Tian et al. 2020 / CLASH) para testear generalizacion a escala de cumulos (SPARC solo contiene galaxias).
- [ ] **Ejecutar benchmarks del Sistema Solar (JAX/DE421) y masa galactica (JADES/COSMOSWeb)** -> ver [`plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md`](plans/EXEC_05_SOLAR_SYSTEM_AND_MASS_BENCHMARKS.md):
  - [x] Creados `experiments/solar_system/solar_system_benchmark_jax.py` (0 parametros por planeta contra NASA JPL DE421) y `experiments/galactic_mass/cosmosweb_mass_benchmark.py` (sin *data leakage*, `*.fits`/`*.bsp` en `.gitignore`).
  - [ ] Ejecutar el benchmark JAX del Sistema Solar sobre `de421.bsp` (10 anos), sumar geodesicas 1PN de `M10` (Ruta B) y guardar tabla de RMS en km.
  - [ ] Correr el benchmark limpio sobre `COSMOSWeb_mastercatalog_v1.fits` y `hlsp_jades_...fits` locales y guardar CSV resumido.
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
- [ ] **Limpiar formato roto en `index.md` y corregir `extract_info.py`:** varios titulos en `index.md` tienen `\textbf{` sin cerrar por la regex del script.
- [ ] **Limpiar guiones largos (`---`) restantes en prosa de `.tex` antiguos (`M01`-`M09`, `M11`):** alinearlos gradualmente con la regla de estilo de [`AGENTS.md`](AGENTS.md).
- [ ] **Mover scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) a `experiments/`:** ordenar la raiz del repositorio y actualizar las rutas en `AGENTS.md` y `README.md`.
