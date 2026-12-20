# EXEC_03: Benchmark galactico contra catalogo real SPARC (candidato `M14`)

**Objetivo:** evaluar si las formulas de fluidos / rotacion galactica del programa VSV explican curvas de rotacion galacticas reales sin materia oscura de particulas, comparando cuantitativamente contra $\Lambda$CDM (perfil NFW) y MOND sobre el catalogo **SPARC** (175 galaxias).

---

## 1. Dataset y protocolo empirico

- **Dataset estandar:** SPARC (*Spitzer Photometry and Accurate Rotation Curves*, Lelli, McGaugh & Schombert 2016, `astroweb.cwru.edu/SPARC/`).
- **Entradas por galaxia:** radio $R$, velocidad observada $V_{\mathrm{obs}}(R) \pm \sigma_V$, y contribuciones barionicas medidas $V_{\mathrm{gas}}(R)$, $V_{\mathrm{disk}}(R)$, $V_{\mathrm{bul}}(R)$.
- **Velocidad barionica total:**
  $$V_{\mathrm{bar}}^2(R) = |V_{\mathrm{gas}}|V_{\mathrm{gas}} + \Upsilon_{\mathrm{disk}} |V_{\mathrm{disk}}|V_{\mathrm{disk}} + \Upsilon_{\mathrm{bul}} |V_{\mathrm{bul}}|V_{\mathrm{bul}}.$$

---

## 2. Pasos de ejecucion

1. **Auditoria del simulador existente del usuario:** revisar las ecuaciones exactas de masa galactica y rotacion en fluidos del simulador local, chequear consistencia dimensional con `SymPy`, y verificar que parametros libres tiene por galaxia vs. parametros globales universales.
2. **Pipeline reproducible (`M14/sparc_benchmark.py`):**
   - Descargar tablas SPARC (`.mrt` / `Rotmod_LTG.zip`, ignorando datos crudos pesados si superan 10 MB o documentando script de descarga).
   - Ajustar tres modelos sobre las mismas galaxias con los mismos priors de $\Upsilon_{\mathrm{disk}}, \Upsilon_{\mathrm{bul}}$:
     1. **VSV fluido** (parametros globales universales + masa/luz barionica).
     2. **MOND** (1 parametro global $a_0 \approx 1.2 \times 10^{-10}\,\mathrm{m/s^2}$).
     3. **$\Lambda$CDM + halo NFW** (2 parametros libres por galaxia: $c_{200}, V_{200}$).
   - Calcular $\chi^2/\mathrm{dof}$, $\mathrm{AIC}$ y $\mathrm{BIC}$ por galaxia y agregados, mas la dispersion en la **Radial Acceleration Relation (RAR)** ($g_{\mathrm{obs}}$ vs. $g_{\mathrm{bar}}$).
3. **Verificacion de consistencia con `M07` y `M08`:** comprobar que el termino que aplana las curvas galacticas a $g \lesssim 10^{-10}\,\mathrm{m/s^2}$ NO arruine las orbitas del Sistema Solar (donde $g \sim 10^{-3}\,\mathrm{m/s^2}$).

---

## 3. Entregables y criterios de aceptacion / falsacion

1. Script `M14/sparc_benchmark.py` + tabla resumen + graficos RAR y curvas de rotacion representativas.
2. **Criterio para abrir manuscrito `M14`:** el modelo VSV reproduce la RAR con dispersion comparable a MOND ($\lesssim 0.13$ dex) y BIC competitivo frente a NFW usando parametros globales consistentes con el Sistema Solar.
3. **Criterio de falsacion:** si requiere ajustar parametros distintos por galaxia sin ventaja en BIC, o si introduce anomalias $> 10^{-5}$ en el Sistema Solar, reportar el resultado negativo y ajustar el modelo antes de redactar `M14`.
