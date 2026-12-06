# Proyecto Oráculo · Grupo G01

**Análisis y Diseño de Algoritmos (ADAG) · Ingeniería de Sistemas · Universidad de Caldas · 2026-2**

| | |
|---|---|
| Integrante | Jackeline Rivera Aguilera |
| Grupo / subproyecto | G01 · Proyecto Oráculo (búsqueda de la configuración de prompt) |
| Entregas | **Primera** (semanas 1–4): formalización, NP-dureza y solución base sobre el oráculo real · **Segunda** (enunciado [`docs/Proyecto_ADAG1.docx`](docs/Proyecto_ADAG1.docx)): reducción desde Cobertura Máxima, algoritmos 1–4, variantes y validación experimental con instancias sintéticas · **Guía 2026-B** (G1): eliminación sucesiva, búsqueda local y reparto uniforme sobre las 32 768 configuraciones, con temperatura, recocido simulado y UCB1 |
| Versión entregada | rama `main` |
| Repositorio base | Fork de [DanielMelo404/Proyecto-Oraculo-AyD](https://github.com/DanielMelo404/Proyecto-Oraculo-AyD). Sus instrucciones originales están en [`docs/README_original_curso.md`](docs/README_original_curso.md) |

## El problema en una línea

Elegir un índice (0–7) para cada una de las cinco ranuras del prompt (`rol`, `estrategia`, `formato`, `estilo`, `cierre`) y una temperatura, de modo que el modelo Qwen3-1.7B cumpla el mayor número posible de restricciones verificables. Son 8⁵ = 32 768 configuraciones y cada evaluación cuesta unos 3 minutos de GPU. La solución base encuentra una buena configuración sin probarlas todas.

## Resultado

| | |
|---|---|
| Configuración ([`entrega.json`](entrega.json)) | `rol 6 · estrategia 6 · formato 0 · estilo 7 · cierre 3 · temperatura 0.0` |
| Precisión en búsqueda (100 instancias) | **21 %**. Sin instrucciones: 16 % |
| Precisión en validación (`oraculo.validar`, 87 instancias) | **18,4 %** |
| Garantía | Óptimo local 1-opt: ninguna configuración que cambie una sola ranura la supera (35 vecinos evaluados). **No** es un óptimo global demostrado |
| Costo | 103 evaluaciones = 10 300 consultas, frente a 3 276 800 de la fuerza bruta (0,31 %) |

La nota no sale de estos números: la profesora evalúa `entrega.json` sobre un conjunto de prueba privado con [`evaluacion_G01.ipynb`](evaluacion_G01.ipynb).

## Segunda entrega: casos de control de la guía

Sigue la [guía de la segunda entrega](docs/Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf) para el **G1 · Oráculo**. El informe por pieza (tamaño de la entrada, deducción de T(n), garantía o contraejemplo y medición) está en [`docs/INFORME_SEGUNDA_ENTREGA_G1.md`](docs/INFORME_SEGUNDA_ENTREGA_G1.md).

**Espacio:** 5 ranuras × 8 opciones = **32 768** configuraciones con temperatura 0.0, o **98 304** con 0.0, 0.3 y 0.7. La búsqueda usa las **100** instancias de `busqueda`; las **87** de validación no se usan para buscar.

**Emparejamiento declarado** (cada algoritmo recibe exactamente una variante):

| Algoritmo | Variante |
|---|---|
| Eliminación sucesiva | Temperatura |
| Búsqueda local por coordenadas | Recocido simulado (metaheurística) |
| Reparto uniforme | UCB1 |

El backtracking de la primera parte queda como referencia exacta.

**Comandos** (local, solo CPU, Python 3.10+, sin dependencias para los controles). Cada uno imprime el resultado y guarda `evidencia/<caso>.json` con el resultado, el tiempo, la traza y la semilla (fija: 2026).

| Caso de control | Comando | Resultado esperado |
|---|---|---|
| Solución base de la 1ª entrega (sigue corriendo) | `python controles_g1.py base` | óptimo local 1-opt, 31/100 |
| Backtracking: referencia exacta | `python controles_g1.py backtracking` | 31/100 |
| Eliminación sucesiva, n0 = 1, n = 100 | `python controles_g1.py es` | **280 376 consultas** |
| Eliminación sucesiva + temperatura (98 304) | `python controles_g1.py es-temperatura` | **841 428 consultas** |
| Contraejemplo de la búsqueda local | `python controles_g1.py contraejemplo` | desde (A1, B1) se queda en **1**; el recocido llega a 2 |
| Recocido simulado vs búsqueda local | `python controles_g1.py local-vs-recocido` | 30 inicios al azar |
| UCB1 vs reparto uniforme | `python controles_g1.py ucb1-vs-uniforme` | 5 valores de B × **100 repeticiones** |
| Todos | `python controles_g1.py todos` | ≈ 6 min |

**Con otros datos (p. ej. los del monitor) y con log:**

```bash
python controles_g1.py todos --datos sus_datos.json            # ≈ 6 min
python controles_g1.py todos --datos sus_datos.json --rapido   # < 1 min (UCB1: 10 repeticiones; recocido: 10 inicios)
```

- `--datos` acepta una lista JSON de instancias con el formato de `datos_visibles.json`. Si no traen `split`, el ≈ 53 % inicial va a búsqueda y el resto a validación. Si no traen `ids`, la familia se toma de `familia` (o de `restriccion`).
- Con `--datos`, la evidencia va a `evidencia/<nombre del archivo>/` y no pisa la entregada.
- Toda ejecución guarda la salida completa de la consola en `log_<fecha>_<hora>.txt` dentro de esa carpeta. Ese archivo es el historial de la ejecución.

También se pueden correr todos, con tablas y gráficas, en [`segunda_entrega_G01.ipynb`](segunda_entrega_G01.ipynb) (Colab o local, solo CPU).

**Medición contra T(n):**

```bash
python mediciones_g1.py   # 5+ tamaños por pieza → evidencia/mediciones.csv y evidencia/med_*.png (requiere matplotlib)
```

La evidencia se corre con una caja simulada con la misma forma que el oráculo real (`espacio_g1.oraculo_simulado`): las 100 + 87 instancias reales y el catálogo 5 × 8. Con el oráculo real, a ≈ 1,8 s por consulta, las 280 376 consultas serían ≈ 140 h de GPU. `espacio_g1.CajaReal` conecta los mismos algoritmos con `oraculo.Oraculo` en Colab. El número de consultas no depende de la caja.

## Segunda parte (versión anterior): algoritmos sobre instancias sintéticas

Sobre instancias **sintéticas** de tamaño creciente, sin GPU. Las deducciones completas están en [`docs/PARTE2_ANALISIS.md`](docs/PARTE2_ANALISIS.md).

| Algoritmo | Eficiencia deducida | Validación |
|---|---|---|
| 1 · Backtracking con poda por cota superior (exacto) | peor caso n·(N + \|C\| + 1) = O(\|C\|·n) | nodos del peor caso = N exactamente; pendiente log-log en n: 1.00 |
| 2 · Successive Halving | \|C\|·n0·log2\|C\| consultas, sin depender de n | consultas medidas = fórmula para \|C\| = 16…4096 |
| 3 · Descenso por coordenadas | ≤ (1 + I·Σk)·n0 = O(I·m·k_max·n0) | siempre bajo la cota; óptimos locales medidos (E6) |
| 4 · Reparto de B: uniforme vs adaptativo vs UCB1 | B consultas | el adaptativo pierde 3.8 puntos con B = 4·\|C\|; el uniforme, 18.8 |
| Variantes 4.5 | temperatura (\|C\| = 432) y UCB1 | E5 con \|C\| = 432 |

NP-dureza: reducción **Cobertura Máxima ≤p configuración de prompts** (sección 2 del análisis), comprobada en `tests/test_parte2.py`.

## Notebooks

| Notebook | Para qué | Colab |
|---|---|---|
| [`busqueda_G01_resultado.ipynb`](busqueda_G01_resultado.ipynb) | **Evidencia de la búsqueda**: ejecución completa con salidas, trazas, interpretación, curva y validación | Solo lectura |
| [`busqueda_G01.ipynb`](busqueda_G01.ipynb) | El mismo notebook, sin salidas, para volver a ejecutar la búsqueda | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/J2517/ADA-2026-2-GP01/blob/main/busqueda_G01.ipynb) |
| [`evaluacion_G01.ipynb`](evaluacion_G01.ipynb) | **Evaluación** de `entrega.json` sobre datos privados, sin editar nada | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/J2517/ADA-2026-2-GP01/blob/main/evaluacion_G01.ipynb) |
| [`segunda_entrega_G01.ipynb`](segunda_entrega_G01.ipynb) | **Segunda entrega (guía 2026-B)**: todos los casos de control (280 376, 841 428, contraejemplo, recocido, UCB1 vs uniforme) y las mediciones contra T(n) (ejecutado; solo CPU) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/J2517/ADA-2026-2-GP01/blob/main/segunda_entrega_G01.ipynb) |
| [`parte2_G01.ipynb`](parte2_G01.ipynb) | **Segunda parte**: algoritmos 1–4, reducción, experimentos y gráficas (ejecutado; solo CPU) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/J2517/ADA-2026-2-GP01/blob/main/parte2_G01.ipynb) |
| [`proyecto_oraculo.ipynb`](proyecto_oraculo.ipynb) | Notebook original del curso (sin modificar), como referencia | — |

## Estructura del repositorio

```
ADA-2026-2-GP01/
├── busqueda.py                    # Algoritmo de búsqueda (fases 0–4)
├── registro.py                    # Bitácora de evaluaciones y exportación a CSV
├── evaluacion.py                  # Carga/validación de entrega.json, lectura de datos, verificadores
├── sintetico.py                   # 2ª parte: instancias sintéticas, reducción y oráculo que cobra consultas
├── algoritmos.py                  # 2ª parte: backtracking, fuerza bruta, SH, coordenadas, repartos, UCB1
├── experimentos.py                # 2ª parte: mediciones, ajuste contra T(n) y gráficas
├── espacio_g1.py                  # 2ª entrega (guía): espacio 32 768 / 98 304, particiones, caja simulada y CajaReal
├── variantes_g1.py                # 2ª entrega (guía): eliminación sucesiva, recocido, reparto uniforme, UCB1
├── controles_g1.py                # 2ª entrega (guía): un comando por caso de control → evidencia/
├── mediciones_g1.py               # 2ª entrega (guía): tiempo en 5+ tamaños contra T(n) → evidencia/
├── evidencia/                     # 2ª entrega (guía): JSON de cada control, mediciones.csv y gráficas
├── segunda_entrega_G01.ipynb      # 2ª entrega (guía): notebook ejecutado con todos los controles
├── parte2_G01.ipynb               # 2ª parte: notebook ejecutado
├── resultados_parte2/             # 2ª parte: CSV y PNG de los experimentos
├── busqueda_G01.ipynb             # Notebook de búsqueda (limpio)
├── busqueda_G01_resultado.ipynb   # Notebook de búsqueda ejecutado (evidencia)
├── evaluacion_G01.ipynb           # Notebook de evaluación para la profesora
├── entrega.json                   # Configuración ganadora
├── registro_busqueda.csv          # Las 103 evaluaciones (configuración, precisión, costo, familias violadas)
├── cribado.csv                    # Resultado de la fase 1 por ranura y opción
├── oraculo.py · ayudas.py         # Del curso, sin modificar
├── datos_visibles.json            # Del curso: 100 búsqueda + 87 validación (+ 263 descartadas)
├── proyecto_oraculo.ipynb         # Notebook original del curso
├── requirements.txt               # Dependencias para Colab (GPU)
├── requirements-dev.txt           # Dependencias para las pruebas locales
├── tests/                         # Pruebas con un oráculo simulado (sin GPU)
└── docs/
    ├── MANUAL_TECNICO.md          # Manual técnico de la solución base
    ├── PARTE2_ANALISIS.md         # 2ª parte: reducción, deducción de T(n) y validación experimental
    ├── INFORME_SEGUNDA_ENTREGA_G1.md  # 2ª entrega (guía): una sección por pieza
    ├── Guia_Segunda_Entrega_ADAG_2026B_Resumen.pdf  # Guía de requisitos
    ├── Proyecto_ADAG1.docx        # Enunciado de la segunda parte
    └── README_original_curso.md   # Instrucciones originales del repositorio del curso
```

## Cómo ejecutar

**Requisitos:** Google Colab con GPU T4 y Python 3 del entorno de Colab. Cada notebook instala sus dependencias en la primera celda.

### Búsqueda (opcional: el resultado ya está en el repositorio)
1. Abrir `busqueda_G01.ipynb` en Colab y elegir **Entorno de ejecución ▸ Cambiar tipo ▸ T4 GPU**.
2. Ejecutar la celda 1 y luego **Entorno de ejecución ▸ Reiniciar sesión**.
3. Desde la celda 2: **Entorno de ejecución ▸ Ejecutar las celdas posteriores**. Pide acceso a Google Drive para guardar el caché.
4. Desde cero tarda unas 5–6 horas de GPU (≈ 3–3,7 min por evaluación). Si la sesión se corta, al volver a ejecutar lo ya generado sale del caché de Drive en segundos.

### Evaluación
1. Abrir `evaluacion_G01.ipynb` en Colab con **T4 GPU**.
2. **Ejecutar todo.** La primera celda instala las dependencias y reinicia la sesión sola.
3. **Ejecutar todo** otra vez.
4. Cuando se pida, subir el archivo de prueba (JSON o JSONL). Si se cancela, corre en modo demostración con la partición de validación.

### Pruebas (local, sin GPU, ~1 s)
```bash
pip install -r requirements-dev.txt
python -m pytest -q tests/
```
Resultado esperado: `102 passed`.

### Segunda parte (local o Colab, solo CPU, ≈ 1 min)
```bash
python experimentos.py          # CSV y PNG en resultados_parte2/
python experimentos.py rapido   # versión corta (≈ 5 s)
```
O abrir [`parte2_G01.ipynb`](parte2_G01.ipynb) y ejecutar todo.

## Documentación

- **Manual técnico:** [`docs/MANUAL_TECNICO.md`](docs/MANUAL_TECNICO.md). Entorno, arquitectura, algoritmo, formatos de entrada/salida, uso, pruebas y limitaciones.
- **Informe de la segunda entrega (guía 2026-B):** [`docs/INFORME_SEGUNDA_ENTREGA_G1.md`](docs/INFORME_SEGUNDA_ENTREGA_G1.md). Una sección por pieza: tamaño, T(n), garantía o contraejemplo y medición.
- **Análisis de la segunda parte:** [`docs/PARTE2_ANALISIS.md`](docs/PARTE2_ANALISIS.md). Reducción desde Cobertura Máxima, T(n) de cada algoritmo, garantías citadas y validación experimental.
- **Informe académico** de la primera entrega (formalización, NP-dureza por reducción desde 3-SAT, proceso y resultados): se entregó aparte.

## Créditos

- `oraculo.py`, `ayudas.py`, `datos_visibles.json` y `proyecto_oraculo.ipynb` son del repositorio del curso ([DanielMelo404/Proyecto-Oraculo-AyD](https://github.com/DanielMelo404/Proyecto-Oraculo-AyD)) y no se modificaron.
- Verificadores de restricciones: [allenai/open-instruct](https://github.com/allenai/open-instruct) (IFEvalG) e [allenai/IFBench](https://github.com/allenai/IFBench).
- Modelo: [Qwen/Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B).
