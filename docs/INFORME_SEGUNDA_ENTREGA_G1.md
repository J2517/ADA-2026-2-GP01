# Segunda entrega · G1 Oráculo · Informe por pieza

**Grupo G01** · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-B
Integrante: Jackeline Rivera Aguilera (un integrante: no aplica el punto "G1 · 3 integrantes").

Este informe sigue la *Guía de requisitos de la segunda entrega* ([`Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf`](Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf)). Tiene una sección por cada pieza, y cada sección trae cuatro cosas: el tamaño de la entrada, la deducción de $T(n)$, la garantía citada o el contraejemplo, y la medición.

La formalización y la reducción desde Cobertura Máxima de la entrega anterior se conservan sin cambios en [`PARTE2_ANALISIS.md`](PARTE2_ANALISIS.md).

---

## 0. Espacio, emparejamiento y reproducción

### 0.1 El espacio del G1

| | Valor |
|---|---|
| Ranuras × opciones | 5 × 8 (`rol`, `estrategia`, `formato`, `estilo`, `cierre`) |
| $\lvert C\rvert$ con temperatura 0.0 | $8^5 = 32\,768$ |
| $\lvert C\rvert$ con temperatura 0.0, 0.3, 0.7 | $3\cdot 8^5 = 98\,304$ |
| Instancias de **búsqueda** | las 100 con `split = "busqueda"` de `datos_visibles.json` |
| Instancias de **validación** | las 87 con `split = "validacion"`. **No se usan para buscar**: solo se mide en ellas la configuración ya elegida. La prueba `test_la_busqueda_no_usa_validacion` lo comprueba. |
| Consulta | una configuración sobre una instancia |
| Semilla fija | `espacio_g1.SEMILLA = 2026` |

### 0.2 Emparejamiento declarado

Cada algoritmo recibe exactamente una variante, y las tres variantes quedan cubiertas (`variantes_g1.EMPAREJAMIENTO`):

| Algoritmo | Variante | Por qué esta pareja |
|---|---|---|
| Eliminación sucesiva | **Temperatura** (0.0, 0.3, 0.7) | Es el algoritmo con costo cerrado en $\lvert C\rvert$: triplicar el espacio da un control exacto (841 428). |
| Búsqueda local por coordenadas | **Metaheurística: recocido simulado** | Usa el mismo vecindario (cambiar una ranura) y escapa del contraejemplo $(A_1,B_1)$. |
| Reparto uniforme | **UCB1** | Los dos reparten un mismo presupuesto $B$ entre las 32 768 configuraciones. |

El **backtracking** de la primera parte (`algoritmos.backtracking`) queda como referencia exacta.

### 0.3 La caja con la que se corre la evidencia

Cada consulta al oráculo real (Qwen3-1.7B en una T4) cuesta unos 1,8 s: en la primera entrega, 100 instancias tomaban unos 3 min. Las 280 376 consultas de la eliminación sucesiva serían unas **140 horas de GPU**, y las 841 428 con temperatura, unas 420 horas.

Por eso la evidencia se corre con `espacio_g1.oraculo_simulado()`, una caja sin GPU con **la misma forma** que el oráculo real:

- las mismas 100 + 87 instancias, con sus restricciones reales (las 50 familias del campo `ids`);
- las mismas 5 ranuras de 8 opciones;
- las opciones limpia y pesada de `oraculo.LIMPIA` y `oraculo.PESADA`.

Cada opción cubre o rompe familias de restricciones, con el mismo modelo de [`sintetico.py`](../sintetico.py). Una instancia se acierta todo-o-nada. Un 62 % de las instancias exige además una familia "fuera de alcance" que ninguna opción cubre, así que el techo queda en 31 %, del orden del 21 % que se midió en la primera entrega.

Los algoritmos no distinguen una caja de la otra. `espacio_g1.CajaReal` adapta el `oraculo.Oraculo` del curso a la misma interfaz, para correr en Colab con GPU. **El número de consultas no depende de la caja**: lo fija el algoritmo.

### 0.4 Reproducción

```bash
python controles_g1.py todos      # cada caso de control → evidencia/<caso>.json (resultado, tiempo, traza, semilla)
python mediciones_g1.py           # 5+ tamaños por pieza → evidencia/mediciones.csv y evidencia/med_*.png
python -m pytest -q tests/        # 102 pruebas, incluidos los controles de la guía
```

El notebook [`segunda_entrega_G01.ipynb`](../segunda_entrega_G01.ipynb) corre todo lo anterior y muestra las tablas y gráficas. Las cifras de este informe salen de esa ejecución.

Las consultas, las configuraciones elegidas y los aciertos salen **idénticos** en cada corrida, porque la semilla es fija. Los segundos cambian algunos puntos porcentuales según la máquina y la carga. Las cifras de tiempo de este informe son las de `evidencia/mediciones.csv`, de la ejecución del notebook en un portátil con Windows 11 y Python 3.13.

Los comandos de cada caso de control por separado están en el [README](../README.md#segunda-entrega-casos-de-control-de-la-guía).

---

## 1. Eliminación sucesiva

Código: `variantes_g1.eliminacion_sucesiva` y `variantes_g1.costo_eliminacion_sucesiva`.

**Algoritmo.** Ronda $r = 0, 1, \dots$:

1. Todos los sobrevivientes $C_r$ se evalúan en la **misma** muestra de $n_r=\min(n_0\cdot 2^r,\ n)$ instancias de búsqueda.
2. La muestra es nueva en cada ronda y sin reemplazo; cuando $n_r = n$ es el conjunto completo.
3. Pasan los $\lfloor \lvert C_r\rvert/2\rfloor$ mejores. Los empates se rompen al azar con la semilla fija.
4. Se para cuando queda uno.

**Tamaño de la entrada.** $\lvert C\rvert = 32\,768$ configuraciones, $n = 100$ instancias, $n_0 = 1$ y $m = 5$ ranuras.

### 1.1 Deducción de $T(n)$

**Consultas.** En la ronda $r$ se hacen $\lvert C_r\rvert\cdot n_r$ consultas, así que

$$T_Q(\lvert C\rvert,n)=\sum_{r\ge 0,\ \lvert C_r\rvert>1}\lvert C_r\rvert\cdot\min(n_0 2^r,\ n),\qquad \lvert C_{r+1}\rvert=\lfloor \lvert C_r\rvert/2\rfloor .$$

Con $\lvert C\rvert = 2^{15}$, $n_0 = 1$ y $n = 100$, hay que distinguir dos tramos. Sea $r^\*=\lfloor\log_2 n\rfloor = 6$, la última ronda en la que $2^r \le n$.

- **Rondas $0 \dots 6$, sin tope:** $\lvert C_r\rvert\cdot 2^r = 2^{15-r}\cdot 2^r = 2^{15}$. Cada ronda cuesta lo mismo:
$$7\cdot 32\,768 = 229\,376 .$$
- **Rondas $7 \dots 14$:** desde que $2^r > 100$ el consumo se topa en 100 instancias:
$$100\cdot\sum_{r=7}^{14}2^{15-r}=100\cdot(256+128+\dots+2)=100\cdot 510=51\,000 .$$

$$\boxed{T_Q = 229\,376+51\,000 = 280\,376\ \text{consultas}}$$

**Forma general** (con $\lvert C\rvert$ potencia de 2):

$$T_Q=\lvert C\rvert\,(r^\*+1)+n\left(\frac{2\lvert C\rvert}{2^{r^\*+1}}-2\right)=\Theta\!\left(\lvert C\rvert\log n\right).$$

Sin el tope sería $\lvert C\rvert\cdot n_0\cdot\log_2\lvert C\rvert$; el tope en $n$ cambia $\log_2\lvert C\rvert$ por $\log_2 n + O(1)$.

**Tiempo.**

- Cada consulta verifica $m$ ranuras: $O(m)$.
- Ordenar la ronda $r$ cuesta $O(\lvert C_r\rvert\log\lvert C_r\rvert)$, que en total suma $O(\lvert C\rvert\log\lvert C\rvert)$.

$$T(\lvert C\rvert,n,m)=\Theta(m\cdot T_Q)+O(\lvert C\rvert\log\lvert C\rvert)=\Theta\bigl(m\,\lvert C\rvert\log n+\lvert C\rvert\log\lvert C\rvert\bigr).$$

Frente a la fuerza bruta, que necesita $\lvert C\rvert\cdot n = 3\,276\,800$ consultas, la eliminación sucesiva gasta el **8,6 %**.

### 1.2 Garantía citada

**Successive Halving con presupuesto fijo** (Karnin, Koren y Somekh, 2013, Teorema 4.1). Con un presupuesto $B$, devuelve el mejor brazo con probabilidad al menos

$$1-3\log_2 K\cdot\exp\!\left(-\frac{B}{8\log_2 K\cdot H_2}\right),\qquad H_2=\max_i \frac{i}{\Delta_i^2},$$

donde $\Delta_i$ es la diferencia entre el mejor y el $i$-ésimo.

En este control, las primeras rondas usan muy pocas instancias ($n_0 = 1$). Con huecos de una o dos instancias entre las mejores configuraciones, la cota no asegura encontrar el óptimo. Por eso se compara contra el backtracking.

### 1.3 Control y medición

- **Control:** `python controles_g1.py es` da **280 376 consultas** exactas, que coinciden con la fórmula. La traza por ronda está en `evidencia/es.json`.
- **Resultado:** la ganadora es `rol5·estr5·form0·esti6·cier3`, con **30/100** en búsqueda y 35,6 % en validación. El óptimo exacto (backtracking) es 31/100: la eliminación sucesiva quedó a una instancia.

**Tiempo en cinco tamaños** ($\lvert C\rvert=8^m$, $m=1..5$). Aquí $T=m\cdot T_Q$ y $c$ es la constante ajustada por mínimos cuadrados.

| $\lvert C\rvert$ | 8 | 64 | 512 | 4 096 | 32 768 |
|---|---|---|---|---|---|
| consultas (= fórmula) | 24 | 384 | 4 184 | 34 872 | 280 376 |
| segundos | 0,00005 | 0,00026 | 0,0037 | 0,036 | 0,295 |
| $t/T$ (×10⁻⁷) | 19,5 | 3,3 | 3,0 | 2,5 | 2,1 |

La razón $t/T$ queda entre $2{,}1$ y $3{,}0\times10^{-7}$ s por verificación desde $\lvert C\rvert = 512$. En los tamaños chicos domina el costo fijo de Python. Gráfica: `evidencia/med_eliminacion_sucesiva.png`.

---

## 2. Variante: temperatura sobre la eliminación sucesiva

**Tamaño de la entrada.** A las 5 ranuras se agrega una sexta con 3 niveles, $\tau\in\{0.0, 0.3, 0.7\}$, así que $\lvert C\rvert = 98\,304 = 3\cdot 2^{15}$. Se mantienen $n = 100$ y $n_0 = 1$.

**Modelo de la temperatura en la caja.** La temperatura no cubre ni rompe reglas. Con $\tau > 0$, cada respuesta correcta se estropea con probabilidad 0,05 si $\tau = 0.3$ y 0,15 si $\tau = 0.7$. El ruido es una función determinista de la configuración, la instancia y la semilla (`sintetico._azar`), así que la corrida se reproduce exactamente.

### 2.1 Deducción de $T(n)$

$98\,304$ no es potencia de 2: $\lvert C_r\rvert = 3\cdot 2^{15-r}$.

- **Rondas $0 \dots 6$:** $3\cdot 2^{15-r}\cdot 2^r$ consultas cada una:
$$7\cdot 98\,304 = 688\,128 .$$
- **Rondas $7 \dots 15$**, con $n_r = 100$ y $\lvert C_r\rvert = 768, 384, 192, 96, 48, 24, 12, 6, 3$:
$$100\cdot 1\,533 = 153\,300 .$$
- La ronda 15 empieza con 3 candidatos y pasa $\lfloor 3/2\rfloor = 1$, así que termina ahí.

$$\boxed{T_Q = 688\,128 + 153\,300 = 841\,428\ \text{consultas}}$$

> **Por qué $\lfloor\cdot/2\rfloor$ y no $\lceil\cdot/2\rceil$.** Con $\lceil 3/2\rceil = 2$ habría una ronda más de $2\cdot 100$ consultas, y el total sería 841 628. La guía fija 841 428, que corresponde a conservar la mitad **por defecto**. Con $\lvert C\rvert = 32\,768$, potencia de 2, ambas reglas coinciden. La entrega anterior usaba $\lceil\cdot/2\rceil$; se corrigió en `variantes_g1.py`.

En general, $T_Q(3\lvert C\rvert) \approx 3\,T_Q(\lvert C\rvert)$, de nuevo $\Theta(\lvert C\rvert\log n)$. El tiempo es $\Theta(m\,\lvert C\rvert\log n + \lvert C\rvert\log\lvert C\rvert)$ con $m = 6$, a lo que se suma el cálculo del ruido, $O(1)$ por consulta.

### 2.2 Garantía

La misma de la sección 1.2, ahora con $K = 98\,304$ brazos. El ruido de $\tau > 0$ solo **baja** la precisión esperada de esas configuraciones, nunca la sube. Así, el óptimo del espacio con temperatura es el mismo que con $\tau = 0.0$: 31/100, lo que coincide con el backtracking.

### 2.3 Control y medición

- **Control:** `python controles_g1.py es-temperatura` da **841 428 consultas** exactas (`evidencia/es-temperatura.json`).
- **Resultado:** la ganadora es `rol5·estr2·form0·esti6·cier3·τ0.0`, con **31/100** (el óptimo) y 36,8 % en validación. Como se esperaba, la temperatura elegida es 0.0.

**Tiempo en cinco tamaños** ($\lvert C\rvert=3\cdot 8^m$):

| $\lvert C\rvert$ | 24 | 192 | 1 536 | 12 288 | 98 304 |
|---|---|---|---|---|---|
| segundos | 0,00016 | 0,0024 | 0,012 | 0,128 | 1,041 |
| $t/T$ (×10⁻⁷) | 8,5 | 6,1 | 2,3 | 2,4 | 2,1 |

Con 32 768 la corrida tarda 0,29 s y con 98 304 tarda 1,04 s: una razón de 3,5. La razón de consultas es $841\,428/280\,376 = 3{,}0$, y la de $T = m\cdot T_Q$ es 3,6, porque $m$ pasa de 5 a 6. La medición sigue a $T$. Gráfica: `evidencia/med_es_temperatura.png`.

---

## 3. Búsqueda local por coordenadas

Código: `variantes_g1.coordenadas`, que llama a `algoritmos.coordenadas` con las 100 instancias de búsqueda.

**Algoritmo.**

1. Se parte de una configuración inicial.
2. En cada pasada, para cada ranura $s$ en orden, se prueban sus $k_s$ opciones con las otras ranuras fijas.
3. Se adopta la mejor solo si mejora **estrictamente**.
4. Se para tras una pasada sin mejoras, o tras $I$ pasadas.
5. Las configuraciones ya evaluadas se reusan (caché).

**Tamaño de la entrada.** $m = 5$ ranuras con $k = 8$ opciones ($\sum k_s = 40$), $n = 100$ instancias e $I$ pasadas (máximo 10).

### 3.1 Deducción de $T(n)$

**Consultas.**

- Una evaluación cuesta $n$ consultas.
- La evaluación inicial es 1.
- En cada pasada, cada ranura agrega a lo sumo $k_s - 1$ configuraciones nuevas: la actual ya está en caché.

$$T_Q\le\Bigl(1+I\sum_{s}(k_s-1)\Bigr)\,n=(1+35I)\cdot 100\ \le\ (1+I\sum_s k_s)\,n .$$

**Tiempo.** Cada consulta cuesta $O(m)$, así que

$$T=O\bigl(I\cdot m\cdot k_{\max}\cdot n\cdot m\bigr)=O(I\,m^2 k\,n).$$

El número de pasadas $I$ no depende de $\lvert C\rvert$: cada pasada que no termina mejora el valor en al menos 1, así que $I\le n+1$. En las mediciones fue de 2 a 4 pasadas (`evidencia/mediciones.csv`, columna `pasadas`).

### 3.2 Contraejemplo de la guía: parte de $(A_1,B_1)$ y se queda en 1

Hay dos ranuras $A$ y $B$ con dos opciones cada una, y tres familias $X$, $Y$, $Z$ (`sintetico.trampa_optimo_local(g=2, h=1)`):

- 2 instancias exigen $\{X, Y\}$ y 1 instancia exige $\{Z\}$;
- $A_1$ cubre $Z$; $A_2$ cubre $X$ y rompe $Z$;
- $B_1$ cubre $Z$; $B_2$ cubre $Y$ y rompe $Z$.

| $f$ | $B_1$ | $B_2$ |
|---|---|---|
| $A_1$ | **1** | 0 |
| $A_2$ | 0 | **2** |

Desde $(A_1,B_1)$, los dos únicos vecinos, $(A_2,B_1)$ y $(A_1,B_2)$, valen 0, así que ninguno mejora estrictamente. La búsqueda local converge en $(A_1,B_1)$ con valor **1**, mientras que el óptimo es $(A_2,B_2) = 2$.

Con $g$ instancias $\{X,Y\}$ y $h$ instancias $\{Z\}$, la razón $h/g$ puede hacerse tan pequeña como se quiera. Por eso la búsqueda local **no tiene razón de aproximación constante**: solo garantiza un óptimo local 1-opt.

Control: `python controles_g1.py contraejemplo` (`evidencia/contraejemplo.json`).

### 3.3 Medición

**Tiempo en cinco tamaños** ($m = 1..5$ ranuras de 8; $T$ = consultas hechas × $m$):

| $m$ | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| consultas | 800 | 2 200 | 3 600 | 7 800 | 10 600 |
| segundos | 0,00045 | 0,0017 | 0,0031 | 0,0056 | 0,0060 |
| $t/T$ (×10⁻⁷) | 5,6 | 3,8 | 2,8 | 1,8 | 1,1 |

Todas las corridas quedan bajo la cota $(1+I\sum k_s)\,n$, calculada con las pasadas hechas: con $m = 5$, 10 600 consultas frente a una cota de 16 100. Gráfica: `evidencia/med_busqueda_local.png`.

---

## 4. Variante: recocido simulado sobre la búsqueda local

Código: `variantes_g1.recocido_simulado`.

**Algoritmo** (Kirkpatrick, Gelatt y Vecchi, 1983). Usa el mismo vecindario que la búsqueda local: cambiar una ranura.

1. En la iteración $t$ se propone un vecino al azar.
2. Sea $\Delta = f(\text{vecino}) - f(\text{actual})$. Se acepta si $\Delta\ge 0$, o con probabilidad $e^{\Delta/T_t}$ si $\Delta < 0$.
3. La temperatura de control baja geométricamente: $T_t = T_0\,\alpha^t$, con $T_0 = 2$ y $\alpha = 0{,}99$.
4. Se devuelve la mejor configuración vista.

**Tamaño de la entrada.** $m = 5$, $k = 8$, $n = 100$ e $I$ iteraciones (400 en el control).

### 4.1 Deducción de $T(n)$

- Cada iteración evalúa a lo sumo una configuración nueva, porque hay caché: $T_Q\le(1+I)\,n$.
- Elegir el vecino y decidir si se acepta cuesta $O(1)$.

$$T=O\bigl(I + m\cdot T_Q\bigr)=O(I\,m\,n).$$

No depende de $\lvert C\rvert$. A medida que $T_t$ baja, el recocido repite configuraciones y el número de consultas se satura por debajo de la cota.

### 4.2 Garantía citada

Con un enfriamiento **logarítmico**, $T_t = c/\log(1+t)$ con $c$ mayor que la profundidad del mayor "pozo" del paisaje, el recocido converge en probabilidad al óptimo global (Hajek, 1988).

El enfriamiento geométrico que se usa aquí es el práctico y no tiene esa garantía: es una heurística. Su ventaja frente a la búsqueda local es que **puede** aceptar pasos peores y así salir de un óptimo local.

### 4.3 Comparación contra el algoritmo que la recibe

**Contraejemplo** (sección 3.2). Desde $(A_1,B_1)$, el recocido acepta bajar a 0 (6 pasos peores aceptados) y llega a $(A_2,B_2) = 2$, el óptimo. La búsqueda local se queda en 1.

**Espacio completo** (`python controles_g1.py local-vs-recocido`): 30 inicios al azar con la semilla fija, $\lvert C\rvert = 32\,768$ y óptimo 31.

| | Aciertos (media ± desv.) | Mínimo | Llega al óptimo | Consultas (media) |
|---|---|---|---|---|
| Búsqueda local | 30,1 ± 4,7 | **5** | 29/30 | 8 113 |
| Recocido simulado | **31,0 ± 0** | 31 | **30/30** | 12 040 |

La búsqueda local se atascó una vez en un óptimo local con 5 aciertos. El recocido llegó siempre al óptimo, a cambio de un 48 % más de consultas.

**Tiempo en seis tamaños** (iteraciones $I = 50 \dots 1600$; $T$ = consultas × $m$ + $I$):

| $I$ | 50 | 100 | 200 | 400 | 800 | 1 600 |
|---|---|---|---|---|---|---|
| consultas | 4 600 | 8 700 | 13 200 | 14 600 | 14 600 | 14 600 |
| segundos | 0,0024 | 0,0070 | 0,013 | 0,0097 | 0,011 | 0,012 |
| $t/T$ (×10⁻⁷) | 1,0 | 1,6 | 2,0 | 1,3 | 1,4 | 1,6 |

La razón $t/T$ se mantiene entre 1,0 y 2,0: el tiempo sigue a $T$. Desde $I \approx 400$ el caché satura las consultas, y el tiempo crece solo por el término $O(I)$. Gráfica: `evidencia/med_recocido_simulado.png`.

---

## 5. Reparto uniforme

Código: `variantes_g1.reparto_uniforme`.

**Algoritmo.**

1. Con presupuesto $B$, cada una de las $K = 32\,768$ configuraciones recibe $m = \lfloor B/K\rfloor$ consultas, cada una sobre una instancia de búsqueda al azar con reemplazo.
2. Gana la de más aciertos observados; los empates se rompen al azar.

**Tamaño de la entrada.** $K = 32\,768$, $n = 100$ y el presupuesto $B$.

### 5.1 Deducción de $T(n)$

$$T_Q=K\cdot\lfloor B/K\rfloor\le B,\qquad T=\Theta(K\cdot m)+\Theta(K)=\Theta(B)\ \ (B\ge K).$$

Se suma $\Theta(K)$ por el argmax. Para correr 100 repeticiones, la máscara de aciertos de cada configuración sobre las 100 instancias se calcula **una vez**, a un costo de $\Theta(K\,n\,m)$. Después, cada consulta es leer un bit, $O(1)$. El conteo de consultas es el mismo que con la caja.

### 5.2 Garantía citada

Por la desigualdad de Hoeffding, si el mejor brazo supera a otro por $\Delta$, la probabilidad de que $m$ consultas los inviertan es a lo sumo $e^{-m\Delta^2/2}$. Por la cota de la unión, el uniforme acierta el mejor con probabilidad al menos

$$1-\sum_{j}e^{-m\Delta_j^2/2}\ \ge\ 1-K\,e^{-m\Delta_{\min}^2/2}.$$

Así, necesita $m = O(\Delta^{-2}\log K)$ consultas por brazo, para **todos** los brazos (Even-Dar, Mannor y Mansour, 2006).

Con $K = 32\,768$ y huecos de $\Delta \approx 0{,}01$ a $0{,}3$, los $m \le 16$ de este experimento quedan muy lejos de esa cifra, y por eso el uniforme se equivoca a menudo.

---

## 6. Variante: UCB1 sobre el reparto uniforme

Código: `variantes_g1.ucb1`.

**Algoritmo** (Auer, Cesa-Bianchi y Fischer, 2002).

1. Se jala cada brazo una vez.
2. En el paso $t$ se jala el brazo que maximiza
$$\bar x_j+\sqrt{\frac{2\ln t}{n_j}} .$$
3. Al gastar $B$ se recomienda el brazo más jalado.

### 6.1 Deducción de $T(n)$

- **Consultas:** exactamente $B$.
- **Tiempo de la versión clásica:** recalcula el índice de los $K$ brazos en cada paso, $\Theta(B\cdot K)$. Con $K = 32\,768$ y $B = 16K$ son $1{,}8\times 10^{10}$ operaciones, inviable para 100 repeticiones.
- **Implementación agrupada (exacta):** dos brazos con el mismo par (éxitos $s$, jalones $n_j$) tienen el mismo índice. Para cada valor de $n_j$ solo compite el grupo de mayor $s$. Si $G_t$ es el número de valores distintos de $n_j$ en el paso $t$:
$$T=\Theta\Bigl(K+\sum_{t=K+1}^{B}G_t\Bigr)\le O(K+B\cdot G_{\max}),\qquad G_{\max}\ll K .$$
- **Medido:** $G_{\max}$ fue 1, 2, 5, 9 y 18 para $B/K$ = 1, 2, 4, 8 y 16.
- **Selección:** cambia solo la contabilidad; el brazo elegido es el mismo, salvo empates, que se rompen al azar.

### 6.2 Garantía citada

El arrepentimiento acumulado esperado de UCB1 tras $t$ pasos es a lo sumo (Auer et al., 2002, Teorema 1)

$$8\sum_{j:\Delta_j>0}\frac{\ln t}{\Delta_j}+\Bigl(1+\frac{\pi^2}{3}\Bigr)\sum_j\Delta_j .$$

Así, los brazos malos reciben solo $O(\ln t/\Delta_j^2)$ jalones y el presupuesto se concentra en los buenos, al revés que en el uniforme, que gasta lo mismo en todos.

Para la recomendación final (exploración pura), Bubeck, Munos y Stoltz (2009) muestran que recomendar el brazo más jalado da un arrepentimiento simple que decrece con $B$.

### 6.3 Comparación contra el reparto uniforme

`python controles_g1.py ucb1-vs-uniforme`: 5 valores de $B$ y **100 repeticiones** cada uno, con semillas fijas $2026\cdot 1000 + \text{rep}$. Se reporta la precisión **real** en búsqueda (sobre las 100 instancias) de la configuración elegida y su precisión en validación. El óptimo es 31 %.

| $B$ | $B/K$ | Uniforme (búsqueda) | UCB1 (búsqueda) | Uniforme (validación) | UCB1 (validación) | UCB1 gana / empata |
|---|---|---|---|---|---|---|
| 32 768 | 1 | 9,7 % ± 4,9 | 9,7 % ± 4,9 | 11,1 % | 11,1 % | 0 / 100 |
| 65 536 | 2 | 11,1 % ± 4,7 | **11,9 %** ± 5,5 | 12,6 % | **13,8 %** | 53 / 6 |
| 131 072 | 4 | 15,8 % ± 5,3 | **18,1 %** ± 5,5 | 17,4 % | **20,1 %** | 61 / 4 |
| 262 144 | 8 | 18,3 % ± 4,9 | **20,9 %** ± 4,7 | 20,4 % | **23,6 %** | 63 / 2 |
| 524 288 | 16 | 20,7 % ± 4,6 | **22,9 %** ± 4,0 | 23,1 % | **25,8 %** | 64 / 8 |

- **Con $B = K$** los dos hacen lo mismo: un jalón por brazo, así que los resultados son idénticos.
- **Desde $B = 2K$** UCB1 supera al uniforme en todas las filas, por 0,8 a 2,6 puntos en búsqueda y 1,2 a 3,2 en validación. Gana en más de la mitad de las 100 repeticiones.
- **Ninguno de los dos llega al 31 % del óptimo** con $B \le 16K$. Con 32 768 brazos y recompensas de 0 o 1, distinguir 31 % de 29 % exige cientos de consultas por brazo; la eliminación sucesiva y la búsqueda local llegan al óptimo con menos consultas porque usan la misma muestra para todos.

### 6.4 Medición en cinco tamaños

Para el uniforme $T = B$; para UCB1, $T = K + \sum_t G_t$.

| $B$ | 32 768 | 65 536 | 131 072 | 262 144 | 524 288 |
|---|---|---|---|---|---|
| uniforme: segundos | 0,023 | 0,040 | 0,058 | 0,101 | 0,205 |
| uniforme: $t/T$ (×10⁻⁷) | 6,9 | 6,0 | 4,5 | 3,8 | 3,9 |
| UCB1: segundos | 0,019 | 0,083 | 0,247 | 0,674 | 1,843 |
| UCB1: $T$ | 32 768 | 98 303 | 377 115 | 1 224 437 | 4 856 189 |
| UCB1: $t/T$ (×10⁻⁷) | 5,7 | 8,5 | 6,5 | 5,5 | 3,8 |

El uniforme es lineal en $B$: duplicar $B$ casi duplica el tiempo desde $2K$. UCB1 crece más rápido que $B$ porque $G$ crece con $B$, y su $t/T$ se mantiene en el mismo orden ($3{,}8$ a $8{,}5\times10^{-7}$). Gráficas: `evidencia/med_reparto_uniforme.png` y `evidencia/med_ucb1.png`.

---

## 7. Referencia exacta: el backtracking

Código: `algoritmos.backtracking`, de la entrega anterior y sin cambios.

**Algoritmo.** Recorre el árbol de las 5 ranuras con poda por cota superior. La cota es el número de instancias que todavía se pueden acertar con alguna completación del prefijo. La deducción completa está en [`PARTE2_ANALISIS.md`](PARTE2_ANALISIS.md), sección 4.1.

**Peor caso.** $n\,(N+\lvert C\rvert+1)=O(\lvert C\rvert\cdot n)$, con $N=\sum_{d=1}^{m}\prod_{s<d}k_s = 37\,448$ nodos.

**Control.** `python controles_g1.py backtracking`: óptimo `rol5·estr2·form0·esti6·cier3`, con **31/100** en búsqueda y 36,8 % en validación. Visitó **40 de 37 448 nodos** (35 ramas podadas) en 0,7 ms. En esta caja la cota poda casi todo, porque una opción que rompe una regla elimina de inmediato a las instancias que la exigen.

**Solución base de la primera entrega.** `python controles_g1.py base` corre `busqueda.py` sin cambios: cribado, poda, ascenso y verificación 1-opt, a través de `registro.Registro`. La caja es la simulada, con la interfaz de `oraculo.Oraculo` (`espacio_g1.OraculoDict`).

- Resultado: la misma configuración óptima, 31/100, con 83 evaluaciones = 8 300 consultas.
- La solución base **sigue ejecutándose**, y también la prueba `test_la_solucion_base_sigue_corriendo`.

| Algoritmo | Consultas | Aciertos (búsqueda) | Validación |
|---|---|---|---|
| Backtracking (exacto, sin oráculo: usa el modelo) | — | **31** | 36,8 % |
| Solución base (1ª entrega) | 8 300 | **31** | 36,8 % |
| Eliminación sucesiva | 280 376 | 30 | 35,6 % |
| ES + temperatura | 841 428 | **31** | 36,8 % |
| Búsqueda local (media de 30 inicios) | 8 113 | 30,1 | — |
| Recocido simulado (media de 30 inicios) | 12 040 | **31,0** | — |
| Reparto uniforme, $B = 16K$ (media de 100) | 524 288 | 20,7 | 23,1 % |
| UCB1, $B = 16K$ (media de 100) | 524 288 | 22,9 | 25,8 % |

---

## 8. Medición contra la teoría: resumen

| Pieza | Tamaños medidos | $T(n)$ | Rango de $t/T$ en los 3 tamaños mayores |
|---|---|---|---|
| Eliminación sucesiva | $\lvert C\rvert = 8, \dots, 32\,768$ (5) | $m\cdot\sum_r\lvert C_r\rvert\min(2^r,n)$ | 2,1 a 3,0 ×10⁻⁷ |
| ES + temperatura | $\lvert C\rvert = 24, \dots, 98\,304$ (5) | ídem con $m = 6$ | 2,1 a 2,4 ×10⁻⁷ |
| Búsqueda local | $m = 1, \dots, 5$ (5) | consultas × $m$ ≤ $(1+I\sum k)\,n\,m$ | 1,1 a 2,8 ×10⁻⁷ |
| Recocido simulado | $I = 50, \dots, 1600$ (6) | consultas × $m$ + $I$ ≤ $(1+I)\,n\,m + I$ | 1,3 a 1,6 ×10⁻⁷ |
| Reparto uniforme | $B = K, \dots, 16K$ (5) | $B$ | 3,8 a 4,5 ×10⁻⁷ |
| UCB1 | $B = K, \dots, 16K$ (5) | $K + \sum_t G_t$ | 3,8 a 6,5 ×10⁻⁷ |

En las seis piezas, la razón $t/T$ varía a lo sumo un factor 2,5 en los tres tamaños mayores, mientras $T$ crece hasta dos órdenes de magnitud (de 12 552 a 1 401 880 en la eliminación sucesiva). El tiempo sigue a la $T(n)$ deducida.

En los tamaños chicos la razón es más alta por el costo fijo de Python: crear la caja, las listas y llamar funciones. Datos completos: `evidencia/mediciones.csv`.

---

## Referencias

- Auer, P., Cesa-Bianchi, N. y Fischer, P. (2002). Finite-time analysis of the multiarmed bandit problem. *Machine Learning*, 47, 235–256.
- Bubeck, S., Munos, R. y Stoltz, G. (2009). Pure exploration in multi-armed bandits problems. *ALT 2009*, LNCS 5809, 23–37.
- Even-Dar, E., Mannor, S. y Mansour, Y. (2006). Action elimination and stopping conditions for the multi-armed bandit and reinforcement learning problems. *JMLR*, 7, 1079–1105.
- Hajek, B. (1988). Cooling schedules for optimal annealing. *Mathematics of Operations Research*, 13(2), 311–329.
- Karnin, Z., Koren, T. y Somekh, O. (2013). Almost optimal exploration in multi-armed bandits. *ICML 2013*, 1238–1246.
- Kirkpatrick, S., Gelatt, C. D. y Vecchi, M. P. (1983). Optimization by simulated annealing. *Science*, 220(4598), 671–680.
