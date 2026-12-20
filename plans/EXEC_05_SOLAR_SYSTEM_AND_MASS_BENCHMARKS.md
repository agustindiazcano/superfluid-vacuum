# EXEC_05: Benchmarks del Sistema Solar (JAX/DE421) y Masa Galactica (JADES/COSMOSWeb)

**Objetivo:** validar las ecuaciones universales de VSV (`M07`, `M08`, `M10`, `M14`) contra efemerides reales de la NASA JPL (`de421.bsp`) sin parametros por planeta, y estandarizar los benchmarks fotometricos de masa galactica (JADES/COSMOSWeb) sin *data leakage* ni archivos `.fits` gigantes en Git.

---

## 1. Benchmark del Sistema Solar (`experiments/solar_system/solar_system_benchmark_jax.py`)

- **Regla de parsimonia:** 0 parametros ajustados por planeta (preservacion estricta del Principio de Equivalencia Debil y tiempo coordenado unico en el integrador).
- **Modelos comparados sobre 10 anos contra NASA JPL DE421:**
  1. Newton puro (0 parametros extra).
  2. GR 1PN solar (0 parametros extra, solo $c$).
  3. VSV `M07`+`M08` universal ($\gamma = 1/6 \implies \epsilon_m = 6 G M / c^2$).
  4. **Pendiente:** agregar Variante B (`M10` / Ruta B de `EXEC_01`: geodesicas 1PN de la metrica acustica de Painleve-Gullstrand) y verificar tambien la cota de Cassini en Saturno para la ley de saturacion de `M14`.

---

## 2. Benchmark de Masa Galactica (`experiments/galactic_mass/cosmosweb_mass_benchmark.py`)

- **Regla anti-leakage:** split estricto train/test (50/50); `mass_med` nunca entra en la formula de prediccion sobre el conjunto de test.
- **Datos pesados fuera de Git:** `*.fits` y `*.bsp` ignorados en `.gitignore`. Solo se versionan scripts reproducibles y tablas CSV resumidas de metricas.
- **Pendiente:** correr el script sobre `COSMOSWeb_mastercatalog_v1.fits` y extender un cargador analogo para `hlsp_jades_jwst_nircam_goods-s_photometry_v5.0_catalog.fits`, guardando los resultados resumidos en `experiments/galactic_mass/results_summary.csv`.
