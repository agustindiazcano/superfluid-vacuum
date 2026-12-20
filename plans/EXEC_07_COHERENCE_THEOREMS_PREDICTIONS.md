# EXEC_07: Auditoria de coherencia M00-M14, teoremas candidatos y experimentos predictivos

**Fecha:** 2026-12-20. **Origen:** lectura cruzada de M00, M07, M08, M10, M13, M14 (completos) y abstracts de M01-M06, M09, M11.

---

## 1. Errores e incoherencias encontrados (y estado)

| # | Modulo | Problema | Estado |
| :- | :- | :- | :- |
| 1 | M08 v0.6 / Lean `M00_YukawaSeparation` | Se interpretaba el apantallamiento Yukawa como "brecha de masa" del modo longitudinal y se concluia supresion de radiacion en pulsares. La rama de Bogoliubov es **sin brecha** ($\omega \to c_L k$); el Yukawa es solo la respuesta **estatica**. | Corregido en M08 y M00 (Prop. "Static screening is not a dynamical gap"). Falta renombrar docstring del modulo Lean. |
| 2 | M14 | La ley de saturacion $g(g-g_{bar}) = g_{bar} g_{sat}$ es **identica** a MOND con funcion "simple" $\mu(x)=x/(1+x)$. El $\Delta$BIC vs MOND RAR compara funciones de interpolacion, no teorias. | Declarado en M14 v0.2, VSV y README. |
| 3 | M14 | Cierre algebraico: sin conservacion de momento ni EFE; DF2 lo exige. | Declarado; propuesta QUMOND en M14 (Remark field). |
| 4 | Agente previo (Gemini) | Afirmo que binarias abiertas Gaia acotan $g_{cut}$. Falso: $g \sim 10^{-10} \ll g_{cut}$; testean forma "simple" + EFE. | Corregido en M14 limite (iv). |
| 5 | M13 / M07 | El potencial $1/r$ de presion se atribuia a la funcion de Green estatica de la densidad, pero M00 muestra que la densidad estatica es Yukawa. | Resuelto: es la presion de Bernoulli del flujo de fase ($\mathcal{K} = G\rho_0$). M00, M13 actualizados. |
| 6 | M13 | Metrica PG con signo $+2\mathbf{v}\cdot d\mathbf{x}\,dt$ (M10 usa $-$); citaba M12 (tired light, falsado) como fuente de la metrica y de $\widehat\Pi$; llamaba "teorema" a $\widehat\Pi = 1/4$. | Corregido. |
| 7 | M00, M09, M10, VSV, README, AGENTS | Referencias al politropo $\gamma = 1/6$ como vigente. | Corregido en todos. |
| 8 | M00 | Sin sector spin-2: no hay ondas gravitacionales tensoriales ni formula de cuadrupolo. | Registrado como hueco estructural principal (no resuelto). |
| 9 | M10/M12 | Flujo PG ($\nabla\cdot\mathbf{v} \propto -r^{-3/2}$) y flujo de Hubble ($3H$) violan continuidad con $\rho$ uniforme. | Registrado; misma fuente/sumidero para ambos. |

---

## 2. Lo comun entre lo chico y lo grande

Una sola estructura explica todos los modulos: el condensado $\psi = \sqrt{\rho}\,e^{i\theta}$.

- **Amplitud $\rho$ (corto alcance, escala $\xi_h = \hbar/2mc_L$):** piso de exclusion (M01-M03), operador Yukawa (M02), nucleo regular (M07, BVP), perfiles de cuantizacion (M13). Su respuesta estatica es apantallada.
- **Fase $\theta$ (largo alcance, sin brecha):** presion de Bernoulli $\Delta P = -\rho_0 GM/r$ = M07 lejano; metrica PG (M10); geodesicas Ruta B (M08); deriva lagrangiana (M11); flujo de Hubble = FLRW plano exacto (M12); regimen de baja aceleracion (M14).
- **Transversal $\mathbf{u}_\perp$:** luz (M09) y lensing (M10).

Puentes cuantitativos ya establecidos: $\mathcal{K} = G\rho_0$ (Bernoulli = M07); radio de equilibrio de flujos $r_0 = (2GM/H_0^2)^{1/3} \approx 1.4$ Mpc para $1.5\times10^{12} M_\odot$ (escala de la superficie de velocidad cero del Grupo Local; metrica de McVittie).

Las coincidencias numericas sin derivacion desde M00 se retiraron de este plan (ver `exploratory/disconnected_branches/README.md`).[^mond]

[^mond]: Relacion empirica conocida de MOND, no derivada en VSV: $g_{sat}/(cH_0) \approx 0.17$.

---

## 3. Teoremas / derivaciones candidatos (priorizados)

| Prioridad | Candidato | Tipo | Dificultad |
| :- | :- | :- | :- |
| 🔴 1 | **Bernoulli-Cassini:** $\gamma_{eff} = 1 - (1-s)c^2/2c_L^2$, $s = d\ln\mu_m/d\ln\rho$; con causalidad $c_L \le c$ fuerza $|1-s| < 4.6\times10^{-5}$ ($\mu_m \propto \rho$). | Algebraico, Lean puro (racionales) | Baja (SymPy ya en `test_ppn_m00.py`) |
| 🔴 2 | **Hubble flow = FLRW plano** y aceleracion de Euler $= \ddot a/a$ (M00 Prop.). Extender: ecuaciones de Friedmann desde Euler + fuente de medio. | Derivacion | Media |
| 🟡 3 | **Pozo de QUMOND bien planteado** para M14: $d(g\nu)/dg > 0$ (ya en Lean `M14_MonotonicityBound`) implica operador elliptico monotono -> existencia/unicidad (Browder-Minty). | Analisis funcional | Media-alta |
| 🟡 4 | **Fonones sin brecha vs pulsares:** potencia radiada por un binario acoplado a $\delta\rho$ con dispersion de Bogoliubov; cota de acoplamiento desde Hulse-Taylor. | Calculo | Media |
| 🟡 5 | **Conformal factor no-go:** $\Omega^2 \propto \rho/c_s$ con Bernoulli da $\eta = \tfrac12(1-\rho\Gamma_0/2)c^2/c_L^2$; cancelacion requiere $\rho\Gamma_0 = 2$, imposible para $\beta \ge 0$ (M13). | Algebraico, Lean | Baja |
| 🟢 6 | **Sector spin-2:** buscar si fluctuaciones del tensor de flujo $\partial_i v_j$ o elasticidad de cizalla completa (no solo MacCullagh) dan dos polarizaciones a velocidad $c$. | Investigacion | Alta |
| 🟢 7 | **Flujo con sumidero distribuido:** continuidad $\partial_t\rho + \nabla\cdot(\rho\mathbf{v}) = -Q$ que produzca PG y Hubble a la vez (McVittie). | Derivacion | Alta |

---

## 4. Experimentos con datasets reales que dan predicciones

| Prioridad | Test | Dataset publico | Prediccion VSV | Discrimina contra |
| :- | :- | :- | :- | :- |
| 🔴 1 | **M14 en forma de campo (QUMOND) + EFE** sobre DF2/DF4 y enanas de Andromeda | Literatura (van Dokkum 2018/2019; McConnachie 2012) | $\sigma$ con EFE autoconsistente | MOND RAR, $\Lambda$CDM |
| 🔴 2 | **Binarias abiertas Gaia DR3** | El-Badry et al. 2021 (Zenodo) | Boost de funcion "simple" con EFE galactico ($g_{ext} \approx 1.5\,g_{sat}$) | Newton (Banik 2024) y MOND RAR (Chae 2023) |
| 🟡 3 | **RAR por lensing debil** hasta $g \sim 10^{-15}$ | KiDS-1000 (Brouwer et al. 2021) | $\sqrt{g_{bar} g_{sat}}$ sin truncamiento hasta $r_0 \sim$ Mpc | $\Lambda$CDM (halos NFW) |
| 🟡 4 | **ETNOs / outer Solar System** ($g \sim g_{cut}$) | JPL Horizons, MPC; cotas INPOP/Cassini | Unico regimen donde VSV difiere de toda funcion MOND | MOND, GR |
| 🟡 5 | **Superficie de velocidad cero (McVittie)** | Catalogos de Karachentsev (Grupo Local, M81, Cen A) | $r_0 = (2GM/H_0^2)^{1/3}$ con correccion de flujo | Newton + $\Lambda$ |
| 🟢 6 | **Tully-Fisher a alto z** (solo si se adopta $g_{sat} \propto cH(z)$) | KROSS, KMOS3D | $\Delta\log V = \tfrac14\log[H(z)/H_0]$ (0.063 dex a $z=1$) | MOND con $a_0$ constante |
| 🟢 7 | **Fermi-LAT GRB 090510** | Fermi-LAT | M00 no tiene termino $k^4$ en el sector transversal: prediccion nula (el agente previo afirmo lo contrario) | Modelos LIV lineales |

Bloqueados por teoria: Hulse-Taylor / doble pulsar y GW170817 (requieren 3.4 y 3.6).

---

## 5. Criterios

- Aceptacion: cada test con prediccion escrita **antes** de mirar datos, codigo en `experiments/` o `M14/`, sin leakage, resultado en CSV.
- Falsacion: si binarias abiertas dan Newton puro a $>5\sigma$ con EFE incluido, la funcion "simple" con $f_s = 1$ en $g \ll g_{cut}$ queda excluida y M14 debe reabrirse.
