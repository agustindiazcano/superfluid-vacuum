# Known Issues, Technical Gaps & Pending Fixes (VSV v0.1)

Este documento registra las inconsistencias fisicas, derivaciones circulares, errores matematicos, documentos desactualizados y pendientes de higiene del repositorio **Volumetric Superfluid Vacuum (VSV)**. Sigue las reglas de [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md) (reglas 4, 5, 7, 11 y 16) y [`AGENTS.md`](AGENTS.md).

---

## 1. Tensiones físicas e inconsistencias entre módulos (Prioridad Alta)

### 1.1 Tres ecuaciones de estado incompatibles entre M08, M09 y M13
Actualmente el sustrato cambia de ecuación de estado según el paper:
- **M09 (`M09/M09_transverse_maxwell_recovery.tex`):** asume incompresibilidad estricta ($\nabla \cdot \mathbf{v} = 0$, densidad constante) para suprimir modos longitudinales y recuperar Maxwell con elasticidad rotacional tipo MacCullagh.
- **M08 (`M08/M08_polytropic_perihelion.tex`):** ~~politropo $\gamma = 1/6$~~ **resuelto en v0.6:** el politropo estatico queda falsado (teorema no-go + DE421) y M08 pasa a Ruta B (geodesicas temporales de la metrica acustica de M10). La nueva condicion es incompresibilidad a 1PN: $|\eta| < 1.15\times 10^{-5}$ (Cassini, Prop. 4.5 de M08 v0.6).
- **M13 (`M13/M13_emergent_quantization.tex`):** introduce un potencial explícito $\mathcal{U}(\rho) = \frac{\lambda}{2}(\rho - \rho_{\mathrm{sat}})^2 + \frac{\mu}{(\rho - \rho_{\mathrm{floor}})^2}$ con piso de exclusión $\rho_{\mathrm{floor}} = \Pi \rho_{\mathrm{sat}}$.

**Qué falta:** derivar los tres regímenes (onda transversal sin modo longitudinal, estratificación débil post-newtoniana y perfil acústico $1/c_s^2$) como límites controlados de **una sola ecuación de estado / acción efectiva**.

### 1.2 Tension longitudinal vs. transversal en M08 ($\gamma = 1/6$) [RESUELTA en M08 v0.6]
**Estado 2026-12-20:** cerrada. Con Ruta B ya no se requiere $c_L = c/\sqrt{6}$; el limite incompresible de M09 es compatible (sujeto a $\alpha = c_{L,0}^2/c^2 \le 1$ de `M00_StabilityCausality.lean`). Nuevos problemas abiertos que hereda Ruta B: (i) el flujo PG $v \propto r^{-1/2}$ no conserva masa con $\rho$ uniforme ($\nabla\cdot\mathbf{v} \ne 0$, requiere sumidero distribuido); (ii) recuperar EIH desde superposicion de flujos (no lineal en $|\mathbf{v}|^2$); (iii) $\dot{P}_b$ de Hulse-Taylor cuantitativo. Historial:
En M08 (`Remark 4.1`, corregido) se separo explicitamente la velocidad transversal $c = \sqrt{\mu_m/\rho_0}$ (de M09) de la velocidad longitudinal barotropica $c_L = \sqrt{\gamma \Psi_{\mathrm{vac}}/\rho_0} = c/\sqrt{6} \approx 0.408\,c$, eliminando la contradiccion algebraica $c_s = c \implies \gamma = 1$. Queda abierto reconciliar la existencia de este modo longitudinal compresible $c_L$ con la restriccion de incompresibilidad macroscopica de M09.

### 1.2b Nuevas tensiones detectadas en la auditoria de coherencia (2026-12-20)
- **Sin sector spin-2 (M00):** la accion propaga un modo escalar (Bogoliubov) y uno vectorial (MacCullagh). No hay ondas gravitacionales con dos polarizaciones tensoriales, ni formula de cuadrupolo, ni explicacion de $|c_{GW}-c|/c < 10^{-15}$.
- **Bernoulli-Cassini (M00, M08):** el flujo PG estratifica $\delta\rho/\rho_0 = -GM/(rc_L^2)$; si $c^2 = \mu_m/\rho$ varia, $\gamma_{eff} = 1-(1-s)c^2/2c_L^2$. Cassini exige $\mu_m \propto \rho$ o $c_L \gtrsim 147c$ (fuera de la ventana causal).
- **Continuidad del flujo (M10, M12):** PG y Hubble requieren fuente/sumidero de medio.
- **Fonones sin brecha:** el apantallamiento Yukawa (M02, M07, Lean `M00_YukawaSeparation`) es estatico; la rama dinamica es sin brecha, asi que puede haber radiacion longitudinal en binarios.
- **M14 = MOND "simple" + corte:** la ventaja sobre MOND RAR en SPARC es de forma de la funcion de interpolacion; lo especifico de VSV es $g_{cut}$.

### 1.2c Huecos estructurales de la auditoria Gate 1 (2026-12-20, `plans/AUDIT_01_M00_COHERENCE.md`)
- **Acoplamiento de la luz $u_\perp$ al flujo $v$ (Condicional):** el modo transversal advectado tiene el cono nulo exacto de PG en orden eikonal; la cizalla $(u\cdot\nabla)v$ es de orden $|\nabla v|/\omega \sim 10^{-14}$ y no hay birrefringencia. $\gamma = 1$ depende de $\mu_m \propto \rho$ (tarea 1.2).
- **WEP, $V_d/m$ (Condicional):** sumar Arquimedes y la geodesica duplica la gravedad (2g). Si el mecanismo es el empuje, la WEP exige $\rho_0 V_d/m = 1$ universal a $10^{-12}$ (MICROSCOPE $|\eta|<10^{-15}$); M00 no lo deriva.
- **Sumidero en el vacio exterior (Condicional):** $\nabla\cdot\mathbf{v} = 3H - \tfrac32\sqrt{2GM}\,r^{-3/2}$ (la potencia correcta es $r^{-3/2}$, no $r^{-5/2}$). Con $\rho=\rho_0$ exige una fuente distribuida; con $S=0$, $\rho\propto r^{-3/2}$ hace variar $G=\mathcal{K}/\rho$ (excluido por LLR, $|\dot G/G|<10^{-13}$/yr).
- **Marco preferente $\alpha_{1,2,3}$ (Condicional, corregido):** si los flujos se suman como velocidades galileanas aparecen $\mathbf{w}\cdot\mathbf{v}_{in}$ y $\mathbf{v}_1\cdot\mathbf{v}_2\propto\sqrt{M_1M_2}$ (17,6 veces Newton a 1 UA): esa prescripcion queda falsada, pero no es de M00. Con $c_L = c$ la accion cuadratica es invariante de Lorentz (`test_m00_quadratic_action_is_lorentz_invariant_at_cL_equal_c`). Falta la ley de flujo de una fuente en movimiento sin perder el lensing (con $c_s = c$ la metrica de Bilic es conforme) (tarea 1.7). Los benchmarks DE421 usan EIH de RG.
- **Arrastre de marcos (Condicional, corregido):** solo con la fase irrotacional el arrastre es nulo, pero el sector transversal MacCullagh da el rotlet $\mathbf{J}\times\mathbf{r}/r^3$, la forma exacta de Lense-Thirring, y M14 pone al Sistema Solar en fase normal. Falta derivar la amplitud $2GJ/c^2$.
- **Espin 2 (no-go VERIFICADO, para fluido y solido elastico):** `formal/VSVFormal/M00_Spin2NoGo.lean` y `verification/test_m00_dof.py`.
- **Dispersion de alta energia (Condicional, pasa):** M00 cuadratico da $\omega^2=c^2k^2$ exacto; cualquier longitud de gradiente en la rama fotonica debe ser $< 2\times10^{-26}$ m (Fermi-LAT, GRB 090510).
- **Eot-Wash y espectroscopia (Abierto):** el par $(\alpha,\xi)$ del sector Yukawa (M02, M07) y el corrimiento 1S-2S/Lamb por el nucleo de M07/M13 no estan calculados (tareas 5.1 y 5.3).

### 1.2d Evidencia no trazable a datos (auditoria de procedencia, 2026-12-20)
Regla: un resultado empirico solo cuenta si el script lee los datos publicados desde un archivo con fuente y calcula el veredicto. Estado de cada caso:

| # | Resultado afectado | Problema | Estado |
| --- | --- | --- | --- |
| E1 | Cumulos CLASH: factor $2.73$, RMS $0.436$ dex (`M14/cluster_benchmark_clash.py`) | 8 filas escritas a mano como "bins representativos" de Tian et al. 2020, sin archivo ni tabla citable | **Pendiente de reverificacion.** El script ya lee `M14/data/clash_tian2020.csv` (columna `source` obligatoria) y no corre sin el; falta cargar las 84 mediciones publicadas |
| E2 | Filtro CMB/FIRAS y Etherington (`M12/test_cosmology_hard_filters.py`) | Imprime "FALSIFIED"/"PASS" sin leer el espectro | **Resuelto:** `M12/firas_fit.py` ajusta el espectro publicado (`M12/data/firas_monopole_spec_v1.txt`, LAMBDA): cuerpo negro $\chi^2 = 45/41$, $T = 2{,}7250$ K, $\mu = (-0{,}9 \pm 3{,}4)\times10^{-5}$, $y = (0{,}1 \pm 3{,}6)\times10^{-6}$; luz cansada con $\varepsilon = (1+z)^3$ limitada a $z < 3{,}3\times10^{-5}$ (solo error estadistico, sin calibracion absoluta) |
| E3 | Dilatacion temporal SNIa: "$200.6\sigma$" | No analiza curvas de luz: divide dos numeros de resumen escritos en el codigo ($1.003/0.005$). Solo usa el error estadistico y el valor de Blondin et al. 2008 no esta verificado | **A verificar** con los papers (DES-SN5YR, White et al. 2024; Blondin et al. 2008). La exclusion de la luz cansada no depende de este numero |
| E4 | Ventana $g_{cut} \le 5.6\times10^{-7}$ m/s$^2$ (DE421) | El criterio de aprobacion usa tolerancias sin fuente (Saturno 0,1 km, Neptuno 10 km sobre la diferencia con EIH), no la incertidumbre real de las efemerides | **A verificar** (tarea 2.1 de EXEC_08) |
| E5 | Senal de Sedna/ETNOs ("3.767 km en 20 anos") | Integra desde el perihelio con solo $(a, e)$, sin efemeride real ni reajuste de orbita | **Escenario, no prediccion observable** (tarea 2.1) |
| E6 | DF2/DF4: "$3.73\sigma$ sin EFE, $0.9\sigma$ con EFE" | $g_{ext}$ supuesto a partir de una masa y una distancia aproximadas del huesped | **Condicional** al $g_{ext}$ supuesto (tarea 2.2) |
| E7 | Chequeo de Cassini en `M14/sparc_benchmark.py` | Imprimia "(PASSED)" sin comparar con la cota | **Resuelto:** compara con $10^{-14}$ m/s$^2$ |
| OK | DESI DR1 BAO (12 valores en el codigo) | Escritos a mano pero con tabla citada (DESI 2024, Tabla 1) | Aceptable; pasar a un archivo de datos |
| OK | Pantheon+, SPARC, DE421, COSMOS-Web, JADES | Se leen de archivos publicados | Trazables |

### 1.3 Errores matematicos corregidos en M13 (`M13/M13_emergent_quantization.tex`)
- **Corregido (dimensiones en Ec. 15-18):** se reemplazo $w = |\nabla P_m|^2/(2\rho_m c_0^2)$ ($\mathrm{J/m^5}$) por la densidad de energia de presion cuantica de Madelung $w_Q = \xi_h^2 |\nabla P_m|^2 / (2\rho_m c_0^2)$ con longitud de coherencia $\xi_h = \hbar/(2m c_0)$, dimensionally exacta ($\mathrm{J/m^3}$) y con $[\gamma_Q/r^4] = \mathrm{kg/m^3}$. Se distingue explicitamente de la energia compresiva bulk $w_{\mathrm{comp}} = (\Delta P)^2/(2\rho_m c_0^2) \propto 1/r^2$.
- **Corregido (signo de $\Gamma_0$ en Corolario 2.1):** se reemplazo el limite *hard-core* ($\beta \gg 1$, que daba $\Gamma_0 < 0$ y un potencial repulsivo $C < 0$ sin estados ligados) por la condicion de admisibilidad de estados ligados $0 \le \beta < (1-\widehat{\Pi})/(3+\widehat{\Pi}) = 3/13 \approx 0.2308$, que garantiza $\Gamma_0 > 0$ y $C > 0$.
- **Corregido (notacion $\widehat{\Pi}$ vs. $\Pi_c$ y bibliografia):** se separo $\widehat{\Pi} = 1/4$ (adimensional) de $\Pi_c = \Pi_0 \widehat{\Pi}$ ($[\mathrm{m}^2]$), se corrigio el factor $6$ faltante en $\beta$ en L1, y se reemplazo `B.~N.~Nacer` por `A.~Diaz-Cano` en la bibliografia.

### 1.4 Circularidad en resultados clave
- **M06 (`M06/M06_pressure_interaction_law.tex`, Prop. 7.1):** `Remark 7.1` ahora aclara explicitamente que la identidad $F_{\mathrm{micro}}^{(\mathrm{sat})} = F_{UG}^{(0)}$ es una identidad algebraica de autoconsistencia (por despejar y sustituir $T_{\mathrm{ref}}^2$), no una derivacion dinamica independiente.
- **M08 (`M08/M08_polytropic_perihelion.tex`):** resuelto en v0.6: el ajuste $\gamma = 1/6$ ya no existe; el perihelio sale sin parametros libres de la metrica acustica (Ruta B). La circularidad se traslada a la hipotesis del perfil de flujo $\mathbf{v}(r)$ de M10.
- **M10 (`M10/M10_acoustic_metric_lensing.tex`):** el campo de flujo rotacional $\mathbf{v}_{\mathrm{rot}} = \frac{2G}{c^2 r^3}(\mathbf{J}\times\mathbf{r})$ ya está etiquetado explícitamente como hipótesis en v0.4, pero derivar su coeficiente desde dinámica del medio sigue abierto.

### 1.5 Aislamiento de $\phi$ (razón áurea)
- **Corregido en v0.4:** $\phi$ fue eliminado de las ecuaciones macroscópicas de gravedad y termodinámica en `M06`, `M07`, `M08`, `M10` y de la conjetura de estructura fina en `M13`.
- **Cuarentena (dic 2026):** `M04` y `M05` se movieron a `exploratory/disconnected_branches/`; no derivan de la accion M00 y quedan fuera del programa de gravedad/cosmologia.
- **Pendiente en M04/M05:** $\phi$ queda aislado exclusivamente al subproblema de estabilidad no-resonante KAM en vórtices (`M04`, `M05`). Falta resolver numéricamente el determinante de Widnall–Tsai en `M05` para verificar si existe un mínimo de estabilidad real (en $\phi^{-2}$ o en otro valor).

---

## 2. Estado empírico de M12 (Cosmología / Pantheon+)

El test real con `Pantheon+SH0ES` y covarianza completa `STAT+SYS` (`M12/LIGHT2.py` → `M12/M12_pantheon_fit_v4.png`) arrojó:
- **$\Lambda$CDM (2 parámetros):** $\chi^2/\mathrm{dof} = 0.8839$, $\mathrm{AIC} = 1407.7$
- **VSV-$\beta$ (2 parámetros, $\beta \approx 0.710$):** $\chi^2/\mathrm{dof} = 0.8895$, $\mathrm{AIC} = 1416.6$ ($\Delta\mathrm{AIC} = +8.9$ en contra de VSV-$\beta$)
- **VSV pure (1 parámetro):** $\chi^2/\mathrm{dof} = 0.951$, $\mathrm{AIC} = 1512.7$ ($\Delta\mathrm{AIC} = +105.0$ en contra)

**Pendientes en M12:**
1. Escribir el manuscrito técnico `M12` formalmente (el antiguo `M12/LIGHT.tex` era una transcripción de chat y fue limpiado).
2. Derivar $D_L(z)$ y el parámetro $\beta$ desde la ecuación de estado del medio en lugar de usar una ley de potencias fenomenológica.
3. Enfrentar los tests cosmológicos duros que históricamente descartan *tired light*: **dilatación temporal en curvas de luz de SNIa** (Blondin et al. 2008), **espectro cuerpo negro del CMB**, **test de brillo superficial de Tolman** y **BAO**.

---

## 3. Documentos desactualizados frente a `RESEARCH_PROTOCOL.md`

- **`M10/M10_acoustic_metric_lensing.tex`:** quedó con el tono anterior al protocolo (*"Theory of Everything (TOE) candidate"*, *"flawlessly recovering"*, *"completely replaced"*, *"seals the VSV program"*). Debe reescribirse con lenguaje frío y condicional (como ya se hizo en M08 y M09), etiquetando explícitamente los lemas de $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}(\mathbf{r})$ como hipótesis/ansätze.
- **`M00`:** figura en `index.md` como carpeta pendiente/vacía (el antiguo borrador de *Effective Master Action* no fue migrado aún a `v0.1` ni reconciliado con la ecuación de estado de M13).
- **`README.md`:** la sección *Repository Structure* menciona carpetas antiguas (`prior-art/`, `M-series/`, `experiments/`, `notes/`, `figures/`) que no coinciden con la estructura actual (`VSV/`, `M01/`–`M13/`, scripts en raíz). Conviene sincronizarla.
- **DOI de Zenodo (`10.5281/zenodo.19011253`):** verificar que esté publicado y resuelva antes de citarlo como activo en `VSV/vsv_foundations_short.tex` y `VSV/vsv_foundations_extended.tex`.

---

## 4. Higiene del repositorio ya corregida vs. pendiente

- [x] **Corregido:** Tono y estatus epistemológico de `M10/M10_acoustic_metric_lensing.tex` (v0.4: eliminadas frases tipo *"TOE candidate"*, *"flawlessly recovering"*, *"completely replaced"*, *"seals the VSV program"*; $\mathbf{v}(r)$ y $\mathbf{v}_{\mathrm{rot}}$ etiquetados como `Hypothesis`).
- [x] **Corregido:** Eliminado $\phi$ de las leyes de gravedad y termodinámica en `M06`, `M07`, `M08`, `M10` y de la conjetura de estructura fina en `M13`.
- [x] **Corregido:** Autor erróneo en `M13/M13_emergent_quantization.tex` (`Badre Nassim Nacer` → `Agustin Diaz-Cano`, conservando su ORCID `0009-0001-4336-490X`).
- [x] **Corregido:** Eliminado `M12/LIGHT.tex` (era una transcripción cruda de chat con IA que incluía texto irrelevante) y actualizado `index.md`.
- [ ] **Pendiente:** Limpiar formato roto en títulos de `index.md` (algunos tienen `\textbf{...` sin cerrar porque fueron extraídos con regex por `extract_info.py`).
- [ ] **Pendiente:** Mover scripts experimentales sueltos de la raíz (`bottle.py`, `bottle2.py`, `bottle*.mp4`, `test.py`) a una subcarpeta `experiments/` o `simulations/` para mantener limpia la raíz.
- [x] **Corregido:** Inicializado Git con `.gitignore`, conectado al remoto `agustindiazcano/superfluid-vacuum`.
