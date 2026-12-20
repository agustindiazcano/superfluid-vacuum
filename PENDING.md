# PENDING.md: Lista de pendientes con semaforo

Estado de todas las tareas pendientes del programa VSV.

Leyenda:
- 🔴 **Critico / Bloqueante:** errores matematicos activos o contradicciones entre modulos.
- 🟡 **Importante / Desarrollo:** derivaciones desde primeros principios, validacion formal/numerica y manuscritos faltantes.
- 🟢 **Mejora / Higiene:** orden del repositorio, metadatos, compilacion PDF y limpieza menor.

---

## 🔴 Critico / Bloqueante

- [ ] **Corregir error dimensional en `M05` Ec. (14)** (`M05/M05_hollow_core_spectral.tex`): $\chi = 2V_0/(a\Omega_a)$ es adimensional y se suma a $dP/dr$ ($[P]/\mathrm{m}$). Reemplazar por la condicion linealizada correcta de Euler con $\frac{2mV_0}{a^2\Omega_a}$ y el factor de Rayleigh $(1 - 2V_0^2/(a^2\Omega_a^2))^{-1}$.
- [ ] **Unificar la ecuacion de estado entre `M08`, `M09` y `M13`** (crear `M00`): hoy `M09` asume incompresibilidad estricta, `M08` asume politropo con $\gamma = 1/6$ ($c_L = c/\sqrt{6}$), y `M13` usa el potencial $\mathcal{U}(\rho)$ con $0 \le \beta < 3/13$. Falta derivar los tres regimenes desde una sola accion efectiva.
- [ ] **Resolver la tension del modo longitudinal $c_L = c/\sqrt{6}$ en `M08` vs. `M09`:** explicar fisicamente por que el modo longitudinal compresible de `M08` no viola las cotas observacionales ni contradice la supresion longitudinal de `M09`.

---

## 🟡 Importante / Desarrollo

- [ ] **Crear `M00/M00_unified_effective_action.tex`:** accion maestra unificada (elasticidad rotacional + potencial de exclusion $\mathcal{U}(\rho)$ + presion cuantica de Madelung) y derivacion variacional de los sectores transversal y longitudinal.
- [ ] **Resolver numericamente el problema espectral de `M05`:** programar el determinante corregido de Widnall-Tsai (y version con $\Omega(r)$ variable) en Python/SciPy y verificar si $\sigma_{\max}(\epsilon)$ tiene minimo de estabilidad.
- [ ] **Derivar el potencial regularizado de `M07` desde Poisson/Helmholtz:** reemplazar el potencial de Plummer postulado por la solucion exacta de una fuente extendida de radio $\sqrt{\Pi_c}$.
- [ ] **Escribir el manuscrito `M12/M12_cosmological_redshift.tex`:** formalizar el modelo cosmologico, reportar el resultado de `LIGHT2.py` ($\Delta\mathrm{AIC} = +8.9$ a favor de $\Lambda$CDM en Pantheon+ STAT+SYS) y abordar dilatacion temporal SNIa, espectro cuerpo negro del CMB y BAO.
- [ ] **Derivar los perfiles de flujo de `M10`:** intentar obtener $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ desde las ecuaciones dinamicas de `M00` en lugar de mantenerlos como hipotesis externas.
- [ ] **Instalar Lean 4 (`elan`/`lake`) y formalizar teoremas clave en `formal/`:**
  - [ ] `M13`: derivacion de $\Gamma_0$ y condicion exacta $\Gamma_0 > 0 \iff 0 \le \beta < 3/13$.
  - [ ] `M01`: unicidad del minimo de $\mathcal{J}$ y $\Pi = 1/(D+1)$.
  - [ ] `M07`: maximo unico de $F(r)$ en $r_* = \sqrt{\Pi_c/2}$.
  - [ ] `M03`: cota $1/4 < 1 - \pi/(3\sqrt{2}) < 1/3$.
- [ ] **Crear suite de verificacion simbolica y dimensional en Python (`verification/`):** tests con SymPy/pytest para auditar automaticamente unidades y algebra de `M01`-`M13`.
- [ ] **Determinar pesos modales no lineales $A_{mk}$ en `M05/M05_appendix_helicity_variational.tex`:** paso pendiente para cerrar la formulacion variacional resonante.

---

## 🟢 Mejora / Higiene

- [ ] **Recompilar PDFs desactualizados:** solo `VSV` y `M01`-`M04` tienen PDF; falta compilar PDFs actualizados de `M05`-`M11` y `M13` tras las ediciones v0.4.
- [ ] **Limpiar formato roto en `index.md` y corregir `extract_info.py`:** varios titulos en `index.md` tienen `\textbf{` sin cerrar por la regex del script.
- [ ] **Sincronizar `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex`:** revisar menciones antiguas a $\phi$ en gravedad y confirmar resolucion del DOI de Zenodo (`10.5281/zenodo.19011253`).
- [ ] **Limpiar guiones largos (`---`) en prosa de `.tex` antiguos (`M01`-`M09`, `M11`, `VSV`):** alinearlos gradualmente con la regla de estilo de [`AGENTS.md`](AGENTS.md).
- [ ] **Mover scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) a `experiments/`:** ordenar la raiz del repositorio y actualizar las rutas en `AGENTS.md` y `README.md`.
