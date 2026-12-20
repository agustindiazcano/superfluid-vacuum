# EXEC_04: Tests cosmologicos duros para `M12` (SNIa time dilation, CMB FIRAS, BAO)

**Objetivo:** someter la propuesta cosmologica de `M12` (donde `VSV-beta` ya pierde frente a $\Lambda$CDM en Pantheon+ por $\Delta\mathrm{AIC} = +8.9$) a los tres filtros observacionales que historicamente descartan modelos de *tired light*, para decidir si existe una formulacion viable o si `M12` debe reformularse como cosmologia en expansion efectiva.

---

## 1. Los 3 filtros obligatorios

1. **Dilatacion temporal en curvas de luz de Supernovas Ia (Blondin et al. 2008; DES / Pantheon+):**
   - Observacion: la duracion de las curvas de luz y la evolucion espectral de SNIa escalan como $(1 + z)^b$ con $b = 1.00 \pm 0.01$ (descarta $b = 0$ a $> 11\sigma$).
   - Tarea: calcular explicitamente si el mecanismo de `M12` (velocidad efectiva variable $c_{\mathrm{eff}}(t)$ o interaccion con el medio) estira el **ancho temporal** de un paquete de ondas por $(1+z)$ o solo desplaza la frecuencia.
2. **Espectro cuerpo negro del Fondo Cosmico de Microondas (COBE/FIRAS):**
   - Observacion: desviacion respecto a un cuerpo negro perfecto de $T_0 = 2.7255\,\mathrm{K}$ menor a $\Delta I/I < 5 \times 10^{-5}$ (parametros $|\mu_{\mathrm{CMB}}| < 9 \times 10^{-5}$, $|y| < 1.5 \times 10^{-5}$).
   - Tarea: demostrar que la perdida de energia/redshift en el medio preserva la ocupacion de Bose-Einstein $n(\nu) = (e^{h\nu/k_B T} - 1)^{-1}$ sin reducir la densidad numerica de fotones de forma incompatible con la ley de Stefan-Boltzmann.
3. **Oscilaciones Acusticas de Bariones (BAO: BOSS / DESI 2024):**
   - Observacion: relacion precisa entre distancia de diametro angular $D_A(z)$, distancia de Hubble $D_H(z)$ y la escala sonora $r_d \approx 147\,\mathrm{Mpc}$ en $0.1 < z < 2.3$.
   - Tarea: agregar el conjunto de datos BAO de DESI DR1 al script `M12/LIGHT2.py` y calcular el $\chi^2$ conjunto `Pantheon+ + BAO` de `VSV-beta` frente a $\Lambda$CDM.

---

## 2. Pasos de ejecucion

1. Crear `M12/test_cosmology_hard_filters.py` con:
   - Ajuste conjunto `Pantheon+ (STAT+SYS) + DESI BAO`.
   - Modulo de verificacion de relacion de dualidad de distancias de Etherington $D_L(z) = (1+z)^2 D_A(z)$ (en *tired light* estatico sin dilatacion temporal, falla por un factor $(1+z)$ o $(1+z)^{1/2}$ en el test de brillo superficial de Tolman).
2. Derivar (o demostrar la imposibilidad de derivar) $D_L(z)$ desde `M00` para saber si `M12` requiere expansion metrica efectiva del sustrato (tipo FLRW acustico) en lugar de *tired light* estatico.

---

## 3. Criterios de aceptacion / falsacion

- **Aceptacion de `M12` como *tired light*:** prediccion exacta de $b = 1$ en SNIa, preservacion de cuerpo negro FIRAS y $\Delta\mathrm{AIC} \lesssim 2$ en `Pantheon+ + BAO`.
- **Falsacion / pivote:** si el modelo estatico falla dilatacion temporal SNIa o empeora significativamente al sumar BAO ($\Delta\mathrm{AIC} > 10$), descartar *tired light* estatico y pivotar `M12` a una **metrica acustica FLRW en expansion** (flujo de Hubble del superfluido, donde $b=1$, FIRAS y Etherington se satisfacen automaticamente).
