# Auditoría de VSV para energía, dinámica espacial y fusión civil

**Base revisada:** `40237163421b48c86809b964c7d65f448575ee8d`. Alcance documental y de cálculo independiente. Se distinguen postulados, consecuencias matemáticas, ajustes a datos y analogías. Los umbrales propuestos son criterios para pruebas futuras, salvo cuando se cita explícitamente una medida.

**Resultado prioritario.** La corrección orbital de M14 puede ejercer un torque neto sobre los cuerpos aun con el retroceso solar que compensa la fuerza total. Antes de atribuirle una señal orbital conviene verificar el balance de momento angular. El resultado afecta a la implementación de varios cuerpos analizada. No determina la magnitud de un efecto en el Sistema Solar.

| Área | Qué se sostiene | Qué queda abierto |
|---|---|---|
| Termohidrodinámica | Presión barotrópica y dispersión longitudinal | Temperatura, entropía, transporte y disipación |
| Electromagnetismo | Las cuatro ecuaciones de Maxwell en vacío bajo un mapeo transversal | Cargas, corrientes y trabajo sobre materia |
| Magnetohidrodinámica (MHD) | Analogía entre ondas de tensión | Dinámica de plasma y realimentación del campo |
| Dinámica espacial | Corrección de aceleración contrastable | Ley de varios cuerpos, conservación y reajuste orbital |
| Energía y propulsión civil | Las perturbaciones portan energía y pueden transportar momento | Fuente neta y acoplamiento controlable a un vehículo |
| Fusión eléctrica | Métodos de análisis espectral potencialmente transferibles | Predicciones de transporte, confinamiento y ganancia eléctrica |

La [hoja de ruta experimental, §3](EXPERIMENTS_AND_MATH_ROADMAP.md) ya propone analogías en condensados, aplicaciones a plasmas y fusión, y discute límites energéticos. La afirmación de transferencia directa requiere una prueba cuantitativa. [M05 está separado del núcleo M00](../exploratory/disconnected_branches/README.md). En el [plan maestro](EXEC_08_MASTER_ROADMAP.md) y su [manifiesto](roadmap_manifest.json) encontré pruebas gravitatorias concretas, pero no una cadena equivalente de validación térmica o MHD.

## 1. Torque adicional de M14

### Derivación sobre el código

En [accel_vsv_route_b](../experiments/solar_system/solar_system_benchmark_jax.py#L180-L200) se suma una corrección a las ecuaciones de Einstein, Infeld y Hoffmann (EIH) a primer orden posnewtoniano. Se usa la **aceleración newtoniana total** de cada cuerpo, incluidas las interacciones entre planetas. Con núcleo de Plummer nulo y $g_i=|\mathbf a_i^N|>0$,

$$
f_i=\frac{\sqrt{g_i^2+4g_i g_{\rm sat}}-g_i}{2g_i}
\exp(-g_i/g_{\rm cut}),\qquad
\delta\mathbf F_i=m_i f_i\mathbf a_i^N.
$$

Las tres aceleraciones se expresan en las mismas unidades (SI o UA/día² en el código). El factor es adimensional. El código trunca el argumento positivo de la exponencial a 700, límite irrelevante en el ejemplo. Al cuerpo central se le asigna $\delta\mathbf F_0=-\sum_{i>0}\delta\mathbf F_i$. Por eso la fuerza adicional total se anula y el torque de esa corrección es independiente del origen instantáneo elegido.

Sean $\mathbf r_i$ las posiciones respecto del Sol y $r_{ij}=|\mathbf r_j-\mathbf r_i|$. El retroceso solar tiene brazo cero y la parte solar de cada fuerza es radial. Las contribuciones mutuas de dos planetas dan

$$
\begin{aligned}
\delta\boldsymbol\tau_{ij}
&=\frac{Gm_im_j}{r_{ij}^3}
\left[f_i\mathbf r_i\times(\mathbf r_j-\mathbf r_i)
+f_j\mathbf r_j\times(\mathbf r_i-\mathbf r_j)\right]\\
&=\frac{Gm_im_j}{r_{ij}^3}(f_i-f_j)\mathbf r_i\times\mathbf r_j .
\end{aligned}
$$

El resultado tiene unidades de N·m en SI. Con suavizado común se reemplaza el denominador por $(r_{ij}^2+a^2)^{3/2}$. La suma puede cancelarse por simetría. Para un único planeta, posiciones colineales o factores iguales el torque considerado se anula. Tres cuerpos bastan para exhibir el caso general.

### Comprobación reproducida en Python estándar

Reimplementación independiente de la corrección instantánea, sin integrar órbitas ni ejecutar JAX. En unidades coherentes normalizadas se toman $g_{\rm sat}=0.001$, $g_{\rm cut}=1$. Los valores de $g_i$ se calculan desde la geometría. El último control reemplaza ambos factores por uno.

```python
from math import hypot, exp, sqrt, isclose

# G = 1, masas (1, 0.1, 0.2), posiciones (0,0), (1,0), (0,2)
d3 = sqrt(5)**3
a1 = (-1 - 0.2/d3, 0.4/d3)
a2 = (0.1/d3, -0.25 - 0.2/d3)
def f(a):
    g = hypot(*a)
    return 0.5*(sqrt(g*g + 4*g*0.001)-g)*exp(-g)/g

u, v = f(a1), f(a2)
F1 = [0.1*u*x for x in a1]
F2 = [0.2*v*x for x in a2]
F0 = [-x-y for x, y in zip(F1, F2)]
res = hypot(*(sum(c) for c in zip(F0, F1, F2)))
tau = F1[1] - 2*F2[0]
pred = 0.1*0.2*2*(u-v)/d3
print(res, tau, pred)
assert res < 1e-18 and abs(tau) > 1e-6
assert isclose(tau, pred, rel_tol=1e-12)
assert abs(0.1*a1[1] - 2*0.2*a2[0]) < 1e-16
```

| Magnitud normalizada | Resultado |
|---|---:|
| Módulo de la suma de fuerzas adicionales | $8.68\times10^{-21}$ |
| Torque en z por suma de momentos | $-8.904338021526191\times10^{-6}$ |
| Torque en z por la expresión de pares | $-8.904338021526193\times10^{-6}$ |

La diferencia entre ambos torques es de redondeo. El ejemplo descarta una garantía general de conservación del momento angular mecánico para esta corrección aislada. Una teoría con intercambio de momento angular con el medio tendría que dar el flujo o término compensatorio. El [resultado formal de M14](../formal/VSVFormal/M14_MonotonicityBound.lean) estudia identidades para la monotonía de una función escalar. Esa propiedad no implica conservación en varios cuerpos.

**Próxima prueba.** Comparar la corrección del código con esta expresión para geometrías no colineales y exigir error relativo menor que $10^{-10}$ en doble precisión para torque no nulo. En controles de torque nulo, exigir un residuo menor que $10^{-12}$ de la suma de los módulos de los momentos individuales cuando esa escala sea positiva. Registrar por separado $\sum_i\mathbf v_i\cdot\delta\mathbf F_i$. El diagnóstico `compute_energy_newton` del mismo archivo evalúa solo la energía newtoniana. Hace falta especificar la energía de interacción adicional y las correcciones posnewtonianas para evaluar el balance completo.

## 2. Medio efectivo, energía y cierre térmico

[M00](../M00/M00_unified_effective_action.tex) postula un desplazamiento $\mathbf u$ (m), velocidad $\dot{\mathbf u}$ (m/s), densidad $\rho$ (kg/m³), módulo rotacional $\mu_m$ (Pa) y masa efectiva $m$ (kg). [M13](../M13/M13_emergent_quantization.tex) adopta la densidad de energía (J/m³)

$$
\mathcal U=\frac{\lambda}{2}(\rho-\rho_0)^2+
\frac{\mu}{(\rho-\widehat\Pi\rho_0)^2},\qquad
P=\rho\mathcal U'-\mathcal U,\qquad c_L^2=\rho_0\mathcal U''(\rho_0).
$$

El piso $\widehat\Pi=1/4$ es un cierre. Para $\lambda,\mu>0$ y por encima del polo, $\mathcal U''>0$. Hay un matiz respecto de la [hoja de ruta experimental](EXPERIMENTS_AND_MATH_ROADMAP.md). Con esta expresión,

$$
\mathcal U'(\rho_0)=-\frac{2\mu}{[(1-\widehat\Pi)\rho_0]^3}\ne0.
$$

Por lo tanto $\rho_0$ no minimiza la función local sin restricciones. Un fondo uniforme sí minimiza la integral de esta función convexa a masa y volumen fijos en esa rama. El término lineal se cancela si $\int\delta\rho\,dV=0$. También se puede explicitar el multiplicador de masa.

Con $\delta\rho=-\rho_0\nabla\cdot\mathbf u$, fondo uniforme, perturbaciones pequeñas y bordes periódicos o decaimiento suficiente, la energía cuadrática es

$$
E_2=\int dV\left[
\frac{\rho_0}{2}|\dot{\mathbf u}|^2+
\frac{\mu_m}{2}|\nabla\times\mathbf u|^2+
\frac{\rho_0c_L^2}{2}(\nabla\cdot\mathbf u)^2+
\frac{\hbar^2\rho_0}{8m^2}|\nabla(\nabla\cdot\mathbf u)|^2
\right]\ge0.
$$

**Energía.** En este régimen un ciclo cerrado que restaure el medio y el dispositivo requiere energía entrante para entregar trabajo neto. Como referencia, la generación de fotones observada por [Wilson et al.](https://arxiv.org/abs/1105.4714) empleó modulación externa. Una prueba numérica propuesta es conservar $E_2$ con deriva relativa menor que $10^{-6}$ en 100 períodos sin fuentes, verificando convergencia.

### Qué predice la acústica

La variación longitudinal da $\omega^2=c_L^2k^2+\hbar^2k^4/(4m^2)$. La [auditoría simbólica](../verification/test_m00_audit.py) verifica una divergencia total en los términos de dos derivadas para $c_L=c_T=c$. El término espacial de cuarto orden permanece. La simetría de Lorentz resultante está justificada en el límite $\hbar k/(2mc_L)\ll1$ a orden dominante. Véase el análisis de [Barceló, Liberati y Visser](https://arxiv.org/abs/gr-qc/0011026).

[Las pruebas de M13](../verification/test_vsv_math.py) verifican el signo de $\Gamma_0=\partial_\rho\ln c_s^2|_{\rho_0}$, positivo para $0\le\beta<3/13$ con $\beta=6\mu/[\lambda\rho_0^4(1-\widehat\Pi)^4]$. Esta derivada tiene unidades de m³/kg. No determina capacidad calorífica ni conductividad.

**Comparación reproducida.** Para el condensado de rubidio-87 de [Steinhauer et al.](https://arxiv.org/pdf/cond-mat/0111438), la aproximación de densidad local del artículo da $c_{\rm eff}=(32/15\pi)\sqrt{h\nu/m_{\rm Rb}}$. Con $\nu=1910\pm90$ Hz, $h=6.62607015\times10^{-34}$ J·s y $m_{\rm Rb}=1.44316\times10^{-25}$ kg resultan $2.011\pm0.047$ mm/s frente a $2.0\pm0.1$ mm/s medidos. Se propagó solo la incertidumbre de frecuencia mediante $\sigma_c/c=\sigma_\nu/(2\nu)$. Es una comprobación de la analogía de Bogoliubov. Para discriminar el cierre de M13 habría que predecir la variación con densidad fuera de la muestra de calibración y compararla con una ecuación de estado convencional.

### Referencia térmica pendiente

En un fluido simple sin fuentes externas de calor, $D_t=\partial_t+\mathbf v\cdot\nabla$ y los balances estándar son

$$
\partial_t\rho+\nabla\cdot(\rho\mathbf v)=0,\quad
\rho D_t e=-P\nabla\cdot\mathbf v+\boldsymbol\tau:\nabla\mathbf v-\nabla\cdot\mathbf q,
$$

$$
\partial_t(\rho s)+\nabla\cdot(\rho s\mathbf v+\mathbf q/T)=\sigma_s\ge0.
$$

Se requieren $e(\rho,T)$ en J/kg, $P(\rho,T)$ en Pa, entropía específica $s$ en J/(kg·K), tensión viscosa $\boldsymbol\tau$ en Pa y flujo $\mathbf q=-\kappa\nabla T$ en W/m². A temperatura finita habría que justificar además las velocidades normal y superfluida. La fracción de M14 dependiente de aceleración no cierra esos balances.

**Prueba propuesta.** En régimen difusivo homogéneo, una modulación sinusoidal de temperatura decae como $A_0\exp(-\alpha k^2t)$ con difusividad $\alpha$ en m²/s. Al duplicar $k$, exigir una razón de tasas entre 3.96 y 4.04 y producción de entropía integrada no negativa dentro del error de discretización. [Referencia de redes térmicas transitorias](https://arxiv.org/abs/1506.03149).

## 3. Electromagnetismo

[M09](../M09/M09_transverse_maxwell_recovery.tex) y M00 obtienen para el desplazamiento transversal solenoidal

$$
\rho_0\ddot{\mathbf u}_\perp+\mu_m\nabla\times(\nabla\times\mathbf u_\perp)=0,
\qquad c_T^2=\mu_m/\rho_0.
$$

Con $\mathbf A=\xi\mathbf u_\perp$, $\mathbf E=-\partial_t\mathbf A$ y $\mathbf B=\nabla\times\mathbf A$, donde $\xi$ se mide en T, se sigue

$$
\nabla\cdot\mathbf E=\nabla\cdot\mathbf B=0,\quad
\nabla\times\mathbf E=-\partial_t\mathbf B,\quad
\nabla\times\mathbf B=c_T^{-2}\partial_t\mathbf E.
$$

La primera igualdad usa transversalidad, las dos identidades de campo magnético y Faraday proceden del potencial, y la última usa la ecuación de movimiento. Para $c_T=c$ son las cuatro ecuaciones en vacío. Igualar las energías exige adicionalmente

$$
\frac{\rho_0 E^2+\mu_m B^2}{2\xi^2}
=\frac{\epsilon_0 E^2}{2}+\frac{B^2}{2\mu_0}
\quad\Longrightarrow\quad
\xi^2=\rho_0/\epsilon_0=\mu_0\mu_m.
$$

**Brecha.** Con materia se necesitan $\nabla\cdot\mathbf E=\rho_e/\epsilon_0$, $\nabla\times\mathbf B=\mu_0\mathbf J+c^{-2}\partial_t\mathbf E$, $\partial_t\rho_e+\nabla\cdot\mathbf J=0$ y fuerza por volumen $\rho_e\mathbf E+\mathbf J\times\mathbf B$. Faltan las fuentes de carga (C/m³), corriente (A/m²) y la transferencia local de energía $\mathbf J\cdot\mathbf E$ (W/m³). El mapeo puramente transversal impide una divergencia eléctrica distinta de cero.

**Pruebas propuestas.** En una onda plana viajera exigir $|E_0/(cB_0)-1|<10^{-6}$. Cuando haya fuentes, comparar el flujo eléctrico de una superficie cerrada con $Q/\epsilon_0$ para carga encerrada conocida no nula, con error relativo inferior al 1 %. [Referencia electrostática de Williams, Faller y Hill](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.26.721).

## 4. MHD y fusión para generación eléctrica

Como referencia estándar de gran escala, fluido único cuasineutro, ideal y no relativista, con continuidad de masa y sin corriente de desplazamiento,

$$
\rho_pD_t\mathbf v_p=-\nabla p+\mathbf J\times\mathbf B,\quad
\mu_0\mathbf J=\nabla\times\mathbf B,\quad
\partial_t\mathbf B=\nabla\times(\mathbf v_p\times\mathbf B),
$$

$$
\nabla\cdot\mathbf B=0,\qquad D_t(p/\rho_p^\gamma)=0.
$$

Aquí $D_t$ sigue al plasma. Su densidad $\rho_p$ (kg/m³) es distinta conceptualmente de $\rho_0$. La inducción supone $\mathbf E+\mathbf v_p\times\mathbf B=0$. Una resistividad escalar $\eta$ (Ω·m) agrega $\eta\mathbf J$ al lado derecho de la ley de Ohm y calentamiento $\eta J^2$ al balance interno, lo cual obliga a revisar el cierre adiabático. No encontré este sistema acoplado en los módulos revisados.

**Prueba propuesta.** Para una [onda de Alfvén circular en plasma homogéneo](https://arxiv.org/abs/astro-ph/0111073), $v_A=B_0/\sqrt{\mu_0\rho_p}$. Cuadruplicar $\rho_p$ a campo y longitud de onda paralela fijos debe duplicar el período. Exigir razón entre 1.98 y 2.02 al refinar la malla. La dependencia de la dirección y del campo distingue este modo del transversal de M00.

**Fusión civil.** Una aplicación transferible es comprobar la redistribución conservativa de energía libre entre escalas en datos de simulación girocinética, como en [Bañón Navarro et al.](https://journals.aps.org/prl/abstract/10.1103/PhysRevLett.106.055001). Aislando el término no lineal conservativo y bandas exhaustivas con transferencia $T_b$, proponer $|\sum_bT_b|/\sum_b|T_b|<10^{-6}$ cuando el denominador sea positivo. Esto prueba un diagnóstico de transporte. VSV aún no aporta una predicción de reactividad, pérdidas o confinamiento. La electricidad neta exige $P_{\rm neta}=\eta_{\rm conv}P_{\rm térmica}-P_{\rm consumo\ interno}>0$ en promedio, con todas las potencias en W y sin duplicar consumos. [Wurzel y Hsu sobre ganancia y criterio de Lawson](https://arxiv.org/abs/2105.10954).

## 5. Fuerzas orbitales y propulsión espacial civil

[M06](../M06/M06_pressure_interaction_law.tex) propone una respuesta arquimediana y [M07](../M07/M07_regularized_pressure_potential.tex) calibra una longitud con el radio de carga del protón. Falta derivar el acoplamiento universal a materia. La [auditoría de M00](AUDIT_01_M00_COHERENCE.md) advierte que sumar el empuje y la aceleración geodésica puede duplicar la gravedad. Para $v_r=-\sqrt{2GM/r}$, $\nabla\cdot\mathbf v=-3\sqrt{2GM}/(2r^{3/2})$. A densidad uniforme estacionaria hace falta un sumidero distribuido con sus propios balances.

- **Gravedad orbital.** [M14](../M14/M14_superfluid_phase_cutoff.tex) postula el corte exponencial. En $g=g_{\rm cut}\gg g_{\rm sat}$, $\Delta g\simeq g_{\rm sat}/e\simeq4.3\times10^{-11}$ m/s² usando el ajuste $g_{\rm sat}=1.173\times10^{-10}$ m/s². Es una aceleración local calculada, no un residuo medido. A baja aceleración respecto del corte se recupera la interpolación MOND simple. Comparar con [la relación de aceleración radial observada](https://arxiv.org/abs/1609.05917).
- **Contraste propuesto.** Las tareas 1.7 y 2.1 de [EXEC_08](EXEC_08_MASTER_ROADMAP.md) prevén la ley de varios cuerpos y el reajuste orbital. Usar [DE440/441](https://ssd.jpl.nasa.gov/doc/Park.2021.AJ.DE440.pdf) como referencia modelada, ajustar condiciones iniciales y parámetros convencionales en ambos modelos y evaluar distancias o velocidades radiales reservadas con sus covarianzas. Para un parámetro de corte prefijado exigir que la amplitud de la señal residual supere tres errores estándar antes de investigarla como candidata. Las [tolerancias provisionales](../KNOWN_ISSUES.md) requieren trazabilidad independiente.
- **Arrastre de marcos.** La forma $\mathbf J_{\rm angular}\times\mathbf r/r^3$ de la tarea 1.6 deja pendiente la amplitud. Para la geometría de [Gravity Probe B](https://arxiv.org/abs/1105.3456), la deriva medida fue $-37.2\pm7.2$ milisegundos de arco por año. Un filtro de dos desviaciones da de $-51.6$ a $-22.8$ en esas unidades. GP-B solo no establece precisión del 1 %.
- **Propulsión.** Para un vehículo aislado con su medio debe cumplirse $\Delta\mathbf P_{\rm nave}+\Delta\mathbf P_{\rm medio}+\mathbf P_{\rm saliente}-\mathbf P_{\rm entrante}=0$. Separar presión de radiación $F=C_R IA/c$ a incidencia normal, retroceso térmico y, donde corresponda, arrastre atmosférico y fuerza de Lorentz. [JAXA midió 1.12 mN en IKAROS](https://www.jaxa.jp/press/2010/07/20100709_ikaros_e.html) por presión solar. En una simulación ideal a área y reflectividad fijas, duplicar la distancia al Sol debería dar una razón de fuerzas entre 0.2475 y 0.2525. No se derivó un intercambio adicional controlable con el sustrato.

## Límites de la revisión

Se leyeron las ecuaciones, los planes y las pruebas citadas, incluidas las [pruebas posnewtonianas](../verification/test_ppn_m00.py). Se reprodujeron el ejemplo de torque y el cálculo acústico. No se ejecutaron las suites de Lean o pytest, las integraciones de efemérides, ajustes galácticos ni simulaciones térmicas o de plasma. Las comparaciones propuestas sirven para delimitar qué podría refutarse y qué solo comprobaría la implementación de física conocida.
