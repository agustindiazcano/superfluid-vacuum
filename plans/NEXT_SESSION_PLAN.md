# NEXT_SESSION_PLAN.md: Plan ejecutable de la proxima sesion

Plan ordenado por prioridad para ejecutar al iniciar la proxima sesion (tras leer `LAST_CONTEXT.md` y `PENDING.md` segun `AGENTS.md` seccion 0).

**Patron rector descubierto en esta sesion:** en todas las escalas donde VSV funciona (`M13` atomo, `M05` vortices, `M14` galaxias SPARC), el mecanismo exitoso es una **transicion de regimen controlada por un umbral critico** ($0 \le \beta < 3/13$, $g_{\mathrm{sat}}$ y $g_{\mathrm{cut}}$, energia gradiente $w_Q \propto |\nabla P|^2$). En cambio, falla cuando se impone una ley estatica unica sin dispersion ni metrica (`M08` estatico en DE421, `VSV pure` en Pantheon+, `VSV simple` en Saturno).

---

## Bloque 1: Sistema Solar VSV Ruta B + barrido de $g_{\mathrm{cut}}$ (JAX / DE421)

1. Actualizar `experiments/solar_system/solar_system_benchmark_jax.py`:
   - Agregar la **Luna** como cuerpo separado (para bajar el error de la Tierra de `1,006 km` a `~1 km`).
   - Implementar la aceleracion **1PN completa de Einstein-Infeld-Hoffmann (EIH)** de la metrica acustica (`M10` / Ruta B) + nucleo finito `M07` ($\Pi_c$) + termino galactico `M14` (`VSV fluid+cutoff`).
   - Migrar el integrador a **Yoshida simplectico de 4to orden** (conservacion de energia y momento angular a 100-1,000 anos).
   - Correr barrido $g_{\mathrm{cut}} \in [10^{-9}, 10^{-5}]\,\mathrm{m/s^2}$ contra NASA JPL `de421.bsp` (Mercurio a Neptuno/Pluton) para determinar la **cota observacional exacta de $g_{\mathrm{cut}}$** que satisface simultaneamente el Sistema Solar (Cassini/DE421) y el triunfo sobre MOND RAR y $\Lambda$CDM Abundance Matching en SPARC (`M14`).
2. Opcional GPU: exportar un notebook `.ipynb` listo para Colab GPU para corridas de 1,000 anos.

---

## Bloque 2: Tres nuevos teoremas candidatos (Derivacion + Lean 4)

1. **Teorema de no-go para fuerzas centrales $1/r^3$ en efemerides (`M08` + `formal/VSVFormal/M08_NoGoStatic.lean`):**
   - Demostrar analiticamente (y formalizar en Lean 4) que toda perturbacion puramente radial $+\epsilon_m GMm/r^3$ calibrada a los $43''$/siglo de Mercurio ($\epsilon_m = 6GM/c^2$) desplaza la frecuencia media orbital por $\Delta n/n \sim 3GM/(ac^2)$, violando DE421 y obligando a terminos dependientes de velocidad (metrica acustica 1PN de `M10`).
2. **Derivacion de `VSV fluid+cutoff` (`M14`) desde transicion de fase superfluido-normal:**
   - Obtener el corte exponencial $\exp(-g_{\mathrm{bar}}/g_{\mathrm{cut}})$ como destruccion del condensado superfluido por encima de un gradiente critico $g_{\mathrm{cut}}$, unificando SPARC y Cassini en un mecanismo fisico unico.
3. **Existencia de nucleo finito regular en `M00`/`M07` (`EXEC_02`):**
   - Escribir `verification/solve_m07_core_bvp.py` (`scipy.integrate.solve_bvp`) para la ODE no lineal de $\mathcal{U}(\rho) + \frac{\hbar^2}{8m^2\rho}|\nabla\rho|^2$ y verificar si la barrera $1/(\rho - \widehat{\Pi}\rho_0)^2$ genera nucleo finito regular y cola $1/r$ o Yukawa.

---

## Bloque 3: Coherencia de arboles de formulas y CI automatico

1. **GitHub Actions CI (`.github/workflows/verify.yml`):**
   - Ejecutar automaticamente en cada push `lake build` (Lean 4 en `formal/`) y `pytest verification/test_vsv_math.py` (SymPy/SciPy).
2. **Grafo de dependencias matematicas:**
   - Evaluar **Lean 4 Blueprint (`leanblueprint`)** o un generador automatico Graphviz/Mermaid desde `\label`/`\ref`/`\cite` de `M00`-`M14` mostrando en verde lo formalizado en Lean 4 y en amarillo/rojo lo abierto.

---

## Bloque 4: Cierre empirico de `M14` (cumulos) y `M12` (cosmologia)

1. **Cumulos de galaxias (`M14`):** incorporar catalogo real de cumulos (CLASH / Tian et al. 2020) para testear si `VSV fluid+cutoff` generaliza a escala de cumulos o requiere fase normal del fluido.
2. **Cosmologia (`M12` / `EXEC_04`):** evaluar dilatacion temporal SNIa, CMB FIRAS y DESI BAO para decidir si `M12` pivota a metrica FLRW acustica en expansion.
3. **Masa galactica $z \le 5$:** correr el estimador multibanda limpio (sin *leakage*) sobre `hlsp_jades_...fits` local, manteniendolo como benchmark fotometrico estandar.
