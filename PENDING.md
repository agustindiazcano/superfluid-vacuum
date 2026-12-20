# PENDING.md: Lista de pendientes con semaforo

Estado de todas las tareas pendientes del programa VSV.

Leyenda:
- 🔴 **Critico / Bloqueante:** errores matematicos activos o contradicciones entre modulos.
- 🟡 **Importante / Desarrollo:** derivaciones desde primeros principios, validacion formal/numerica y manuscritos faltantes.
- 🟢 **Mejora / Higiene:** orden del repositorio, metadatos, compilacion PDF y limpieza menor.

---

## 🔴 Critico / Bloqueante

- [ ] **Reconciliar la tension del modo longitudinal $c_L = c/\sqrt{6}$ (`M08`) con la ventana $0 \le \beta < 3/13$ (`M13`) y la supresion longitudinal (`M09`) dentro de `M00`:** ya existe el esqueleto unificado `M00/M00_unified_effective_action.tex`, pero falta cerrar cuantitativamente como conviven $c_L$ y $c$ sin violar cotas observacionales.

---

## 🟡 Importante / Desarrollo

- [ ] **Expandir `M00/M00_unified_effective_action.tex` al regimen no lineal:** pasar del Lagrangiano cuadratico actual a las ecuaciones no lineales completas acopladas a fuentes localizadas (para derivar el perfil de nucleo finito de `M07` sin postular Plummer).
- [ ] **Resolver numericamente el problema espectral de `M05`:** programar el determinante corregido de Widnall-Tsai (y version con $\Omega(r)$ variable en `Dedalus`/`SciPy`) y verificar si $\sigma_{\max}(\epsilon)$ tiene minimo de estabilidad.
- [ ] **Derivar el potencial regularizado de `M07` desde Poisson/Helmholtz:** reemplazar el potencial de Plummer postulado por la solucion exacta de una fuente extendida de radio $\sqrt{\Pi_c}$.
- [ ] **Escribir el manuscrito `M12/M12_cosmological_redshift.tex`:** formalizar el modelo cosmologico, reportar el resultado de `LIGHT2.py` ($\Delta\mathrm{AIC} = +8.9$ a favor de $\Lambda$CDM en Pantheon+ STAT+SYS) y abordar dilatacion temporal SNIa, espectro cuerpo negro del CMB y BAO.
- [ ] **Derivar los perfiles de flujo de `M10`:** intentar obtener $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ desde las ecuaciones dinamicas de `M00` en lugar de mantenerlos como hipotesis externas.
- [ ] **Extender pruebas formales en Lean 4 (`formal/`):** agregar `Mathlib` si se desea formalizar limites reales continuos (`Real.sqrt`, `Real.pi`, derivadas continuas); la base entera/racional exacta de `M01`, `M03`, `M07` y `M13` ya compila sin `sorry`.
- [ ] **Evaluar integracion de simuladores externos (Sistema Solar y curvas de rotacion galactica vs. SPARC):** revisar codigo/ecuaciones del usuario y decidir `experiments/` vs. `M14`.
- [ ] **Determinar pesos modales no lineales $A_{mk}$ en `M05/M05_appendix_helicity_variational.tex`:** paso pendiente para cerrar la formulacion variacional resonante.

---

## 🟢 Mejora / Higiene

- [ ] **Recompilar PDFs desactualizados:** solo `VSV` y `M01`-`M04` tienen PDF; falta compilar PDFs actualizados de `M05`-`M11` y `M13` tras las ediciones v0.4.
- [ ] **Limpiar formato roto en `index.md` y corregir `extract_info.py`:** varios titulos en `index.md` tienen `\textbf{` sin cerrar por la regex del script.
- [ ] **Sincronizar `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex`:** revisar menciones antiguas a $\phi$ en gravedad y confirmar resolucion del DOI de Zenodo (`10.5281/zenodo.19011253`).
- [ ] **Limpiar guiones largos (`---`) en prosa de `.tex` antiguos (`M01`-`M09`, `M11`, `VSV`):** alinearlos gradualmente con la regla de estilo de [`AGENTS.md`](AGENTS.md).
- [ ] **Mover scripts sueltos de la raiz (`bottle.py`, `bottle2.py`, `test.py`) a `experiments/`:** ordenar la raiz del repositorio y actualizar las rutas en `AGENTS.md` y `README.md`.
