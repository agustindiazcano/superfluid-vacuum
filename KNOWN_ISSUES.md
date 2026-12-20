# Known Issues, Technical Gaps & Pending Fixes (VSV v0.1)

Este documento registra las inconsistencias fisicas, derivaciones circulares, errores matematicos, documentos desactualizados y pendientes de higiene del repositorio **Volumetric Superfluid Vacuum (VSV)**. Sigue las reglas de [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md) (reglas 4, 5, 7, 11 y 16) y [`AGENTS.md`](AGENTS.md).

---

## 1. Tensiones físicas e inconsistencias entre módulos (Prioridad Alta)

### 1.1 Tres ecuaciones de estado incompatibles entre M08, M09 y M13
Actualmente el sustrato cambia de ecuación de estado según el paper:
- **M09 (`M09/M09_transverse_maxwell_recovery.tex`):** asume incompresibilidad estricta ($\nabla \cdot \mathbf{v} = 0$, densidad constante) para suprimir modos longitudinales y recuperar Maxwell con elasticidad rotacional tipo MacCullagh.
- **M08 (`M08/M08_polytropic_perihelion.tex`):** asume una ecuación politrópica $P_m = \kappa \rho_m^\gamma$ con $\gamma = 1/6 \approx 0.167$ (medio altamente compresible; versión v0.4 sin $\phi$) para que $\rho_m(r)$ caiga cerca del Sol y genere la precesión de Mercurio.
- **M13 (`M13/M13_emergent_quantization.tex`):** introduce un potencial explícito $\mathcal{U}(\rho) = \frac{\lambda}{2}(\rho - \rho_{\mathrm{sat}})^2 + \frac{\mu}{(\rho - \rho_{\mathrm{floor}})^2}$ con piso de exclusión $\rho_{\mathrm{floor}} = \Pi \rho_{\mathrm{sat}}$.

**Qué falta:** derivar los tres regímenes (onda transversal sin modo longitudinal, estratificación débil post-newtoniana y perfil acústico $1/c_s^2$) como límites controlados de **una sola ecuación de estado / acción efectiva**.

### 1.2 Contradicción termodinámica interna en M08 ($\gamma = 1/6$ vs. $c_s = c$)
En M08 se combinan simultáneamente:
1. $P_m = \kappa \rho_m^\gamma$ con $\gamma = 1/6 \approx 0.167$,
2. $\Psi_{\mathrm{vac}} = \rho_0 c^2$ (Lema de escala de energía),
3. $c_s = c$.

En termodinámica de fluidos barotrópicos, $c_s^2 = dP_m/d\rho_m = \gamma P_m/\rho_m = \gamma c^2$. Para que $c_s = c$ se requiere $\gamma = 1$, no $\gamma = 1/6$. Hay que resolver si $c$ es exclusivamente la velocidad transversal ($\sqrt{\mu_m/\rho_m}$) desacoplada de la compresibilidad longitudinal, y en ese caso justificar por qué $\Psi_{\mathrm{vac}} = \rho_0 c^2$ en vez de $\rho_0 c_L^2$.

### 1.3 Errores matemáticos abiertos en M13 (`M13/M13_emergent_quantization.tex`)
- **Error dimensional en Ec. (15)–(18):** la densidad de energía elástica se escribe como $w(r) = |\nabla P_m(r)|^2/(2\rho_m c_0^2)$, que tiene unidades de $\mathrm{J/m^5}$ en vez de $\mathrm{J/m^3}$ (sobra $\mathrm{m}^{-2}$). En acústica, la densidad de energía elástica es $(\Delta P)^2/(2\rho_m c_0^2)$, lo que produce $1/r^2$ y no $1/r^4$.
- **Error de signo en $\Gamma_0$ (Teorema 2.1 y Ec. 12):** en el límite *hard-core* ($\beta \gg 1$), $\Gamma_0 \approx -13/(3\rho_{\mathrm{sat}}) < 0$. Con $\Delta P < 0$ cerca del protón, esto da $C = \Gamma_0 \mathcal{K} M / c_0^4 < 0$, es decir un potencial de Coulomb **repulsivo** (sin estados ligados ni espectro del hidrógeno).
- **Mezcla de unidades de $\Pi$:** en la misma sección $\Pi = 1/4$ se usa adimensional (Ec. 7) y con dimensiones de $\mathrm{m}^2$ ($\sqrt{r^2 + \Pi}$ en Ec. 10).

### 1.4 Circularidad en resultados clave
- **M06 (`M06/M06_pressure_interaction_law.tex`, Prop. 7.1):** la identidad exacta $F_{\mathrm{micro}}^{(\mathrm{sat})} = F_{UG}^{(0)}$ es tautológica porque $T_{\mathrm{ref}}^2$ se define despejándolo de la misma condición de continuidad de presión que luego se vuelve a sustituir (cancelando $\omega_{\mathrm{spin}}$).
- **M08 (`M08/M08_polytropic_perihelion.tex`):** $\gamma = 1/6$ ya fue rebajado correctamente a *identificación condicional* (ajuste a Mercurio) y limpiado de $\phi$, pero sigue sin derivación independiente desde M01/M02/M13.
- **M10 (`M10/M10_acoustic_metric_lensing.tex`):** el campo de flujo rotacional $\mathbf{v}_{\mathrm{rot}} = \frac{2G}{c^2 r^3}(\mathbf{J}\times\mathbf{r})$ ya está etiquetado explícitamente como hipótesis en v0.4, pero derivar su coeficiente desde dinámica del medio sigue abierto.

### 1.5 Aislamiento de $\phi$ (razón áurea)
- **Corregido en v0.4:** $\phi$ fue eliminado de las ecuaciones macroscópicas de gravedad y termodinámica en `M06`, `M07`, `M08`, `M10` y de la conjetura de estructura fina en `M13`.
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
