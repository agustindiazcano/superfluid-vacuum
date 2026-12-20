# EXEC_01: Resolucion de la tension del modo longitudinal ($c_L$) y cotas PPN

**Objetivo:** resolver la contradiccion fisica abierta entre `M08` (modo compresible $c_L = c/\sqrt{6}$), `M09` (incompresibilidad macroscopica sin ondas longitudinales) y `M13` ($0 \le \beta < 3/13$), y verificar las cotas experimentales del Sistema Solar y pulsares binarios.

---

## 1. Diagnostico exacto del problema

En `M00/M00_unified_effective_action.tex`, la accion cuadratica produce dos modos propagantes:
- Modo transversal (Maxwell, `M09`): $\omega^2 = c^2 k^2$ con $c = \sqrt{\mu_m/\rho_0}$.
- Modo longitudinal (Bogoliubov, `M13`): $\omega^2 = c_L^2 k^2 + \frac{\hbar^2}{4m^2}k^4$ con $c_L^2 = \rho_0\mathcal{U}''(\rho_0)$.

Para que `M08` reproduzca el perihelio de Mercurio via estratificacion de densidad con $\Psi_{\mathrm{vac}} = \rho_0 c^2$, se requiere $c_L = c/\sqrt{6} \approx 0.408\,c$. Eso genera tres problemas que cualquier referee de *Physical Review D* exigira responder:
1. **Radiacion escalar en pulsares binarios (Hulse-Taylor PSR B1913+16):** un modo escalar sin masa acoplado a la densidad de masa radia potencia dipolar/monopolar adicional, alterando el decaimiento orbital $\dot{P}_b$ medido con precision de $0.2\%$.
2. **Parametros PPN del Sistema Solar:** Cassini mide $|\gamma_{\mathrm{PPN}} - 1| < 2.3 \times 10^{-5}$ y lunar laser ranging mide $|\beta_{\mathrm{PPN}} - 1| < 8 \times 10^{-5}$. Hay que calcular explicitamente $\gamma_{\mathrm{PPN}}$ y $\beta_{\mathrm{PPN}}$ de `M00` + `M08` + `M10` en conjunto (no por separado).
3. **Contradiccion con `M09`:** si $c_L = 0.408\,c$ no tiene brecha de masa (*mass gap*), las ondas longitudinales se propagan a distancias macroscopicas, contradiciendo el lema de incompresibilidad de `M09`.

---

## 2. Rutas tecnicas de solucion a evaluar

- **Ruta A (Brecha de masa / apantallamiento de Yukawa en el modo longitudinal):** agregar al sector longitudinal de `M00` el termino de masa efectiva de `M02` ($\frac{1}{2} m_L^2 (\delta\rho)^2$ con longitud de apantallamiento $\lambda_L$). Evaluar si $\lambda_L$ puede suprimir la radiacion longitudinal a escalas astronomicas sin apagar la gravedad newtoniana de largo alcance.
- **Ruta B (Abandonar la estratificacion politropica de `M08` y derivar Mercurio desde la metrica acustica completa):** en Relatividad General, la metrica de Painleve-Gullstrand (`M10`) ya produce los $43''$/siglo de Mercurio para geodesicas temporales sin necesitar que $G(r)$ varie con $\rho_m(r)$. Evaluar si unificar materia y luz bajo la **misma metrica acustica efectiva** elimina la necesidad del politropo $\gamma = 1/6$ de `M08` y permite recuperar el limite incompresible ($c_L \gg c$ o modo longitudinal desacoplado) sin romper Mercurio ni Cassini.
- **Ruta C (Acoplamiento debil / mecanismo de apantallamiento no lineal tipo Vainshtein):** verificar si los terminos cubicos/cuarticos de $\mathcal{U}(\rho)$ suprimen el modo escalar cerca de fuentes masivas.

---

## 3. Entregables y criterios de aceptacion / falsacion

1. Calculo simbolico en `verification/test_ppn_m00.py` de $\gamma_{\mathrm{PPN}}$, $\beta_{\mathrm{PPN}}$ y $\dot{P}_b$ para la ruta elegida.
2. **Criterio de aceptacion:** $|\gamma_{\mathrm{PPN}} - 1| < 2.3 \times 10^{-5}$, $|\beta_{\mathrm{PPN}} - 1| < 8 \times 10^{-5}$, $\Delta\theta_{\mathrm{Mercurio}} = 42.98'' \pm 0.04''$/siglo, y ausencia de contradiccion entre `M08`, `M09` y `M13`.
3. **Criterio de falsacion:** si ninguna de las rutas A/B/C satisface simultaneamente Cassini y Hulse-Taylor sin parametros *ad hoc*, descartar el mecanismo politropico de `M08` y documentarlo en `KNOWN_ISSUES.md`.
