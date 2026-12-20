# EXEC_06: Coherencia global, SPARC justo (M14), Masa z <= 5 y falsacion DE421 de M08

**Objetivo:** consolidar los tres benchmarks empiricos ejecutados sobre datos reales (SPARC, COSMOSWeb JWST $z \le 5$ y NASA JPL DE421) y alinear la matematica global del programa VSV en torno a los mecanismos que sobrevivieron a los datos.

---

## 1. Resultados ejecutados (datos reales, cero *data leakage*)

### A. SPARC (175 galaxias, 3,389 puntos radiales, `M14/sparc_benchmark.py`)
En igualdad de condiciones (0 parametros libres por galaxia):
- **Newton bariones (`k=0`):** `RMSE = 58.62 km/s`, `RAR = 0.3087 dex`, `BIC = 639,002.7`
- **$\Lambda$CDM Abundance Matching (`k=0`, Moster 2013 + Dutton-Maccio 2014):** `RMSE = 57.14 km/s`, `RAR = 0.2416 dex`, `BIC = 613,762.3`
- **MOND RAR (`k=1`):** `RMSE = 22.83 km/s`, `RAR = 0.1960 dex`, `BIC = 70,033.5`
- **VSV fluid+cutoff (`k=2` global: $g_{\mathrm{sat}} = 1.173\times 10^{-10}\,\mathrm{m/s^2}$, $g_{\mathrm{cut}} = 10^{-6}\,\mathrm{m/s^2}$):**
  - `RMSE = 22.81 km/s`, `RAR = 0.1955 dex`, **`BIC = 69,842.0`**
  - Supera a **$\Lambda$CDM Abundance Matching** por $\Delta\mathrm{BIC} = -543{,}920$.
  - Supera a **MOND RAR** por $\Delta\mathrm{BIC} = -191.5$.
  - **Pasa Cassini en Saturno (9.5 AU):** $\Delta g = 3.44 \times 10^{-39}\,\mathrm{m/s^2}$.

Con 1 parametro de M/L por galaxia ($\Upsilon_{\mathrm{disk}} \in [0.3, 0.8]$):
- `VSV fluid+cutoff + M/L (177p)`: `RMSE = 15.57 km/s`, `RAR = 0.1616 dex` (menor dispersion RAR que MOND `0.1622 dex`), frente a `NFW + M/L (525p)` que necesita 350 parametros adicionales de halo para bajar a `RMSE = 9.67 km/s`.

### B. Masa galactica JWST COSMOSWeb ($0.5 < z \le 5.0$, 496,730 galaxias, `experiments/galactic_mass/cosmosweb_mass_benchmark.py`)
Holdout 50/50 (248,365 galaxias de test):
- `A: logF444 + C` (1p): `RMSE = 0.3752`, `MAD = 0.3452 dex`
- `B: LCDM D_L(z)` (1p): `RMSE = 0.3340`, `MAD = 0.3163 dex`
- `C: VSV-beta D_L(z)` (1p): `RMSE = 0.3732`, `MAD = 0.3727 dex`
- `D: LCDM D_L(z) + colores JWST` (3p): `RMSE = 0.3140`, `MAD = 0.2877 dex`
- `E: VSV-beta D_L(z) + colores JWST` (3p): `RMSE = 0.3517`, `MAD = 0.3301 dex`
- `F: OLS 3 bandas + log(1+z)` (5p): **`RMSE = 0.2559`**, **`MAD = 0.2089 dex`**
*(Nota metodologica: `mass_med` en COSMOSWeb fue calculada por LePhare asumiendo $D_L(z)$ de $\Lambda$CDM, lo cual explica la ventaja estructural de B/D sobre C/E.)*

### C. Sistema Solar JAX vs. NASA JPL DE421 (10 anos, 0 parametros por planeta, `experiments/solar_system/solar_system_benchmark_jax.py`)
Error de posicion heliocentrica al cabo de 10 anos:
- **Newton (0p):** Mercurio = `3,384.93 km`, Venus = `872.57 km`, Marte = `205.56 km`
- **GR 1PN Sun (0p):** Mercurio = **`0.74 km`**, Venus = **`0.53 km`**, Marte = **`0.24 km`**
- **VSV `M08` ($\gamma = 1/6$, fuerza central $1/r^3$, 0p):** Mercurio = **`9,304.80 km`**, Venus = `2,646.28 km`, Marte = `715.92 km` (**FALSADO**: una fuerza puramente radial $1/r^3$ induce una deriva secular de periodo orbital que empeora a Newton).

---

## 2. Consecuencia estrategica para la coherencia global de VSV

1. **Confirmada Ruta B de `EXEC_01`:** la falsacion DE421 descarta el politropo estatico $1/r^3$ de `M08` y demuestra que las orbitas de cuerpos masivos deben obedecer la **metrica acustica 1PN completa (`M10`)** (con terminos dependientes de velocidad $-v^2\mathbf{r} + 4(\mathbf{r}\cdot\mathbf{v})\mathbf{v}$). Esto elimina simultaneamente la contradiccion del modo longitudinal $c_L = c/\sqrt{6}$ entre `M08` y `M09`.
2. **Proximo paso en `M14`:** derivar la ley `VSV fluid+cutoff` ($g_{\mathrm{sat}}$, $g_{\mathrm{cut}}$) desde una accion de superfluido con temperatura/gradiente critico (transicion superfluido-normal), agregar el test en **cumulos de galaxias** (CLASH / Tian et al. 2020) y redactar el manuscrito `M14`.
3. **Proximo paso en masa $z \le 5$:** correr el mismo estimador multibanda limpio sobre JADES (`hlsp_jades_...fits`) y evaluar regresion no lineal suave (polinomio en color + $z$) manteniendo split estricto sin *data leakage*.
