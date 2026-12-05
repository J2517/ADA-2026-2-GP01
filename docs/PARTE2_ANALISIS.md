# Proyecto Oráculo · Segunda parte · Análisis de complejidad y validación experimental

**Grupo G01** · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2
Integrante: Jackeline Rivera Aguilera

Este documento cubre lo que pide el enunciado *Proyecto_ADAG1* después de la primera entrega:
- la reducción desde Cobertura Máxima;
- los cuatro algoritmos de la sección 4.3, cada uno con su función de eficiencia deducida paso a paso;
- las dos variantes de la sección 4.5;
- la validación experimental con instancias sintéticas de tamaño creciente.

| Pieza | Archivo |
|---|---|
| Modelo sintético, generadores y oráculo que cobra consultas | [`sintetico.py`](../sintetico.py) |
| Algoritmos | [`algoritmos.py`](../algoritmos.py) |
| Experimentos (CSV y gráficas en `resultados_parte2/`) | [`experimentos.py`](../experimentos.py) |
| Notebook ejecutado con todas las tablas y gráficas | [`parte2_G01.ipynb`](../parte2_G01.ipynb) |
| Pruebas (50 casos) | [`tests/test_parte2.py`](../tests/test_parte2.py) |

---

## 1. Formalización

**Tamaño de la entrada.** Hay dos magnitudes que crecen:

- $\lvert C\rvert = \prod_{s=1}^{m} k_s$, el número de configuraciones candidatas ($m$ ranuras, la ranura $s$ con $k_s$ opciones);
- $n$, el número de instancias de búsqueda.

La representación de una instancia del problema ocupa $\Theta(m\cdot k_{max}\cdot F + n\cdot F)$ bits: el catálogo de opciones más las reglas de cada instancia, con $F$ familias de reglas. Las funciones de eficiencia se expresan en $\lvert C\rvert$ y $n$, como en el enunciado.

**Entrada.** Las configuraciones $C$, las instancias $I = \{i_1,\dots,i_n\}$ y un presupuesto $B$ de consultas. Una consulta es generar y verificar la respuesta de una configuración a una instancia.

**Salida.** Una asignación de $m_j$ consultas a cada configuración $c_j$, con $\sum_j m_j \le B$, y una configuración ganadora $c^\* \in C$.

**Objetivo.** Maximizar la precisión esperada $\mathrm{Acc}(c^\*)$. Cada instancia se califica todo-o-nada: cuenta como acierto solo si se cumplen todas sus reglas.

**Modelo sintético.** Cada opción $(s,o)$ **cubre** un conjunto de familias de reglas $\mathrm{Cub}(s,o)$ y **rompe** otro, $\mathrm{Rom}(s,o)$. La instancia $i$ exige las reglas $R_i$, y se acierta con $c$ sii

$$\bigl(\forall s:\ \mathrm{Rom}(s,c_s)\cap R_i=\varnothing\bigr)\ \wedge\ R_i\subseteq \textstyle\bigcup_s \mathrm{Cub}(s,c_s).$$

Con $k=(2,2,3,3,4)$ se obtienen $\lvert C\rvert=144$ y $k_{max}=4$, y con la temperatura, $\lvert C\rvert=432$, como en el enunciado. Las familias siguen frecuencias tipo Zipf. Con los parámetros por defecto, el óptimo acierta entre 30 % y 80 % y la mediana de las configuraciones entre 5 % y 30 %, un rango parecido al del oráculo real.

> **Nota sobre las cifras del enunciado.** El enunciado usa tres tamaños distintos: $\lvert C\rvert = 3840$ en 4.2 y 4.3, $\lvert C\rvert=144$ en 4.3 y $\lvert C\rvert=432$ en 4.5. Además afirma que Successive Halving consume "exactamente" $3840\cdot 2\cdot\log_2 3840 = 91\,444$ consultas, pero $\log_2 3840$ no es entero, así que ese producto no es un número de consultas. La sección 4.2 resuelve ambos casos con la fórmula exacta y los mide (tabla `e3_sh_casos_enunciado.csv`).

---

## 2. NP-dureza por reducción desde Cobertura Máxima

**Problema fuente (decisión).** MAX-COVERAGE: dados un universo $U$, subconjuntos $S_1,\dots,S_q\subseteq U$ y enteros $k$ y $t$, ¿existen a lo sumo $k$ subconjuntos cuya unión tenga al menos $t$ elementos? Es NP-completo: Set Cover es el caso particular $t=\lvert U\rvert$ (Garey y Johnson, 1979).

**Problema destino (decisión).** CONFIG-PROMPT: dados $m$ ranuras con su catálogo $(\mathrm{Cub},\mathrm{Rom})$, las instancias $R_1,\dots,R_n$ y un umbral $\theta$, ¿existe $c\in C$ con $\mathrm{aciertos}(c)\ge\theta$?

- **Está en NP.** El certificado es la propia $c$, y se verifica en $O(n\cdot m)$ operaciones sobre máscaras de bits.

**Construcción** ([`sintetico.desde_cobertura`](../sintetico.py)). A partir de $(U,\{S_j\},k,t)$:

1. se crean $m=k$ ranuras, cada una con las $q$ opciones "elegir $S_j$";
2. se define $\mathrm{Cub}(s,j)=S_j$ y $\mathrm{Rom}(s,j)=\varnothing$;
3. se crea una instancia por cada elemento $e\in U$, con $R_e=\{e\}$;
4. se toma $\theta=t$.

En esta instancia, $e$ se acierta sii $e\in\bigcup_s S_{c_s}$, así que $\mathrm{aciertos}(c)=\lvert\bigcup_s S_{c_s}\rvert$.

**Tamaño.** $k\cdot q$ máscaras de $\lvert U\rvert$ bits más $\lvert U\rvert$ instancias: $O(k\cdot q\cdot\lvert U\rvert)$, polinomial en la entrada de MAX-COVERAGE.

**(⇒)** Si $S_{j_1},\dots,S_{j_{k'}}$ con $k'\le k$ cubren al menos $t$ elementos, la configuración $c=(j_1,\dots,j_{k'},j_{k'},\dots,j_{k'})$ (se repite el último índice hasta completar $k$ ranuras) cubre la misma unión. Por tanto $\mathrm{aciertos}(c)\ge t=\theta$.

**(⇐)** Si $\mathrm{aciertos}(c)\ge\theta$, los conjuntos distintos $\{S_{c_s}\}$ son a lo sumo $k$ y su unión tiene exactamente $\mathrm{aciertos}(c)\ge t$ elementos. La solución se recupera leyendo $c$.

**Conclusión.** MAX-COVERAGE $\le_p$ CONFIG-PROMPT, así que la **familia generalizada** es NP-difícil: la versión de optimización, con oráculo exacto y sin límite de consultas, es NP-difícil. La versión con presupuesto $B$ contiene ese caso ($B\ge\lvert C\rvert\cdot n$), así que no es más fácil.

**Precisiones:**

- **Qué familia es difícil.** La dureza es de la familia en la que $m$ es parte de la entrada. Con $m=5$ fijo, $\lvert C\rvert\le k_{max}^5$ es polinomial en la entrada y la fuerza bruta ya es polinomial. Lo que la dureza explica es por qué el costo explota cuando crecen las ranuras: $\lvert C\rvert=k^m$ (experimento E2).
- **La afirmación de "isomorfismo" del enunciado.** No vale en general: el problema destino es más rico, porque permite instancias con varias reglas y opciones que rompen reglas. Lo que sí se cumple es que la imagen de la reducción es exactamente Cobertura Máxima.
- **Inaproximabilidad.** La reducción conserva el valor ($\mathrm{aciertos}=$ cobertura) y devuelve soluciones en tiempo polinomial. Como Cobertura Máxima no se aproxima mejor que $1-1/e$ salvo que P = NP (Feige, 1998), la familia generalizada tampoco admite un algoritmo polinomial con razón $1-1/e+\varepsilon$.

**Comprobación automática.** `test_reduccion_desde_cobertura_maxima_preserva_el_optimo` genera 10 instancias aleatorias, verifica $\mathrm{aciertos}(c)=\lvert\bigcup S_{c_s}\rvert$ configuración por configuración y comprueba que el óptimo del backtracking coincide con la fuerza bruta de Cobertura Máxima.

---

## 3. Algoritmo 1 · Backtracking con poda por cota superior (exacto)

### 3.1 Algoritmo

El árbol de decisiones tiene profundidad $m$: un nodo de profundidad $d$ es un prefijo $(c_1,\dots,c_d)$. En cada nodo se mantiene la lista **vivos** de instancias que todavía pueden acertarse con alguna forma de completar el prefijo. La instancia $i$ sigue viva sii se cumplen tres condiciones:

1. ninguna opción del prefijo rompe $R_i$;
2. toda ranura restante tiene al menos una opción que no rompe $R_i$;
3. $R_i \subseteq \bigcup_{s\le d}\mathrm{Cub}(s,c_s)\ \cup\ \mathrm{cubrible}_{d+1}(i)$, donde $\mathrm{cubrible}_{d+1}(i)$ es lo que pueden cubrir las ranuras restantes sin romper $R_i$.

Las condiciones 2 y 3 se precalculan en $O(m\cdot k_{max}\cdot n)$.

**Lema (cota válida).** Si una hoja $c$ bajo el nodo acierta $i$, entonces $i$ está viva en el nodo. Por eso $\lvert\text{vivos}\rvert\ge\mathrm{aciertos}(c)$ para toda hoja del subárbol.

*Demostración.* Si $c$ acierta $i$, ninguna opción de $c$ rompe $R_i$. Eso da la condición 1 y, para cada ranura restante, muestra que la opción $c_s$ no rompe $R_i$ (condición 2). Además $R_i\subseteq\bigcup_s\mathrm{Cub}(s,c_s)$, y la parte cubierta por las ranuras restantes está dentro de $\mathrm{cubrible}_{d+1}(i)$, porque las $c_s$ con $s>d$ no rompen $R_i$ (condición 3). ∎

**Poda.** Se corta una rama si $\lvert\text{vivos}\rvert\le$ mejor solución encontrada. Por el lema, ninguna hoja de la rama la supera, así que el algoritmo devuelve un óptimo. Los hijos se visitan de mayor a menor cota, para encontrar pronto una buena solución y podar más.

### 3.2 Deducción de $T(\lvert C\rvert,n)$, contando verificaciones instancia·nodo

1. **Raíz.** Filtrar las $n$ instancias cuesta $n$.
2. **Nodos generados.** Generar un hijo de profundidad $d$ filtra la lista de su padre: a lo sumo $n$ verificaciones de $O(1)$ cada una (operaciones de bits con $m$ fijo). En el peor caso se generan todos los nodos:
$$N=\sum_{d=1}^{m}\prod_{s=1}^{d}k_s.$$
3. **Hojas.** Hay a lo sumo $\lvert C\rvert$ hojas, y verificar una cuesta a lo sumo $n$ (solo se verifican las vivas).

Sumando:
$$T(\lvert C\rvert,n)\ \le\ n + N\cdot n + \lvert C\rvert\cdot n\ =\ n\,(N+\lvert C\rvert+1).$$

**Forma cerrada para $k_s=k$.**
$$N=\sum_{d=1}^{m}k^d=\frac{k^{m+1}-k}{k-1}=\frac{k}{k-1}\lvert C\rvert-\frac{k}{k-1}\ \le\ 2\lvert C\rvert,$$
y por tanto
$$T(\lvert C\rvert,n)\le n\,(3\lvert C\rvert+1)=O(\lvert C\rvert\cdot n).$$

**La cota es ajustada.** En la instancia [`peor_caso_poda`](../sintetico.py) solo la última ranura cubre reglas. En todo nodo interno siguen vivas las $n$ instancias, mientras que toda hoja acierta $n/k_m$, así que la poda nunca corta un nodo interno: se generan exactamente $N$ nodos, cada uno con costo $n$. El peor caso es $T=\Theta(\lvert C\rvert\cdot n)$, y en el número de ranuras es exponencial: $\Theta(k^m\cdot n)$.

**Fuerza bruta (referencia).** Evalúa las $\lvert C\rvert$ configuraciones en las $n$ instancias, con un costo de $O(m)$ por verificación: $T=\Theta(\lvert C\rvert\cdot n\cdot m)$. En consultas al modelo, el peor caso de ambos exactos es $\lvert C\rvert\cdot n$. Con el sistema real ($k=8$, $m=5$, $n=100$) eso es $32\,768\cdot 100=3\,276\,800$ consultas, la cifra de la primera entrega.

### 3.3 Validación (E1 y E2)

**E1: crece $n$, $\lvert C\rvert=144$ fijo** (6 tamaños, de 250 a 8000).

- Las operaciones medidas del peor caso coinciden con la deducción. Para $n=250$: $n\cdot N + n + \text{hojas}=250\cdot198+250+63=49\,813$, exactamente lo que registra `e1_exacto_n.csv`.
- Pendiente log-log del tiempo: **1.00** (backtracking, peor caso) y **1.02** (fuerza bruta), frente a 1 teórica.

![E1](../resultados_parte2/e1_backtracking_n.png)

**E2: crece $m$ con $k=3$** ($\lvert C\rvert=3^m$, de 9 a 6561, $n=200$).

| $m$ | $\lvert C\rvert$ | $N$ teórico | nodos medidos, peor caso | fracción del árbol en instancias aleatorias |
|---|---|---|---|---|
| 2 | 9 | 12 | 12 | 0.85 |
| 4 | 81 | 120 | 120 | 0.27 |
| 6 | 729 | 1092 | 1092 | 0.05 |
| 8 | 6561 | 9840 | 9840 | 0.02 |

![E2](../resultados_parte2/e2_poda_nodos.png)

- **El peor caso es exacto:** el árbol completo se recorre, nodo por nodo.
- **En instancias aleatorias la poda es muy efectiva:** con $\lvert C\rvert = 6561$ recorre el 1.9 % del árbol. Aun así, eso no mejora la cota del peor caso.

---

## 4. Algoritmo 2 · Successive Halving por rondas (Divide y Vencerás)

### 4.1 Deducción

**Rondas.** En la ronda $r$ quedan $\lvert C_r\rvert=\lvert C\rvert/2^r$ candidatos, y cada uno recibe $n_r=n_0\cdot 2^r$ preguntas. Hay $R=\log_2\lvert C\rvert$ rondas, hasta que queda uno.

**Costo.** Con $\lvert C\rvert$ potencia de 2:
$$T(\lvert C\rvert,n_0)=\sum_{r=0}^{R-1}\lvert C_r\rvert\cdot n_r=\sum_{r=0}^{R-1}\frac{\lvert C\rvert}{2^r}\cdot n_0 2^r=\sum_{r=0}^{R-1}\lvert C\rvert\,n_0=\lvert C\rvert\cdot n_0\cdot\log_2\lvert C\rvert.$$

Cada ronda cuesta lo mismo, $\lvert C\rvert\,n_0$: se descartan la mitad de los candidatos, pero los que quedan reciben el doble de preguntas.

**Independencia de $n$.** El costo es $O(\lvert C\rvert\log\lvert C\rvert)$ consultas y no depende de $n$, *siempre que* $n\ge n_0\,2^{R-1}=n_0\lvert C\rvert/2$. Si no, la última ronda se limita a $n$ y el costo baja.

**Cuando $\lvert C\rvert$ no es potencia de 2.** Se conservan $\lceil\lvert C_r\rvert/2\rceil$ candidatos por ronda y hay $\lceil\log_2\lvert C\rvert\rceil$ rondas. El costo exacto lo calcula [`costo_sh`](../algoritmos.py).

**Cómputo.** Además de las consultas, se ordena cada ronda: $\sum_r \lvert C_r\rvert\log\lvert C_r\rvert = O(\lvert C\rvert\log\lvert C\rvert)$. El tiempo total sigue siendo $\Theta(\lvert C\rvert\, n_0\log\lvert C\rvert)$.

### 4.2 Los casos del enunciado

| $\lvert C\rvert$ | $n$ | consultas medidas | fórmula exacta (con $\lceil\cdot\rceil$) | $\lvert C\rvert\,n_0\log_2\lvert C\rvert$ |
|---|---|---|---|---|
| 144 | 150 | 2444 | 2444 (la última ronda se limita a $n$) | 2064.9 |
| 144 | 512 | 2656 | 2656 | 2064.9 |
| 3840 | 4096 | 93 696 | 93 696 | 91 444.9 |
| $2^R$, $R=4..12$ | 4096 | $=\lvert C\rvert\,n_0 R$ | $=\lvert C\rvert\,n_0 R$ | igual |

- **Cuando $\lvert C\rvert$ es potencia de 2,** la igualdad $T=\lvert C\rvert\,n_0\log_2\lvert C\rvert$ se cumple **exactamente**. Por ejemplo, $\lvert C\rvert=256$ da $4096$ consultas para todo $n\in\{256,\dots,8192\}$ (`e3_sh_independencia_n.csv`).
- **Con $\lvert C\rvert=3840$,** el "exactamente $91\,444$" del enunciado no puede cumplirse: el valor correcto es 93 696.

En tiempo, la pendiente log-log medida es **1.19**, igual a la de $\lvert C\rvert\log_2\lvert C\rvert$ en ese rango (1.19).

### 4.3 Garantía

La versión con presupuesto fijo (Karnin, Koren y Somekh, 2013, Teorema 4.1) identifica la mejor configuración con probabilidad de error a lo sumo

$$3\log_2\lvert C\rvert\cdot\exp\!\Big(-\frac{B}{8\,H_2\log_2\lvert C\rvert}\Big),\qquad H_2=\max_j \frac{j}{\Delta_j^2},$$

donde $\Delta_j$ es la brecha entre la mejor precisión y la de la $j$-ésima mejor. Es la garantía que se aplica en el reparto adaptativo (sección 6).

---

## 5. Algoritmo 3 · Descenso por coordenadas (búsqueda local)

### 5.1 Deducción

Se fija una muestra de $n_0$ instancias. En cada pasada se recorren las $m$ ranuras y, para cada una, se evalúan sus $k_s$ opciones con las demás fijas; se adopta la mejor solo si mejora **estrictamente**. Una pasada hace $\sum_{s=1}^{m}k_s\le m\cdot k_{max}$ evaluaciones de $n_0$ consultas.

**Costo en $I$ pasadas.** Se suma la evaluación inicial y se reusan, gracias al caché, las configuraciones ya evaluadas:

$$T(n_0)\ \le\ \Bigl(1+I\sum_s k_s\Bigr)n_0 = O(I\cdot m\cdot k_{max}\cdot n_0),$$

que con $m=5$ fijo es el $O(I\cdot k_{max}\cdot n_0)$ del enunciado.

**Terminación.** Cada cambio sube estrictamente los aciertos en la muestra, que valen entre 0 y $n_0$. Por eso hay a lo sumo $n_0$ cambios y el algoritmo nunca cicla, incluso sin el tope $I$.

**El sistema real.** Con $k=8$, $m=5$, $n_0=100$ e $I=3$, la cota da $(1+3\cdot40)\cdot100=12\,100$ consultas. La primera entrega gastó 10 300.

### 5.2 Validación (E4)

**Crece $n_0$** (7 tamaños, de 25 a 1600). Las consultas medidas siempre quedan por debajo de la cota; en el peor de los 5 arranques llegan a la mitad: 35 200 frente a 68 800 con $n_0=1600$. La pendiente log-log del tiempo es 0.83 frente a 1 teórica. Con $n_0$ pequeño, el costo fijo de cada llamada pesa más que el trabajo proporcional a $n_0$ (tiempos menores de 1 ms), y por eso la pendiente queda algo por debajo.

**Crece $k$** ($m=5$, $k=2..8$). Las evaluaciones medidas en el peor arranque igualan la cota $1+3\cdot5k$ cuando se usan las 3 pasadas (por ejemplo, 121 con $k=8$). Cuando el algoritmo converge antes, quedan por debajo.

### 5.3 Riesgo de óptimos locales

**Definición.** $c$ es un óptimo local (1-opt) si ningún cambio de una sola ranura la mejora. El algoritmo garantiza solo eso: termina en un óptimo local de la muestra (`test_coordenadas_es_optimo_local_en_la_muestra`).

**Sin interacción, hay garantía.** En la imagen de la reducción (cobertura pura), la función $c\mapsto\lvert\bigcup S_{c_s}\rvert$ es submodular y monótona, y elegir una opción por ranura es una matroide de partición. Por el resultado de Fisher, Nemhauser y Wolsey (1978) sobre búsqueda local, todo óptimo local cubre **al menos la mitad** del óptimo:
$$\mathrm{aciertos}(c_{loc})\ge \tfrac12\,\mathrm{OPT}.$$
Lo verifica `test_coordenadas_es_media_aproximacion_en_cobertura`, y en E6 la peor razón observada fue 0.875.

**Con interacción, no hay garantía constante.** En [`trampa_optimo_local(g, h)`](../sintetico.py), con $h<g$:

- $g$ instancias exigen las reglas $\{X,Y\}$ y $h$ instancias exigen $\{Z\}$;
- en la ranura $a$, la opción $a_0$ cubre $Z$ y la opción $a_1$ cubre $X$ pero rompe $Z$;
- en la ranura $b$, la opción $b_0$ cubre $Z$ y la opción $b_1$ cubre $Y$ pero rompe $Z$.

Entonces $\mathrm{aciertos}(a_0,b_0)=h$, $\mathrm{aciertos}(a_1,b_0)=\mathrm{aciertos}(a_0,b_1)=0$ y $\mathrm{aciertos}(a_1,b_1)=g$. Desde $(a_0,b_0)$, todo cambio de una sola ranura empeora: el descenso se detiene allí con razón $h/g$, que tiende a 0. Hacen falta dos cambios simultáneos, porque las dos ranuras solo sirven juntas.

**E6: 100 instancias aleatorias por nivel de interacción**, con la muestra completa ($n_0=n$), así que el único error posible es el óptimo local:

| interacción (`p_rompe`) | llega al óptimo global, 1 arranque | con 5 arranques | razón media | peor razón |
|---|---|---|---|---|
| 0.00 | 77 % | 97 % | 0.97 | 0.67 |
| 0.08 | 61 % | 91 % | 0.92 | 0.41 |
| 0.24 | 45 % | 84 % | 0.81 | 0.07 |
| cobertura pura | 92 % | 92 % | 0.996 | 0.875 |

![E6](../resultados_parte2/e6_optimos_locales.png)

**Lectura.** A más interacción entre ranuras, más óptimos locales. Reiniciar desde varios puntos al azar lo mitiga mucho, pero no da garantía.

---

## 6. Algoritmo 4 · Reparto del presupuesto $B$

| Esquema | Regla | Consultas | Cómputo |
|---|---|---|---|
| Uniforme | $m=\lfloor B/\lvert C\rvert\rfloor$ preguntas a cada configuración | $\lvert C\rvert\cdot m\le B$ | $O(\lvert C\rvert\cdot m)$ |
| Adaptativo: SH con $B$ (Karnin et al., 2013) | $R=\lceil\log_2\lvert C\rvert\rceil$ rondas; en cada una, $\lfloor B/(\lvert C_r\rvert R)\rfloor$ preguntas por sobreviviente; sobrevive la mejor mitad según la media acumulada | $\sum_r\lvert C_r\rvert\cdot\frac{B}{\lvert C_r\rvert R}=B$ | $O(B+\lvert C\rvert\log\lvert C\rvert)$ |
| UCB1, variante 4.5 (Auer, Cesa-Bianchi y Fischer, 2002) | cada configuración es un brazo; se jala el de mayor $\hat\mu_j+\sqrt{2\ln t/n_j}$ y se recomienda el más jalado | $B$ | $O(B\cdot\lvert C\rvert)$ |

**Limitación del reparto uniforme.** Con $m$ preguntas, la precisión estimada de una configuración con precisión real $p$ tiene varianza $p(1-p)/m$, y vale 0 con probabilidad $(1-p)^m$. Por ejemplo, con $p=0.4$ y $m=2$, una configuración buena aparece con 0 % el 36 % de las veces. Con 144 candidatas, el máximo de las estimaciones lo gana casi siempre una configuración con suerte, no la mejor.

**Garantía de UCB1.** El número esperado de jalones de un brazo subóptimo con brecha $\Delta_j$ es a lo sumo $8\ln t/\Delta_j^2+1+\pi^2/3$ (Auer et al., 2002, Teorema 1). UCB1 minimiza el arrepentimiento acumulado; no está diseñado para identificar el mejor brazo, que es lo que aquí se necesita.

### 6.1 Resultados (E5)

**Montaje.** $\lvert C\rvert=144$ y 30 instancias aleatorias por punto. Se busca con $n=150$ instancias y la configuración elegida se mide en 3000 instancias nuevas de la misma distribución. La tabla da los puntos de precisión perdidos frente al óptimo exacto de prueba (menor es mejor) y, entre paréntesis, el porcentaje de veces que se elige la configuración óptima.

| $B/\lvert C\rvert$ | uniforme | adaptativo (SH con $B$) | UCB1 |
|---|---|---|---|
| 1 | 24.8 (3 %) | 25.4 (3 %) | 32.3 (0 %) |
| 2 | 21.9 (0 %) | **12.0** (27 %) | 19.8 (7 %) |
| 4 | 18.8 (13 %) | **3.8** (53 %) | 11.2 (23 %) |
| 8 | 8.9 (23 %) | **2.6** (57 %) | 8.3 (30 %) |
| 16 | 8.1 (27 %) | **1.8** (57 %) | 3.4 (50 %) |
| 64 | 2.1 (60 %) | **0.3** (80 %) | 1.1 (67 %) |

![E5](../resultados_parte2/e5_reparto.png)

**Conclusión.** Con el mismo presupuesto, el reparto adaptativo aprovecha mejor $B$ en todos los valores $B\ge2\lvert C\rvert$.

- **Frente al uniforme,** el adaptativo necesita unas 16 veces menos presupuesto para la misma pérdida: con $B=4\lvert C\rvert$ pierde 3.8 puntos, mientras que el uniforme necesita $B=64\lvert C\rvert$ para bajar a 2.1.
- **Con $B=\lvert C\rvert$ no hay diferencia,** porque no sobra presupuesto para adaptar nada.
- **UCB1 queda en medio:** concentra los jalones en los brazos buenos, pero el término $\sqrt{2\ln t/n_j}$ lo obliga a seguir explorando.

---

## 7. Variante: espacio extendido con temperatura

La temperatura se agrega como una ranura más, con 3 niveles: $k=(2,2,3,3,4,3)$ y $\lvert C'\rvert=3\lvert C\rvert=432$. Con $\tau>0$, cada respuesta correcta se estropea con probabilidad 0.05 ($\tau=0.3$) o 0.15 ($\tau=0.7$), de forma determinista por (configuración, instancia).

| | $\lvert C\rvert=144$ | $\lvert C'\rvert=432$ |
|---|---|---|
| Nodos del peor caso, $N$ | 198 | 630 ($=198+144\cdot3$) |
| Exacto, peor caso en consultas, $\lvert C\rvert\cdot n$ ($n=150$) | 21 600 | 64 800 |
| SH sin tope en $n$ | 2656 | 8160 |
| SH con $n=150$ (medido) | 2444 | 7012 |
| Coordenadas, evaluaciones por pasada $\sum k_s$ | 14 | 17 |

**Recálculo de $T$.**

- **Exacto:** $N' = N + \lvert C\rvert\cdot 3$ (un nivel más del árbol), así que $T'=n(N'+\lvert C'\rvert+1)$ crece un factor de ≈ 3. Sigue siendo $O(\lvert C'\rvert\cdot n)$.
- **Successive Halving:** como $\log_2(3\lvert C\rvert)=\log_2\lvert C\rvert+\log_2 3$, $T'=3\lvert C\rvert\, n_0(\log_2\lvert C\rvert+1.58)$.
- **Coordenadas:** solo suma $k_{m+1}=3$ evaluaciones por pasada.

En E5 con $\lvert C'\rvert=432$ (15 instancias) la conclusión no cambia: el adaptativo pierde 4.1 puntos con $B=4\lvert C'\rvert$, frente a 14.5 del uniforme y 11.7 de UCB1 (`e5_reparto_temperatura.png`).

---

## 8. Resumen de la validación experimental

**Método.** Para cada algoritmo se mide el tiempo con al menos 5 tamaños crecientes y se ajusta una constante $c$ con $T_{med}\approx c\cdot f(n)$. Se reportan el coeficiente de variación de $T_{med}/f$ y las pendientes log-log, medida y teórica (`resultados_parte2/resumen_ajustes.csv`).

| Algoritmo | Crece | $f$ teórica | Tamaños | Pendiente medida | Pendiente teórica |
|---|---|---|---|---|---|
| Fuerza bruta | $n$ (250–8000) | $\lvert C\rvert\cdot n$ | 6 | 1.02 | 1.00 |
| Backtracking, peor caso | $n$ (250–8000) | $\lvert C\rvert\cdot n$ | 6 | 1.00 | 1.00 |
| Backtracking, peor caso | $\lvert C\rvert=3^m$ (9–6561) | $(N+\lvert C\rvert)\cdot n$ | 7 | 0.91 | 1.01 |
| Successive Halving | $\lvert C\rvert=2^R$ (16–4096) | $\lvert C\rvert\log_2\lvert C\rvert$ | 9 | 1.19 | 1.19 |
| Descenso por coordenadas | $n_0$ (25–1600) | $I\sum k\cdot n_0$ | 7 | 0.83 | 1.00 |

Los conteos de operaciones y consultas no tienen ruido de medición y coinciden **exactamente** con la teoría: $N$ en el peor caso del backtracking y $\lvert C\rvert n_0\log_2\lvert C\rvert$ en Successive Halving. Las desviaciones de las pendientes de tiempo se deben al costo fijo de Python cuando las mediciones duran menos de un milisegundo.

---

## 9. Cómo reproducir

```bash
pip install -r requirements-dev.txt
python -m pytest -q tests/           # todas las pruebas (sin GPU)
python experimentos.py               # ≈ 1 min: CSV y PNG en resultados_parte2/
python experimentos.py rapido        # versión corta (≈ 5 s)
```

El notebook [`parte2_G01.ipynb`](../parte2_G01.ipynb) corre lo mismo y muestra tablas y gráficas. En Colab basta CPU.

## Referencias

- Auer, P., Cesa-Bianchi, N. y Fischer, P. (2002). Finite-time analysis of the multiarmed bandit problem. *Machine Learning*, 47, 235–256.
- Feige, U. (1998). A threshold of ln n for approximating set cover. *Journal of the ACM*, 45(4), 634–652.
- Fisher, M. L., Nemhauser, G. L. y Wolsey, L. A. (1978). An analysis of approximations for maximizing submodular set functions — II. *Mathematical Programming Study*, 8, 73–87.
- Garey, M. R. y Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman.
- Karnin, Z., Koren, T. y Somekh, O. (2013). Almost optimal exploration in multi-armed bandits. *Proceedings of ICML 2013*, PMLR 28(3), 1238–1246.
