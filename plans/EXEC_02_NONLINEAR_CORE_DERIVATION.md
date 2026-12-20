# EXEC_02: Derivacion del perfil de nucleo finito sin postular Plummer (`M07` + `M00`)

**Objetivo:** eliminar la imposicion manual del potencial de Plummer $P_m(r) = \Psi_{\mathrm{vac}} - \mathcal{K}M/\sqrt{r^2+\Pi_c}$ en `M07` y `M13`, derivando el perfil radial $\rho(r)$ y $P_m(r)$ directamente de la ecuacion diferencial no lineal de Euler-Lagrange de `M00`.

---

## 1. Ecuacion de partida

De la accion estatica de `M00/M00_unified_effective_action.tex` acoplada a una fuente localizada $S_M(r)$ de radio caracteristico $r_0$:
$$\mathcal{E}[\rho] = \int d^3r \left[ \mathcal{U}(\rho) + \frac{\hbar^2}{8 m^2 \rho}|\nabla\rho|^2 + \rho\,\Phi_{\mathrm{src}}(r) \right],$$
con $\mathcal{U}(\rho) = \frac{\lambda}{2}(\rho-\rho_0)^2 + \frac{\mu}{(\rho-\widehat{\Pi}\rho_0)^2}$.

Variando $\delta\mathcal{E}/\delta\rho = 0$ (o equivalente en variable $f(r) = \sqrt{\rho(r)/\rho_0}$, donde el termino de Madelung se vuelve lineal $-\frac{\hbar^2}{2m^2}\nabla^2 f$) se obtiene la ecuacion radial no lineal de Gross-Pitaevskii modificada:
$$-\frac{\hbar^2}{2 m^2}\left(f'' + \frac{2}{r}f'\right) + f\,\mathcal{U}'(\rho_0 f^2) + f\,\Phi_{\mathrm{src}}(r) = \mu_{\mathrm{chem}}\,f.$$

---

## 2. Pasos de ejecucion

1. **Formulacion adimensional:** reescalar $x = r/\xi_h$ ($\xi_h = \hbar/(2m c_L)$) y expresar la BVP solo en funcion de $(\widehat{\Pi} = 1/4, \beta)$ con $0 \le \beta < 3/13$.
2. **Condiciones de contorno:**
   - En el origen ($x \to 0$): regularidad $f'(0) = 0$ y cota de exclusion $f(0)^2 > \widehat{\Pi} = 1/4$ (la barrera $1/(\rho-\widehat{\Pi}\rho_0)^2$ impide matematicamente el colapso a densidad cero o infinita).
   - En el infinito ($x \to \infty$): $f(x) \to 1$.
3. **Solver numerico BVP (`verification/solve_m07_core_bvp.py`):**
   - Resolver con `scipy.integrate.solve_bvp` para un barrido de $\beta \in [0, 0.22]$.
   - Extraer $P_m(r) = \rho\mathcal{U}'(\rho) - \mathcal{U}(\rho)$, su gradiente $\nabla P_m(r)$, el radio efectivo de nucleo $r_*$ donde $|\nabla P_m|$ alcanza su maximo, y comparar numericamente contra el perfil de Plummer de `M07`.
4. **Analisis asintotico analitico:**
   - Verificar si el termino $\mathcal{U}'$ produce decaimiento exponencial (Yukawa, `M02`) o $1/r$ (coulombiano/newtoniano) en el campo lejano, e identificar exactamente que condicion sobre la masa efectiva del modo longitudinal permite recuperar $1/r$ en $r \gg \xi_h$.

---

## 3. Entregables y criterios de aceptacion / falsacion

1. Script reproducible `verification/solve_m07_core_bvp.py` + grafico comparativo (solucion BVP exacta vs. Plummer).
2. Seccion nueva en `M07` (o `M00`) reemplazando la definicion *ad hoc* de Plummer por la solucion BVP (o acotando con precision el error relativo de Plummer como aproximacion analitica de la solucion exacta).
3. **Criterio de falsacion:** si la solucion exacta de $\mathcal{U}(\rho)$ decae exponencialmente a escala microscopica $\xi_h$ sin producir cola $1/r$ macroscopica, documentar explicitamente que la gravedad de largo alcance requiere un potencial sin brecha de masa ($m_g = 0$) distinto del sector corto alcance de `M02`.
