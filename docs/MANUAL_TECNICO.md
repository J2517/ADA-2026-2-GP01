# Manual técnico · Proyecto Oráculo · Grupo G01

**Proyecto Oráculo: búsqueda de la configuración de prompt bajo presupuesto**  
Solución base (primera entrega) y algoritmos con validación experimental (segunda entrega)

| | |
|---|---|
| Curso | Análisis y Diseño de Algoritmos · 2026-2 |
| Grupo | G01 · Grupo 1 |
| Autora | Jackeline Rivera Aguilera |
| Docente | Luz Enith Guerrero Mendieta |
| Versión del documento | 2.0 |
| Versión del software | Rama `main` (primera entrega) y rama `parte2/algoritmos-y-experimentos` (segunda entrega) |
| Repositorio | https://github.com/J2517/ADA-2026-2-GP01 |
| Fecha | 4 de diciembre de 2026 |

## Control de versiones

**Tabla 1. Historial del documento**

| Versión | Fecha | Entrega | Cambios |
|---|---|---|---|
| 1.0 | Semana 4 de 2026-2 | Primera [E1] | Solución base sobre el oráculo real: búsqueda en cinco fases, registro, control del presupuesto B, evaluación sobre datos privados y 27 pruebas automáticas. |
| 2.0 | 04/12/2026 | Segunda [E2] | Modelo sintético, reducción desde Cobertura Máxima, backtracking con poda, Successive Halving, descenso por coordenadas, repartos del presupuesto (uniforme, adaptativo y UCB1), variante con temperatura, experimentos E1–E7 y 50 pruebas nuevas. El manual se reorganiza como documento técnico único para las dos entregas. |
| 2.1 | 06/12/2026 | Segunda [E2], guía 2026-B | Módulos y formatos nuevos para la guía del G1 (sección 7.5): espacio de 32 768 / 98 304 configuraciones con las 100 instancias de búsqueda, eliminación sucesiva (280 376 y 841 428 consultas), recocido simulado, reparto uniforme y UCB1 sobre las 32 768, casos de control con evidencia y mediciones en 5+ tamaños. 25 pruebas nuevas (102 en total). |

### Convenciones de este documento

Cada componente lleva una etiqueta que indica a qué entrega pertenece:

**Tabla 2. Etiquetas de origen**

| Etiqueta | Significado |
|---|---|
| [E1] | Desarrollado en la primera entrega (semanas 1 a 4). |
| [E2] | Desarrollado en la segunda entrega. |
| [Curso] | Suministrado por el curso; se usa sin modificar. |

Los nombres de archivos, funciones, parámetros y comandos se escriben en `fuente monoespaciada`. Las rutas son relativas a la raíz del repositorio.

### Contenido

- 1. Introducción
- 2. Descripción general del sistema
- 3. Requisitos del sistema
- 4. Instalación y configuración
- 5. Arquitectura
- 6. Componentes de la primera entrega [E1]
- 7. Componentes de la segunda entrega [E2] (7.5: guía 2026-B)
- 8. Referencia de la API
- 9. Estructuras de datos
- 10. Formatos de archivos
- 11. Procedimientos de operación
- 12. Pruebas y validación
- 13. Solución de problemas
- 14. Limitaciones y supuestos
- 15. Mantenimiento y extensión
- 16. Glosario
- 17. Referencias

## 1. Introducción

### 1.1 Propósito del documento

Este manual describe la arquitectura, la instalación, la configuración, la operación, la interfaz de programación y la validación del software del Proyecto Oráculo del grupo G01. Sirve para instalar el sistema, reproducir los resultados de las dos entregas, entender cómo está construido cada módulo y extenderlo sin romper lo existente.

La formalización del problema, las demostraciones (NP-dureza, deducción de las funciones de eficiencia) y la discusión de resultados están en el informe académico. Este documento solo cubre el software y remite al informe cuando hace falta.

### 1.2 Alcance

El sistema tiene dos partes, una por entrega:

- **Primera entrega [E1]:** busca una configuración de prompt consultando el modelo de lenguaje real (Qwen3-1.7B en GPU), registra cada evaluación, respeta un presupuesto de consultas B, valida la configuración elegida y la exporta en `entrega.json`. Incluye un cuaderno para calificar esa configuración sobre datos privados.
- **Segunda entrega [E2]:** implementa y mide los algoritmos que pide el enunciado (exacto con poda, Successive Halving, descenso por coordenadas, repartos del presupuesto y variantes) sobre instancias sintéticas de tamaño creciente, con un oráculo simulado que contabiliza las consultas igual que el real. No usa GPU.

### 1.3 Público objetivo

- Docente y evaluadores que necesiten ejecutar o calificar la solución.
- Estudiantes o desarrolladores que vayan a mantener o extender el código.

Se asume conocimiento básico de Python, de la línea de comandos y de Google Colab.

### 1.4 Notación

**Tabla 3. Símbolos usados en el manual**

| Símbolo | Significado |
|---|---|
| m | Número de ranuras del prompt (5 en el sistema real). |
| k_s, k_max | Opciones de la ranura s y el máximo entre ranuras (8 en el sistema real). |
| C, \|C\| | Espacio de configuraciones y su tamaño, \|C\| = k_1 · … · k_m (32 768 en el sistema real; 144 o 432 en las instancias sintéticas del enunciado). |
| n | Número de instancias de búsqueda (100 en el sistema real). |
| n0 | Tamaño de la muestra de instancias por evaluación (Successive Halving y descenso por coordenadas). |
| B | Presupuesto máximo de consultas al modelo. |
| I | Número máximo de pasadas del descenso por coordenadas. |
| τ | Temperatura de generación (0.0, 0.3 o 0.7). |
| Consulta | Una instancia generada y verificada con una configuración. Es la unidad de costo. |
| Evaluación | Una configuración evaluada sobre un conjunto de instancias (cuesta tantas consultas como instancias). |

### 1.5 Documentos relacionados

**Tabla 4. Documentación del proyecto**

| Documento | Contenido |
|---|---|
| Informe académico (Google Docs / PDF) | Formalización, NP-dureza (3-SAT y Cobertura Máxima), deducción de T(n), resultados y Anexo A con las deducciones manuscritas. |
| `README.md` | Resumen del proyecto, resultados y enlaces a Colab. |
| `docs/PARTE2_ANALISIS.md` | Análisis formal de la segunda entrega: reducción, T(n) de cada algoritmo y validación experimental. |
| `docs/Proyecto_ADAG1.docx` | Enunciado de la segunda entrega. |
| `docs/README_original_curso.md` | Instrucciones originales del repositorio del curso. |

## 2. Descripción general del sistema

### 2.1 Problema que resuelve

Un prompt se arma con cinco ranuras de texto instruccional (`rol`, `estrategia`, `formato`, `estilo`, `cierre`), cada una con 8 opciones, más una temperatura. El objetivo es elegir la configuración con la que el modelo cumple todas las restricciones verificables del mayor número de peticiones. Cada petición se califica todo-o-nada. Hay 8⁵ = 32 768 configuraciones y evaluar una sobre 100 instancias cuesta unos 3 minutos de GPU, así que probarlas todas es inviable: el software busca una buena configuración gastando pocas consultas y, en la segunda entrega, analiza el costo de distintos algoritmos para hacerlo.

### 2.2 Componentes por entrega

**Tabla 5. Componentes del sistema**

| Componente | Entrega | Función |
|---|---|---|
| `busqueda.py` | [E1] | Algoritmo de búsqueda en cinco fases sobre el oráculo real. |
| `registro.py` | [E1] | Bitácora de evaluaciones, exportación a CSV y control del presupuesto B. |
| `evaluacion.py` | [E1] | Validación de `entrega.json`, lectura de datos de prueba y verificadores robustos. |
| `busqueda_G01.ipynb`, `busqueda_G01_resultado.ipynb` | [E1] | Ejecución de la búsqueda en Colab (limpio y con salidas). |
| `evaluacion_G01.ipynb` | [E1] | Calificación de la configuración sobre datos privados. |
| `tests/test_busqueda.py`, `tests/test_evaluacion.py` | [E1] | 27 pruebas con oráculo simulado. |
| `sintetico.py` | [E2] | Modelo sintético, generadores de instancias, reducción y oráculo que cobra consultas. |
| `algoritmos.py` | [E2] | Fuerza bruta, backtracking, Successive Halving, coordenadas, repartos de B y UCB1. |
| `experimentos.py` | [E2] | Experimentos E1–E7: mediciones, ajuste contra T(n), CSV y gráficas. |
| `parte2_G01.ipynb` | [E2] | Ejecución de los experimentos y lectura de resultados (solo CPU). |
| `tests/test_parte2.py` | [E2] | 50 pruebas de los algoritmos y de la reducción. |
| `oraculo.py`, `ayudas.py`, `datos_visibles.json` | [Curso] | Oráculo (caja negra), utilidades y datos visibles. |

### 2.3 Resultados de referencia

**Tabla 6. Resultados que el sistema debe reproducir**

| Medida | Valor |
|---|---|
| Configuración entregada [E1] | `rol 6 · estrategia 6 · formato 0 · estilo 7 · cierre 3 · temperatura 0.0` |
| Precisión en búsqueda (100 instancias) [E1] | 21 % (sin instrucciones: 16 %) |
| Precisión en validación (87 instancias) [E1] | 18,4 % |
| Costo de la búsqueda [E1] | 103 evaluaciones = 10 300 consultas (fuerza bruta: 3 276 800) |
| Pruebas automáticas [E1 + E2] | `77 passed` |
| Successive Halving, casos del enunciado [E2] | 2444 consultas (\|C\| = 144, n = 150), 2656 (n = 512), 93 696 (\|C\| = 3840) |
| Backtracking, peor caso [E2] | Nodos medidos = N exactamente; pendiente log-log en n ≈ 0,99 |
| Reparto con B = 4·\|C\| [E2] | Pérdida frente al óptimo: adaptativo 3,8 puntos; UCB1 11,2; uniforme 18,8 |

## 3. Requisitos del sistema

### 3.1 Hardware

**Tabla 7. Requisitos de hardware por tarea**

| Tarea | Requisito |
|---|---|
| Búsqueda y evaluación [E1] | Google Colab con GPU NVIDIA T4 (16 GB). El modelo ocupa ≈ 3,4 GB de VRAM en fp16. `ayudas.cargar_modelo` se detiene si no hay GPU. |
| Segunda entrega [E2] | Cualquier CPU. Sin GPU. La versión completa de los experimentos tarda unos minutos en un portátil. |
| Pruebas automáticas | Cualquier CPU. Sin GPU, sin modelo y sin `torch`. |

### 3.2 Software

**Tabla 8. Software requerido**

| Elemento | Versión o detalle |
|---|---|
| Python | 3.10 o superior para las pruebas y la segunda entrega (verificado con 3.13). En Colab, el Python del entorno. |
| Sistema operativo | Linux, macOS o Windows para la ejecución local. Colab para la primera entrega. |
| Git | Para clonar el repositorio y cambiar de rama. |
| Navegador | Para Google Colab y Google Drive. |

### 3.3 Dependencias

Los módulos propios (`registro.py`, `busqueda.py`, `evaluacion.py`, `sintetico.py`, `algoritmos.py`) solo usan la biblioteca estándar. Las dependencias externas son:

**Tabla 9. Dependencias por archivo**

| Archivo | Paquetes |
|---|---|
| `requirements.txt` (Colab, GPU) [E1] | `torch`, `transformers`, `accelerate`, `bitsandbytes>=0.46.1`, `tqdm`, `pandas`, `matplotlib`; verificadores: `nltk`, `spacy` (+ `en_core_web_sm`), `emoji`, `langdetect`, `immutabledict`, `absl-py`, `syllapy`. |
| `requirements-dev.txt` (local) [E1 + E2] | `pytest` (pruebas), `matplotlib` (gráficas de `experimentos.py`) y `pandas` (tablas de `parte2_G01.ipynb`). |

### 3.4 Servicios externos

**Tabla 10. Servicios y recursos externos**

| Recurso | Uso |
|---|---|
| Hugging Face | Descarga del modelo `Qwen/Qwen3-1.7B` (público, sin inicio de sesión). |
| GitHub: `allenai/open-instruct` | Verificadores IFEvalG que usa `oraculo.py`. Se clona en `/content/open-instruct`. |
| GitHub: `allenai/IFBench` (commit `1c40f0c`) | Verificadores adicionales del cuaderno de evaluación. |
| GitHub: este repositorio (raw) | Los cuadernos de Colab descargan los módulos `.py` desde la rama configurada. |
| Google Drive | Caché persistente del oráculo y registros (`/content/drive/MyDrive/oraculo_G01/`). |

## 4. Instalación y configuración

### 4.1 Obtener el código

```
git clone https://github.com/J2517/ADA-2026-2-GP01.git
cd ADA-2026-2-GP01
git checkout main
```

**Tabla 11. Ramas del repositorio**

| Rama | Contenido |
|---|---|
| `main` | Versión entregada. La segunda entrega llega a `main` cuando se fusiona su rama. |
| `parte2/algoritmos-y-experimentos` | Desarrollo de la segunda entrega [E2]. |
| `correcciones/presupuesto-y-evaluacion` | Correcciones de la retroalimentación de la primera entrega. |
| `docs/readme-manual`, `resultados/busqueda-g01`, `feature/solucion-base-busqueda` | Ramas históricas de la primera entrega. |

### 4.2 Instalación local (pruebas y segunda entrega)

1. Crear y activar un entorno virtual.
2. Instalar las dependencias de desarrollo.
3. Verificar la instalación con las pruebas.

```
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -q tests/
```

Resultado esperado: `77 passed` en unos segundos.

### 4.3 Instalación en Google Colab

**Cuadernos de la primera entrega [E1].** La primera celda instala las dependencias, clona open-instruct (y en evaluación también IFBench), descarga los módulos y los datos del repositorio y pide reiniciar la sesión. En `evaluacion_G01.ipynb` el reinicio es automático y se marca con `/content/.g01_instalado` para no repetir la instalación.

**Cuaderno de la segunda entrega [E2].** `parte2_G01.ipynb` no instala nada: en Colab descarga `registro.py`, `sintetico.py`, `algoritmos.py` y `experimentos.py` desde GitHub. En local usa los archivos de la carpeta.

```
RAMA = "main"
if "google.colab" in sys.modules and not os.path.exists("algoritmos.py"):
    REPO = f"https://raw.githubusercontent.com/J2517/ADA-2026-2-GP01/{RAMA}"
    for f in ["registro.py", "sintetico.py", "algoritmos.py", "experimentos.py"]:
        os.system(f"wget -q --no-cache -O {f} {REPO}/{f}")
```

> **Nota.** Colab usa lo que está publicado en GitHub, no los cambios locales. Mientras la segunda entrega no esté fusionada en `main`, hay que poner `RAMA = "parte2/algoritmos-y-experimentos"`. Si los archivos ya se descargaron en la sesión, hay que reiniciarla para volver a descargarlos.

### 4.4 Parámetros configurables

**Tabla 12. Parámetros principales**

| Parámetro | Valor usado | Dónde y efecto |
|---|---|---|
| `PRESUPUESTO_B` | 12 000 | `busqueda_G01.ipynb`. Máximo de consultas lógicas de la campaña; se pasa a `Registro(presupuesto=...)`. |
| `lote` | 16 | `Oraculo(...)`. Tamaño máximo de lote al generar. |
| `presupuesto` del oráculo | 32 000 000 | `Oraculo(...)`. Tope de lote × largo² por lote (memoria de atención). Bajarlo si la GPU se queda sin memoria. |
| `max_new_tokens` | 384 | `Oraculo(...)`. Tope de tokens generados por respuesta. |
| `cache` | Ruta en Drive | `Oraculo(...)`. Archivo JSON del caché; en Drive sobrevive a desconexiones. |
| `semilla` | 1 | `Registro(...)`. Fija las instancias comparables y el muestreo con τ > 0. |
| `k_por_ranura`, `conservar`, `max_pasadas` | 8, 3, 3 | `busqueda.py`. Opciones por ranura, candidatos tras la poda y tope de pasadas. |
| `RAMA` | `"main"` | `parte2_G01.ipynb`. Rama de GitHub de la que Colab descarga los módulos. |
| `SALIDA` | `"resultados_parte2"` | `experimentos.py`. Carpeta de los CSV y PNG. |

## 5. Arquitectura

### 5.1 Vista de módulos

El sistema se divide en tres capas: los cuadernos orquestan, los módulos propios contienen la lógica y los componentes del curso aportan el modelo y la verificación. Los módulos propios no importan `torch` ni `oraculo`: reciben el oráculo ya construido. Por eso se prueban en cualquier computador con un oráculo simulado que tiene la misma interfaz.

**Tabla 13. Dependencias entre módulos**

| Módulo | Entrega | Importa |
|---|---|---|
| `registro.py` | [E1] | Solo biblioteca estándar. Recibe el oráculo por parámetro. |
| `busqueda.py` | [E1] | `registro` (`RANURAS`, `PresupuestoAgotado`, `config_completa`). |
| `evaluacion.py` | [E1] | Solo biblioteca estándar. |
| `sintetico.py` | [E2] | `registro` (`PresupuestoAgotado`). |
| `algoritmos.py` | [E2] | `registro` (`PresupuestoAgotado`). Trabaja sobre `sintetico.Problema`. |
| `experimentos.py` | [E2] | `algoritmos`, `sintetico`; `matplotlib` solo al graficar. |
| `busqueda_G01.ipynb` | [E1] | `busqueda`, `registro`, `oraculo`, `ayudas`. |
| `evaluacion_G01.ipynb` | [E1] | `evaluacion`, `oraculo`, `ayudas`. |
| `parte2_G01.ipynb` | [E2] | `sintetico`, `algoritmos`, `experimentos`, `pandas`. |

Las dependencias van en un solo sentido (de los cuadernos hacia los módulos y de los módulos hacia `registro`), así que no hay importaciones circulares.

### 5.2 Flujo de datos

**Tabla 14. Flujo de datos de extremo a extremo**

| Etapa | Entrada → proceso → salida |
|---|---|
| Búsqueda [E1] | `datos_visibles.json` → `ayudas.dividir` → `busqueda.py` (vía `Registro` y `Oraculo`) → `entrega.json`, `registro_busqueda.csv`, `cribado.csv`. |
| Evaluación [E1] | `entrega.json` + archivo de prueba → `evaluacion.py` + `Oraculo` → `resultados_evaluacion_G01.json` y `.csv`. |
| Experimentos [E2] | Parámetros de tamaño → `sintetico.generar` → `algoritmos.py` (vía `OraculoSintetico`) → `experimentos.py` → CSV y PNG en `resultados_parte2/`. |

### 5.3 Decisiones de diseño

- **Separación entre decidir y anotar [E1].** `busqueda.py` decide qué evaluar; `registro.py` anota y cobra. Así el algoritmo se puede cambiar sin tocar la evidencia.
- **El presupuesto se comprueba antes de consultar [E1, E2].** `Registro` y `OraculoSintetico` lanzan `PresupuestoAgotado` antes de llamar al oráculo, de modo que nunca se gasta más de B.
- **Misma interfaz para el oráculo real y el simulado.** Las pruebas sustituyen el modelo por un oráculo que cumple el mismo contrato.
- **Conjuntos como máscaras de bits [E2].** Verificar una instancia sintética cuesta O(m) operaciones de bits.
- **Cada algoritmo devuelve sus contadores [E2].** El diccionario `stats` (nodos, operaciones, consultas) permite contrastar lo medido con T(n).
- **Sin modificar el código del curso.** `oraculo.py` y `ayudas.py` se usan tal cual; los ajustes (por ejemplo, `blindar`) se hacen desde fuera.

### 5.4 Estructura del repositorio

```
ADA-2026-2-GP01/
├── busqueda.py                   [E1] algoritmo de búsqueda (fases 0–4)
├── registro.py                   [E1] bitácora, CSV y presupuesto B
├── evaluacion.py                 [E1] entrega, datos de prueba y verificadores
├── sintetico.py                  [E2] modelo sintético, reducción y oráculo simulado
├── algoritmos.py                 [E2] algoritmos 1–4 y variantes
├── experimentos.py               [E2] experimentos E1–E7
├── busqueda_G01.ipynb            [E1] búsqueda (sin salidas)
├── busqueda_G01_resultado.ipynb  [E1] búsqueda ejecutada (evidencia)
├── evaluacion_G01.ipynb          [E1] evaluación sobre datos privados
├── parte2_G01.ipynb              [E2] experimentos (solo CPU)
├── entrega.json                  [E1] configuración entregada
├── registro_busqueda.csv         [E1] las 103 evaluaciones
├── cribado.csv                   [E1] resultado de la fase 1
├── resultados_parte2/            [E2] CSV y PNG de los experimentos
├── oraculo.py, ayudas.py         [Curso] sin modificar
├── datos_visibles.json           [Curso] 450 instancias
├── proyecto_oraculo.ipynb        [Curso] cuaderno original
├── requirements.txt              dependencias de Colab (GPU)
├── requirements-dev.txt          dependencias locales
├── tests/                        pruebas automáticas
└── docs/                         manual, análisis y enunciado
```

## 6. Componentes de la primera entrega [E1]

### 6.1 Búsqueda en cinco fases

Todas las comparaciones usan las mismas 100 instancias de búsqueda con `semilla=1`, para que las precisiones sean comparables. Notación: m = 5 ranuras, k = 8 opciones, c = 3 candidatos por ranura tras la poda, P = 3 pasadas como máximo.

**Tabla 15. Fases del algoritmo de búsqueda**

| Fase | Función | Qué hace | Evaluaciones (≤) |
|---|---|---|---|
| 0 · Base | `cribado` (primera llamada) | Evalúa la configuración vacía `{"temperatura": 0.0}`. | 1 |
| 1 · Cribado | `cribado` | Evalúa cada opción sola. Calcula roturas (instancias que la base acertaba y la opción tumba) y arreglos. | m·k = 40 |
| Poda | `podar` | Conserva las c mejores opciones por ranura (desempate: menos roturas) y documenta los descartes. | 0 |
| 2 · Ascenso | `ascenso(..., candidatos)` | Parte de la mejor opción de cada ranura; prueba los candidatos de cada ranura con las demás fijas y cambia solo si mejora estrictamente. | 1 + P·m·(c−1) = 31 |
| 3 · Verificación | `ascenso(..., todas_las_opciones())` | Repite el ascenso con las 8 opciones. Si converge, el resultado es un óptimo local 1-opt. | P·m·(k−1) = 105 |
| 4 · Temperatura | `probar_temperaturas` | Prueba τ ∈ {0.3, 0.7} con semillas {1, 2, 3}; cambia solo si el promedio supera estrictamente a τ = 0. | 6 |

**Terminación.** En las fases 2 y 3 cada cambio sube estrictamente la precisión, que solo toma n + 1 valores, así que el ascenso no puede ciclar.

**Costo.** Peor caso: n·(1 + 40 + 31 + 105 + 6) ≈ 18 200 consultas, O(n·m·k·P). Observado: 103 evaluaciones = 10 300 consultas, porque el caché evita repetir configuraciones.

### 6.2 Control del presupuesto B

`Registro(..., presupuesto=B)` acumula el costo lógico en `consultas` y, antes de cada evaluación nueva, comprueba `consultas + n ≤ B`. Si no se cumple, lanza `PresupuestoAgotado` sin llamar al oráculo. Una configuración ya evaluada con la misma semilla no se vuelve a cobrar. Cada fase atrapa la excepción y devuelve lo mejor que alcanzó a ver:

- el cribado queda parcial y una ranura sin medir conserva la opción 0;
- el ascenso devuelve su configuración actual con `convergio=False`;
- en la fase de temperatura solo compiten las τ medidas con todas sus semillas.

Con B = 12 000 la campaña reportada (10 300 consultas) no se ve afectada.

### 6.3 Flujo del cuaderno de búsqueda

1. Instalación de dependencias, clon de open-instruct y descarga de los archivos del repositorio; reinicio de sesión.
2. Carga del modelo con `cargar_modelo("qwen17b")`.
3. Construcción de `Oraculo(modelo, busqueda, validacion, cache=<Drive>, lote=16, presupuesto=32_000_000)` y `Registro(oraculo, busqueda, semilla=1, presupuesto=PRESUPUESTO_B)`.
4. Fases 0 a 4, imprimiendo cada evaluación.
5. Tabla del registro, curva de la mejor precisión y escritura de `registro_busqueda.csv` y `cribado.csv`.
6. Fallos de la configuración elegida y prompt completo de una instancia.
7. Validación con `oraculo.validar(config, n=None)` sobre las 87 instancias.
8. Escritura y descarga de `entrega.json` con `entrega(grupo="G01", config, semana=4)`.

### 6.4 Flujo del cuaderno de evaluación

1. **Celda 1:** instala dependencias, clona open-instruct e IFBench, descarga datos de NLTK y reinicia la sesión (solo la primera vez). Siempre descarga de `main` `oraculo.py`, `ayudas.py`, `datos_visibles.json`, `evaluacion.py` y `entrega.json`.
2. **Celda 2:** `cargar_entrega` valida las llaves, los índices (enteros de 0 a 7) y la temperatura.
3. **Celda 3:** busca el archivo de prueba en `/content/` (`datos_privados`, `test_privado` o `datos_prueba`, `.json` o `.jsonl`); si no existe, lo pide con `files.upload()`; si se cancela, usa la partición de validación (modo demostración). Calcula una huella MD5 para usar un caché propio por archivo.
4. **Celda 4:** `revisar_verificadores` diagnostica, sin generar texto, las restricciones sin verificador; se carga el modelo, se construye el oráculo con el registro de IFBench y se aplica `blindar`.
5. **Celda 5:** evalúa con `oraculo.evaluar(config, instancias, semilla=1)`, imprime el resumen y escribe los archivos de salida.
6. **Celda 6:** muestra ejemplos de fallos y descarga los resultados.

## 7. Componentes de la segunda entrega [E2]

### 7.1 Modelo sintético

Para medir los algoritmos con tamaños controlados, el modelo de lenguaje se reemplaza por un oráculo simulado:

- cada opción (s, o) **cubre** un conjunto de familias de reglas y **rompe** otro;
- cada instancia i exige un conjunto de reglas R_i;
- la instancia se acierta con c si ninguna opción elegida rompe una regla de R_i y toda regla de R_i la cubre al menos una opción elegida (todo-o-nada).

Los conjuntos son máscaras de bits. Por defecto `ks = (2, 2, 3, 3, 4)`, de modo que |C| = 144 y k_max = 4; con temperatura se agrega una ranura de 3 niveles y |C| = 432. La temperatura no cubre ni rompe reglas: con τ > 0 una respuesta correcta se estropea con probabilidad `RUIDO[τ]` (0, 0,05 o 0,15), de forma determinista por (configuración, instancia, semilla).

`OraculoSintetico` cobra una consulta por cada (configuración, instancia) evaluada, incluidas las repetidas, y hace cumplir B igual que `Registro`.

### 7.2 Algoritmos implementados

**Tabla 16. Algoritmos de la segunda entrega**

| Algoritmo | Función | Costo (deducido en el informe) | Garantía |
|---|---|---|---|
| Fuerza bruta | `fuerza_bruta` | Θ(\|C\|·n·m) | Óptimo exacto. |
| 1 · Exacto con poda | `backtracking` | Peor caso n(N + \|C\| + 1) = O(\|C\|·n) | Óptimo exacto. |
| 2 · Successive Halving | `successive_halving`, `costo_sh` | \|C\|·n0·log2\|C\| consultas (\|C\| potencia de 2) | Probabilística (con presupuesto fijo). |
| 3 · Descenso por coordenadas | `coordenadas` | ≤ (1 + I·Σk_s)·n0 = O(I·m·k_max·n0) | Óptimo local 1-opt; termina siempre. |
| 4 · Reparto uniforme | `reparto_uniforme` | B = \|C\|·⌊B/\|C\|⌋ | Ninguna. |
| 4 · Reparto adaptativo | `sh_con_presupuesto` | ≤ B | Karnin et al. (2013). |
| Variante 4.5 · UCB1 | `ucb1` | B consultas; cómputo O(B·\|C\|) | Auer et al. (2002). |
| Variante 4.5 · Temperatura | `generar(..., con_temperatura=True)` | \|C\| = 432 | — |

### 7.3 Experimentos

**Tabla 17. Experimentos de validación**

| Id | Función | Qué mide | Salidas |
|---|---|---|---|
| E1 | `exp_exacto_n` | Tiempo y operaciones del exacto y la fuerza bruta con \|C\| = 144 y n de 250 a 8000. | `e1_exacto_n.csv`, `e1_*.png` |
| E2 | `exp_exacto_m` | Nodos y tiempo del backtracking con \|C\| = 3^m (m de 2 a 8), peor caso y aleatorio. | `e2_exacto_m.csv`, `e2_*.png` |
| E3 | `exp_sh` | Consultas y tiempo de Successive Halving con \|C\| = 2^R (R de 4 a 12), independencia de n y casos del enunciado. | `e3_*.csv`, `e3_sh_tiempo.png` |
| E4 | `exp_coordenadas` | Tiempo y consultas contra n0 (25 a 1600) y evaluaciones contra k_max. | `e4_*.csv`, `e4_coordenadas_tiempo.png` |
| E5 | `exp_reparto` | Pérdida frente al óptimo de los tres repartos con el mismo B (30 instancias por B). | `e5_reparto*.csv`, `e5_reparto*.png` |
| E6 | `exp_optimos_locales` | Frecuencia con la que el descenso llega al óptimo global según la interacción entre ranuras. | `e6_*.csv`, `e6_optimos_locales.png` |
| E7 | `exp_temperatura` | Efecto de pasar de \|C\| = 144 a 432 en cada algoritmo. | `e7_temperatura.csv` |
| — | `resumen_ajustes` | Constante ajustada, coeficiente de variación de T/f y pendiente log-log por algoritmo. | `resumen_ajustes.csv` |

**Método de contraste.** Para cada tamaño se calcula f(n) teórica, se ajusta una constante c por mínimos cuadrados (T_med ≈ c·f(n)) y se grafica lo medido junto a c·f(n). Si la teoría es correcta, T_med/f(n) es casi constante y la pendiente log-log de lo medido se parece a la de f.

### 7.4 Cuaderno de la segunda entrega

**Tabla 18. Secciones de parte2_G01.ipynb**

| Sección | Contenido |
|---|---|
| 0 | Configuración: descarga de módulos en Colab (variable `RAMA`) e importaciones. |
| 1 | Modelo sintético: tamaño del espacio y distribución de precisiones de las 144 configuraciones. |
| 2 | Comprobación de la reducción desde Cobertura Máxima con `desde_cobertura`. |
| 3 | Algoritmo 1: experimentos E1 y E2. |
| 4 | Algoritmo 2: experimento E3. |
| 5 | Algoritmo 3: experimentos E4 y E6, y la instancia trampa. |
| 6 | Algoritmo 4: experimento E5. |
| 7 | Variante con temperatura: E7 y E5 con \|C\| = 432. |
| 8 | Resumen de la validación experimental (`resumen_ajustes`). |

### 7.5 Guía de la segunda entrega (2026-B): módulos y formatos nuevos

La guía de requisitos fija para el G1 el espacio real: 5 ranuras × 8 opciones (|C| = 32 768; con temperatura, 98 304), búsqueda con las 100 instancias de `busqueda` y las 87 de validación fuera de la búsqueda. Esta sección documenta solo lo que se agregó para cumplirla; lo anterior no cambia.

**Tabla 18a. Módulos nuevos [E2]**

| Módulo | Contenido | Dependencias |
|---|---|---|
| `espacio_g1.py` | `cargar_particiones`, `tam_espacio`, `a_dict`, `etiqueta`, `oraculo_simulado` (caja con la forma del oráculo real), `caja_simulada`, `OraculoDict` (interfaz de `oraculo.Oraculo` para correr la solución base) y `CajaReal` (adaptador de `oraculo.Oraculo` para Colab con GPU). | Biblioteca estándar |
| `variantes_g1.py` | `EMPAREJAMIENTO`, `costo_eliminacion_sucesiva`, `eliminacion_sucesiva`, `coordenadas`, `recocido_simulado`, `mascaras`, `reparto_uniforme`, `ucb1`, `precision_de`. | Biblioteca estándar |
| `controles_g1.py` | Un comando por caso de control; escribe `evidencia/<caso>.json`. | Biblioteca estándar |
| `mediciones_g1.py` | Tiempo de cada pieza en 5 o más tamaños contra su T(n); escribe `evidencia/mediciones.csv` y `evidencia/med_*.png`. | matplotlib (opcional: sin ella solo escribe el CSV) |
| `segunda_entrega_G01.ipynb` | Notebook ejecutado: espacio, solución base, backtracking, eliminación sucesiva (con y sin temperatura), contraejemplo, recocido contra búsqueda local, UCB1 contra uniforme y mediciones. En Colab descarga los módulos de la rama de la variable `RAMA`. | pandas, matplotlib |
| `tests/test_g1.py` | 25 pruebas: controles 280 376 y 841 428, contraejemplo (A1, B1), cotas de consultas, B respetado, validación fuera de la búsqueda, solución base corriendo. | pytest |

**Tabla 18b. Emparejamiento algoritmo–variante (`variantes_g1.EMPAREJAMIENTO`)**

| Algoritmo | Variante | Función | Costo en consultas |
|---|---|---|---|
| Eliminación sucesiva | Temperatura | `eliminacion_sucesiva` sobre `oraculo_simulado(con_temperatura=True)` | Σ_r \|C_r\|·min(2^r, n), con \|C_{r+1}\| = ⌊\|C_r\|/2⌋ |
| Búsqueda local por coordenadas | Recocido simulado | `coordenadas`, `recocido_simulado` | ≤ (1 + I·Σk_s)·n y ≤ (1 + I)·n |
| Reparto uniforme | UCB1 | `reparto_uniforme`, `ucb1` | ≤ B y exactamente B |

**Parámetros principales.**

- `eliminacion_sucesiva(p, oraculo, n0=1, rng=None, configs=None)`: devuelve `(config, stats)`; `stats["rondas"]` trae por ronda `ronda`, `candidatos`, `n_r`, `consultas`, `acumulado`, `pasan`, `mejor_aciertos` y `corte_aciertos`.
- `recocido_simulado(p, oraculo, inicio=None, iteraciones=400, T0=2.0, alfa=0.99, rng=None, muestra=None)`: devuelve `(config, stats)` con `aceptadas_peores`, `consultas` y la traza por iteración.
- `reparto_uniforme(mask, n, B, rng)` y `ucb1(mask, n, B, rng)`: reciben las máscaras de `mascaras(p)` y devuelven `(índice, stats)`. `ucb1` agrupa los brazos por (éxitos, jalones): cuesta O(K + B·G) en lugar de O(B·K) y elige igual que UCB1.
- `CajaReal(oraculo, instancias, semilla=1, presupuesto=None)`: misma interfaz que `OraculoSintetico` (`evaluar(c, indices)`, `consultar(c, i)`, `consultas`), sobre el oráculo real. Lanza `PresupuestoAgotado` antes de pasar de B.

**Tabla 18c. Casos de control (`python controles_g1.py <caso>`)**

| Caso | Qué comprueba | Resultado con la semilla 2026 |
|---|---|---|
| `base` | La solución base de la 1ª entrega sigue corriendo (`busqueda.py` + `Registro`). | 31/100, óptimo local 1-opt, 8 300 consultas |
| `backtracking` | Referencia exacta. | 31/100, 40 de 37 448 nodos |
| `es` | Eliminación sucesiva, n0 = 1, n = 100. | 280 376 consultas; 30/100 |
| `es-temperatura` | Ídem con 98 304 configuraciones. | 841 428 consultas; 31/100, τ = 0.0 |
| `contraejemplo` | Búsqueda local desde (A1, B1). | Se queda en 1; el recocido llega a 2 |
| `local-vs-recocido` | 30 inicios al azar sobre las 32 768. | Local 29/30 al óptimo; recocido 30/30 |
| `ucb1-vs-uniforme` | B = K, 2K, 4K, 8K, 16K; 100 repeticiones. | UCB1 supera al uniforme desde B = 2K |
| `todos` | Todos los anteriores. | ≈ 6 min (casi todo en `ucb1-vs-uniforme`) |

**Opciones.** Se combinan con cualquier caso:

- `--datos ARCHIVO.json` cambia las instancias con `espacio_g1.usar_datos`. `cargar_particiones` acepta una lista (o un objeto con una lista dentro). Si no hay `split`, toma ≈ 53 % para búsqueda y el resto para validación. Si faltan `ids` o `id`, usa `familia` (o `restriccion`) y la posición. La evidencia va a `evidencia/<ARCHIVO>/`.
- `--rapido` usa 10 repeticiones en `ucb1-vs-uniforme` y 10 inicios en `local-vs-recocido`. Tarda menos de 1 min.
- Cada ejecución escribe `log_<fecha>_<hora>.txt` en la carpeta de evidencia. El archivo tiene la misma salida que la consola, en UTF-8, y sirve también si la salida se redirige en Windows.

**Formato de `evidencia/<caso>.json`.**

```
{
  "caso": "es",
  "semilla": 2026,
  "segundos": 0.203,
  "resultado": {"config": {"rol": 5, "estrategia": 5, "formato": 0, "estilo": 6, "cierre": 3,
                           "temperatura": 0.0},
                "etiqueta": "rol5·estr5·form0·esti6·cier3", "aciertos_busqueda": 30,
                "precision_busqueda": 0.3, "precision_validacion": 0.3563,
                "consultas": 280376, "consultas_formula": 280376, ...},
  "traza": [{"ronda": 0, "candidatos": 32768, "n_r": 1, "consultas": 32768,
             "acumulado": 32768, ...}, ...]
}
```

`resultado` cambia según el caso; `traza` es la lista de rondas (eliminación sucesiva), de evaluaciones (solución base), de iteraciones (recocido), de inicios (`local-vs-recocido`) o de valores de B (`ucb1-vs-uniforme`).

**Formato de `evidencia/mediciones.csv`.** Una fila por (pieza, tamaño): `pieza`, `variable` (|C|, m, I o B), `tamano`, `segundos` (mediana de 3 corridas), `T` (la cantidad que cuenta T(n)), `t_sobre_T`, `c_ajustada` (c de mínimos cuadrados en t ≈ c·T), `prediccion_cT` y, según la pieza, `consultas`, `consultas_formula`, `cota_consultas`, `pasadas`, `G_max`.

**La caja simulada.** `oraculo_simulado(semilla=2026, con_temperatura=False, p_fuera=0.62, ruta=None)` usa las 187 instancias reales (50 familias de restricciones del campo `ids`) y el catálogo 5 × 8 con las opciones `LIMPIA` y `PESADA` del oráculo. Es determinista. Se usa porque las 280 376 consultas de la eliminación sucesiva costarían ≈ 140 h de GPU con el oráculo real; el número de consultas no depende de la caja.

## 8. Referencia de la API

Esta sección documenta las funciones públicas de cada módulo propio y la parte de la interfaz del curso que usa el sistema. Las funciones cuyo nombre empieza con `_` son internas.

### 8.1 registro.py [E1]

**Tabla 19. Constantes, clases y funciones de registro.py**

| Elemento | Descripción |
|---|---|
| `RANURAS` | `["rol", "estrategia", "formato", "estilo", "cierre"]`, orden fijo de las ranuras. |
| `config_completa(parcial, temperatura=0.0)` | Devuelve un `dict` con las ranuras presentes (como `int`) en orden fijo y la `temperatura` (como `float`). |
| `PresupuestoAgotado` | Excepción. Se lanza antes de consultar cuando la evaluación pasaría de B. |
| `Registro(oraculo, instancias, semilla=1, verbose=True, presupuesto=None)` | Envuelve al oráculo. `presupuesto` es B (`None` = sin tope); lanza `ValueError` si es negativo. |
| `Registro.evaluar(config, fase, nota="", semilla=None)` | Evalúa (o devuelve de memoria) y anota una fila. Devuelve el `Resultado` del oráculo con `fallidas` (id → familia) y `aciertos` (conjunto de ids). Puede lanzar `PresupuestoAgotado`. |
| `Registro.resultado(config, semilla=None)` | `Resultado` ya calculado de esa configuración. |
| `Registro.historial` | Lista de precisiones en orden de evaluación. |
| `Registro.consultas` | Costo lógico acumulado (instancias consultadas). |
| `Registro.restante` | Consultas que quedan antes de B (`None` sin tope). |
| `Registro.generaciones` | Consultas que se generaron de verdad (no salieron del caché). |
| `Registro.agotado` | `True` si alguna evaluación fue rechazada por B. |
| `Registro.mejor(fases=None)` | `(precision, config)` de la mejor fila, opcionalmente filtrando por fases. |
| `Registro.a_csv(ruta)` | Escribe la tabla de evaluaciones y devuelve la ruta. |

### 8.2 busqueda.py [E1]

**Tabla 20. Funciones de busqueda.py**

| Función | Descripción y retorno |
|---|---|
| `cribado(reg, k_por_ranura=8, temperatura=0.0)` | Fases 0 y 1. Devuelve `(resultado_base, tabla)`; la tabla tiene una fila por (ranura, opción) con `precision`, `delta`, `roturas`, `arreglos`, `familias_rotas`, `ids_rotas`. Costo: 1 + m·k evaluaciones. |
| `podar(tabla, conservar=3)` | Devuelve `(candidatos, descartes)`: `candidatos` es ranura → lista de opciones; `descartes` explica cada opción eliminada. Nunca deja una ranura vacía. |
| `inicio_desde_cribado(tabla, temperatura=0.0)` | Configuración inicial: la mejor opción de cada ranura sola. |
| `ascenso(reg, inicio, candidatos, fase="2-ascenso", max_pasadas=3)` | Fases 2 y 3. Devuelve `(config, precision, pasadas, convergio)`. Con B agotado devuelve lo mejor visto y `convergio=False`. |
| `todas_las_opciones(k_por_ranura=8)` | `{ranura: [0, …, k−1]}` para la fase 3. |
| `probar_temperaturas(reg, config, temperaturas=(0.3, 0.7), semillas=(1, 2, 3))` | Fase 4. Devuelve `(config_elegida, resumen)` con media y desviación por τ. |
| `busqueda_aleatoria(reg, configs, evaluaciones, semilla_rng=0)` | Comparación opcional: evalúa configuraciones al azar. Devuelve `(precision, config)`. |

### 8.3 evaluacion.py [E1]

**Tabla 21. Funciones de evaluacion.py**

| Función | Descripción y retorno |
|---|---|
| `validar_config(config, k=8)` | Comprueba llaves, índices enteros en [0, k−1] y temperatura en {0.0, 0.3, 0.7}. Lanza `ValueError` con un mensaje claro. |
| `cargar_entrega(ruta="entrega.json")` | Devuelve `(grupo, semana, config)` validados, con la config en orden fijo. |
| `normalizar(x, posicion)` | Lleva una instancia (formato del curso o IFEval/IFBench) al formato del oráculo y quita los `None` de los `kwargs`. |
| `leer_instancias(ruta)` | Lee JSON o JSONL. Devuelve `(instancias, aviso)`; omite `descartada`, prioriza `test`/`prueba` y renombra ids repetidos. |
| `revisar_verificadores(instancias, registros)` | Sin generar texto, devuelve `(validas, problemas)`; cada problema es `(id, familia, motivo)`. |
| `verificar(instancia, respuesta, clase_de)` | Calificación todo-o-nada robusta: respuesta vacía o excepción del verificador = fallo. Devuelve `(acierto, familia_violada)`. |
| `blindar(oraculo)` | Sustituye `oraculo._verificar` por `verificar`. Devuelve el mismo oráculo. |
| `resumen(resultado, instancias, top=10)` | `dict` con `precision`, `aciertos`, `n`, `familias_que_mas_fallan` y `por_instancia`. |

### 8.4 sintetico.py [E2]

**Tabla 22. Constantes, clases y funciones de sintetico.py**

| Elemento | Descripción |
|---|---|
| `TEMPERATURAS`, `RUIDO` | `(0.0, 0.3, 0.7)` y la probabilidad de estropear una respuesta por nivel, `(0.0, 0.05, 0.15)`. |
| `Problema(ks, cubre, rompe, reglas, temperatura=False, semilla_ruido=0, dist={})` | Catálogo e instancias. `cubre[s][o]`, `rompe[s][o]` y `reglas[i]` son máscaras de bits. |
| `Problema.m`, `.n`, `.tam_C` | Número de ranuras, de instancias y \|C\| = Π k_s. |
| `Problema.configuraciones()` | Iterador de las \|C\| configuraciones (tuplas) en orden lexicográfico. |
| `Problema.exito(c, i)` | 1 si c acierta la instancia i, 0 si no. O(m). |
| `Problema.aciertos(c, indices=None)`, `.precision(c, indices=None)` | Aciertos y precisión sobre todas o algunas instancias. |
| `Problema.con_instancias(n, semilla)` | Mismo catálogo con n instancias nuevas de la misma distribución (conjunto de prueba). |
| `generar(n, ks=(2,2,3,3,4), familias=12, p_cubre=0.15, p_rompe=0.08, reglas_min=1, reglas_max=3, con_temperatura=False, semilla=0)` | Instancia aleatoria con familias de frecuencia tipo Zipf. |
| `desde_cobertura(universo, subconjuntos, k)` | La reducción: construye la instancia de configuración de prompts a partir de Cobertura Máxima. O(k·q·\|U\|). |
| `peor_caso_poda(n, ks)` | Instancia en la que la poda no actúa antes de la última ranura. |
| `trampa_optimo_local(g, h)` | Dos ranuras que interactúan: el descenso se queda en h aciertos aunque el óptimo es g. |
| `OraculoSintetico(problema, presupuesto=None)` | Oráculo simulado con `consultas` y `restante`. |
| `OraculoSintetico.consultar(c, i)` | Una consulta. Lanza `PresupuestoAgotado` si pasaría de B. |
| `OraculoSintetico.evaluar(c, indices)` | Aciertos de c en esas instancias; cobra `len(indices)` consultas. |

### 8.5 algoritmos.py [E2]

Todas las funciones reciben un `sintetico.Problema` y, salvo las exactas, un `OraculoSintetico` al que cobran las consultas. El parámetro `rng` (un `random.Random`) hace reproducibles las elecciones al azar.

**Tabla 23. Funciones de algoritmos.py**

| Función | Descripción y retorno |
|---|---|
| `fuerza_bruta(p)` | Recorre las \|C\| configuraciones. Devuelve `(config, aciertos, stats)` con `operaciones` y `hojas`. |
| `nodos_peor_caso(ks)` | N = Σ_d Π_{s≤d} k_s, nodos del árbol sin la raíz. |
| `backtracking(p, oraculo=None, ordenar_hijos=True, incumbente=None)` | Exacto con poda por cota superior. Devuelve `(config, aciertos, stats)` con `nodos`, `podados`, `hojas`, `operaciones` y `nodos_peor_caso`. Si se pasa `oraculo`, le cobra las verificaciones de las hojas. |
| `costo_sh(tam_C, n0, n=None)` | Consultas exactas de Successive Halving (con techo por ronda y tope n opcional). |
| `successive_halving(p, oraculo, n0=2, configs=None, rng=None)` | Devuelve `(config, stats)` con el detalle de cada ronda y el total de `consultas`. |
| `coordenadas(p, oraculo, n0, inicio=None, max_iter=3, rng=None, muestra=None)` | Devuelve `(config, stats)` con `evaluaciones`, `evaluaciones_nuevas`, `pasadas`, `convergio`, `aciertos_muestra` y `n0`. |
| `reparto_uniforme(p, oraculo, B, configs=None, rng=None)` | ⌊B/\|C\|⌋ preguntas por configuración. Lanza `ValueError` si B < \|C\|. Devuelve `(config, stats)`. |
| `sh_con_presupuesto(p, oraculo, B, configs=None, rng=None)` | Reparto adaptativo (SH con presupuesto fijo). Nunca pasa de B. Devuelve `(config, stats)`. |
| `ucb1(p, oraculo, B, configs=None, rng=None)` | Bandidos UCB1; recomienda el brazo más jalado. Lanza `ValueError` si B < \|C\|. |

### 8.6 experimentos.py [E2]

**Tabla 24. Funciones de experimentos.py**

| Función | Descripción y retorno |
|---|---|
| `cronometrar(fn, repeticiones=3)` | `(mediana_en_segundos, ultimo_resultado)`. |
| `ajustar(medidos, teoricos)` | Constante c de mínimos cuadrados: Σ t·f / Σ f². |
| `pendiente_loglog(xs, ys)` | Pendiente de la recta de mínimos cuadrados en escala log-log. |
| `guardar_csv(nombre, filas)` | Escribe `resultados_parte2/<nombre>` y devuelve la ruta. |
| `grafica_vs_teoria(nombre, xs, medidos, teoricos, titulo, xlab, ylab, etiqueta_f, logx=False, logy=False)` | Gráfica de lo medido contra c·f(n). Devuelve c. |
| `exp_exacto_n`, `exp_exacto_m`, `exp_sh`, `exp_coordenadas`, `exp_reparto`, `exp_optimos_locales`, `exp_temperatura` | Experimentos E1–E7 (sección 7.3). Devuelven las filas escritas en CSV. |
| `resumen_ajustes(r)` | Tabla de ajuste por algoritmo a partir de los resultados de E1–E4. |
| `correr_todo(rapido=False)` | Ejecuta todos los experimentos y el resumen. Devuelve un `dict` con los resultados. |

### 8.7 Interfaz del curso usada por el sistema [Curso]

**Tabla 25. Elementos de oraculo.py y ayudas.py**

| Elemento | Descripción |
|---|---|
| `Oraculo(modelo, datos, validacion=None, cache="cache_oraculo.json", max_new_tokens=384, lote=8, registros=None, presupuesto=8_000_000)` | Caja negra que arma el prompt, genera, verifica y cachea. |
| `Oraculo.evaluar(config, instancias=None, semilla=1)` | Devuelve `Resultado(precision, trazas, n)`; `trazas` solo trae los fallos (`id`, `violo`, `salida`). |
| `Oraculo.validar(config, n=None, semilla=1, top=8)` | Evalúa en la partición de validación con muestra fija e imprime las familias que más fallan. |
| `Oraculo.cache` | `dict` clave → `[acierto, familia_violada, salida]`, persistido en JSON. |
| `CATALOGO`, `espacio(temperaturas=(0.0,))`, `armar(config, instancia)` | Textos de cada opción, lista de configuraciones y prompt armado. |
| `cargar_modelo(modelo="qwen17b")` | Carga el modelo en GPU y devuelve un `Modelo` (red, tokenizador, nombre). |
| `cargar_datos(ruta)`, `dividir(datos)` | Leen `datos_visibles.json` y devuelven `(busqueda, validacion)`. |
| `ver_prompt`, `curva`, `entrega` | Prompt sin generar, curva de la mejor precisión y escritura de `entrega.json`. |

## 9. Estructuras de datos

**Tabla 26. Estructuras de datos principales**

| Estructura | Tipo | Contenido |
|---|---|---|
| Configuración real [E1] | `dict` | `{"rol": int, "estrategia": int, "formato": int, "estilo": int, "cierre": int, "temperatura": float}`. En el cribado es parcial. |
| Configuración sintética [E2] | `tuple` | Un índice por ranura, `(c_0, …, c_{m−1})`; con temperatura, el último es el nivel. |
| Resultado del oráculo [Curso] | `Resultado` | `precision`, `trazas`, `n`; `Registro` le agrega `fallidas` y `aciertos`. |
| Caché del oráculo [Curso] | `dict` → JSON | Clave `"<modelo>\|<md5(config)[:8]>\|<id>\|<semilla>"`. |
| Memoria del registro [E1] | `dict` | Clave `json(config)\|semilla` → `Resultado`; evita cobrar dos veces. |
| Filas del registro [E1] | `list[dict]` | `n, fase, config, semilla, precision, aciertos, fallos, consultas, generaciones, segundos, familias, nota`. |
| Tabla del cribado [E1] | `list[dict]` | Una fila por (ranura, opción) con precisión, delta, roturas y arreglos. |
| Máscaras del problema [E2] | `int` | Bit f encendido = familia f incluida (`cubre`, `rompe`, `reglas`). |
| Instancias vivas [E2] | `list[int]` | Índices de instancias que aún pueden acertarse en un nodo del backtracking. |
| `stats` [E2] | `dict` | Contadores de cada algoritmo (nodos, operaciones, consultas, rondas, pasadas). |

## 10. Formatos de archivos

### 10.1 datos_visibles.json [Curso]

Lista de 450 instancias. `split` vale `busqueda` (100), `validacion` (87) o `descartada` (263). `restriccion` trae las restricciones separadas por tabuladores; es el texto que `cierre 3` repite al final del prompt.

```
{
  "id": 309,
  "prompt": "… In your response, the letter o should appear less than 9 times. …",
  "restriccion": "In your response, the letter o should …\tFinish your response with …",
  "ids": ["letters:letter_counting2", "startend:end_checker", "detectable_format:title"],
  "kwargs": [{"letter": "o", "let_frequency": 9, "let_relation": "less than"},
             {"end_phrase": "Is there anything else I can help with?"}, {}],
  "split": "busqueda"
}
```

### 10.2 entrega.json [E1]

```
{
 "grupo": "G01",
 "config": {"rol": 6, "estrategia": 6, "formato": 0, "estilo": 7, "cierre": 3, "temperatura": 0.0},
 "semana": 4
}
```

### 10.3 Archivo de prueba del cuaderno de evaluación [E1]

Se acepta JSON (una lista, o un objeto con la lista en `instancias`, `datos`, `data` o `test`) o JSONL (un objeto por línea).

**Tabla 27. Esquemas de instancia aceptados**

| Esquema | Campos |
|---|---|
| Del curso | `prompt`, `ids`, `kwargs`, `id` (opcionales: `restriccion`, `split`) |
| IFEval / IFBench | `prompt`, `instruction_id_list`, `kwargs`, `key` |

### 10.4 registro_busqueda.csv y cribado.csv [E1]

**Tabla 28. Columnas de registro_busqueda.csv**

| Columna | Significado |
|---|---|
| `n` | Número de la evaluación. |
| `fase` | `0-base`, `1-cribado`, `2-ascenso`, `3-verificacion` o `4-temperatura`. |
| `rol` … `cierre`, `temperatura` | Configuración evaluada (vacío = ranura ausente). |
| `semilla` | Semilla del muestreo (solo importa con τ > 0). |
| `precision`, `aciertos`, `fallos` | Resultado sobre las 100 instancias. |
| `consultas` | Costo lógico (100 por evaluación). |
| `generaciones`, `segundos` | Generaciones nuevas y tiempo en la última sesión (0 si salió del caché). |
| `familias_mas_violadas` | Las 3 familias que más tumbaron instancias. |
| `nota` | Pasada y ranura (fases 2 y 3) o semilla (fase 4). |

`cribado.csv` tiene una fila por (ranura, opción) con `precision`, `delta`, `roturas` y `arreglos`.

### 10.5 Salidas del cuaderno de evaluación [E1]

- `resultados_evaluacion_G01.json`: grupo, semana, configuración, modo (`prueba` o `demostracion`), archivo y huella, modelo, semilla, `precision` sobre todas las instancias, `aciertos`, `n`, `n_con_verificador`, `sin_verificador_contadas_como_fallo`, `familias_que_mas_fallan` y `segundos`.
- `resultados_evaluacion_G01.csv`: una fila por instancia con `id`, `restricciones`, `acierto`, `violo` y `salida_inicio` (primeros 200 caracteres de la respuesta fallida).

No se filtra ninguna instancia: una restricción sin verificador, o cuyo verificador falla, cuenta como no cumplida. El denominador es siempre el archivo completo.

### 10.6 Salidas de la segunda entrega [E2]

**Tabla 29. Archivos de resultados_parte2/**

| Archivo | Contenido |
|---|---|
| `e1_exacto_n.csv` | Por n: tiempos y operaciones de fuerza bruta y backtracking, nodos medidos y teóricos. |
| `e2_exacto_m.csv` | Por m: nodos del peor caso y de instancias aleatorias, fracción del árbol recorrida y tiempos. |
| `e3_sh_C.csv`, `e3_sh_independencia_n.csv`, `e3_sh_casos_enunciado.csv` | Consultas medidas contra la fórmula. |
| `e4_coordenadas_n0.csv`, `e4_coordenadas_k.csv` | Tiempo, consultas y evaluaciones contra n0 y k_max, con su cota. |
| `e5_reparto.csv`, `e5_reparto_temperatura.csv` | Una fila por (instancia, B, esquema): precisión de prueba, óptimo, pérdida y si eligió la óptima. |
| `e6_optimos_locales.csv`, `e6_optimos_locales_resumen.csv` | Óptimo global alcanzado con 1 y 5 arranques según `p_rompe`. |
| `e7_temperatura.csv` | Costos con \|C\| = 144 y 432. |
| `resumen_ajustes.csv` | Constante ajustada, cv de T/f y pendientes log-log. |
| `*.png` | Gráficas de lo medido contra la teoría. |

## 11. Procedimientos de operación

### 11.1 Reproducir la búsqueda [E1]

1. Abrir `busqueda_G01.ipynb` en Colab desde el enlace del README.
2. Entorno de ejecución ▸ Cambiar tipo de entorno de ejecución ▸ T4 GPU.
3. Ejecutar solo la celda 1, esperar el mensaje `LISTO` y reiniciar la sesión.
4. Seleccionar la celda 2 y usar Entorno de ejecución ▸ Ejecutar las celdas posteriores. Autorizar Google Drive.
5. Al final se descargan `entrega.json`, `registro_busqueda.csv` y `cribado.csv`.

Cada evaluación imprime una línea con el número, la fase, la configuración, la precisión, las generaciones nuevas (0 = caché), el tiempo y la nota:

```
[ 69] 3-verificacion rol=6 est=6 for=0 est=7 cie=3 T=0.0 precisión  21.0%   gen nuevas    0      0.0s  pasada 1, estrategia
```

Desde cero la búsqueda tarda unas 5–6 horas de GPU. Si Colab se desconecta, se repiten los pasos 3 y 4: lo ya generado sale del caché de Drive en segundos.

### 11.2 Evaluar entrega.json sobre datos privados [E1]

1. Abrir `evaluacion_G01.ipynb` en Colab con T4 GPU.
2. Ejecutar todo. La sesión se reinicia sola tras la instalación.
3. Ejecutar todo otra vez.
4. Subir el archivo de prueba cuando se pida, o dejarlo antes en `/content/datos_privados.json` (o `.jsonl`).
5. Leer el resultado en la celda 5.

Si se cancela la subida, se evalúan las 87 instancias de validación (modo demostración); el resultado debe coincidir con 18,4 % o quedar muy cerca.

### 11.3 Ejecutar la segunda entrega [E2]

**Desde la línea de comandos (local):**

```
python experimentos.py           # todos los experimentos
python experimentos.py rapido    # versión corta, unos segundos
```

**Desde el cuaderno:** abrir `parte2_G01.ipynb` (local o Colab, sin GPU) y ejecutar todo. En Colab, revisar antes la variable `RAMA` (sección 4.3).

**Desde Python:**

```
import sintetico as S, algoritmos as A
p = S.generar(150, semilla=1)                     # |C| = 144
c, aciertos, st = A.backtracking(p)               # óptimo exacto
o = S.OraculoSintetico(p, presupuesto=4 * p.tam_C)
c_sh, st_sh = A.sh_con_presupuesto(p, o, B=4 * p.tam_C)
print(c, aciertos, st["nodos"], o.consultas)
```

### 11.4 Ejecutar las pruebas

```
python -m pytest -q tests/                  # todas (77)
python -m pytest -q tests/test_parte2.py    # solo la segunda entrega (50)
```

## 12. Pruebas y validación

### 12.1 Pruebas de la primera entrega [E1]

Usan un oráculo simulado que sigue el modelo de compatibilidad del informe. Resultado esperado: 27 pruebas aprobadas.

**Tabla 30. Pruebas de test_busqueda.py y test_evaluacion.py**

| Prueba | Qué verifica |
|---|---|
| `test_registro_cuenta_generaciones_y_no_duplica` | El costo se cuenta bien y una consulta repetida no se cobra dos veces. |
| `test_cribado_cuesta_1_mas_m_por_k` | El cribado hace exactamente 41 evaluaciones. |
| `test_poda_nunca_vacia_una_ranura` | Quedan 3 candidatos por ranura y 25 descartes. |
| `test_resultado_es_optimo_local_1opt` | Ningún cambio de una sola ranura supera el resultado. |
| `test_encuentra_el_optimo_global_en_modelo_separable` | Sin interacciones, coincide con la fuerza bruta sobre 32 768 configuraciones. |
| `test_config_final_tiene_formato_de_entrega` | La salida respeta el formato de entrega. |
| `test_csv_se_escribe` | Una fila por evaluación en el CSV. |
| `test_cargar_entrega_valida`, `test_config_invalida` (5 casos), `test_config_sin_ranura` | Validación de `entrega.json`. |
| `test_entrega_del_repositorio_es_valida` | El `entrega.json` del repositorio es válido. |
| `test_formato_del_curso_filtra_descartadas`, `test_formato_ifbench_jsonl_quita_none`, `test_ids_repetidos_se_renombran`, `test_split_test_tiene_prioridad`, `test_datos_visibles_del_repo_se_leen` | Lectura y normalización de datos. |
| `test_revisar_verificadores_detecta_familia_desconocida` | Familias sin verificador y parámetros inválidos. |
| `test_verificar_todo_o_nada_y_robusto` | Calificación todo-o-nada y respuestas vacías. |
| `test_resumen` | Conteos y tabla por instancia. |
| `test_familia_sin_verificador_cuenta_como_fallo_y_no_se_filtra` | El denominador es el archivo completo. |
| `test_registro_corta_al_llegar_a_B_sin_consultar_al_oraculo` | Al llegar a B no se genera nada. |
| `test_pipeline_respeta_B_y_devuelve_config_valida` | Todo el método gasta ≤ B y devuelve una configuración válida. |
| `test_sin_presupuesto_no_hay_tope` | `presupuesto=None` no limita. |

### 12.2 Pruebas de la segunda entrega [E2]

Resultado esperado: 50 pruebas aprobadas (varias están parametrizadas).

**Tabla 31. Pruebas de test_parte2.py**

| Prueba | Qué verifica |
|---|---|
| `test_tamano_del_espacio_como_en_el_enunciado` | \|C\| = 144 y 432 con temperatura. |
| `test_mismas_instancias_con_misma_semilla_y_otra_muestra_misma_distribucion` | Reproducibilidad del generador. |
| `test_oraculo_cobra_y_respeta_B` | El oráculo simulado cobra cada consulta y corta en B. |
| `test_backtracking_igual_a_fuerza_bruta` (8 semillas) | El exacto con poda devuelve el óptimo. |
| `test_nodos_peor_caso_formula_cerrada` | N coincide con (k^{m+1} − k)/(k − 1). |
| `test_peor_caso_no_poda_ningun_nodo_interno` | En el peor caso se generan exactamente N nodos. |
| `test_reduccion_desde_cobertura_maxima_preserva_el_optimo` (10 semillas) | El óptimo de la reducción es el de Cobertura Máxima. |
| `test_coordenadas_es_media_aproximacion_en_cobertura` (15 semillas) | En la imagen de la reducción el descenso logra al menos 1/2 del óptimo (Fisher et al., 1978). |
| `test_costo_sh_potencia_de_dos_es_C_n0_log2C`, `test_sh_gasta_exactamente_lo_que_dice_la_formula`, `test_sh_no_depende_de_n`, `test_costo_sh_144_con_tope_y_sin_tope` | Costo exacto de Successive Halving. |
| `test_coordenadas_respeta_la_cota_de_costo`, `test_coordenadas_es_optimo_local_en_la_muestra`, `test_trampa_atrapa_al_descenso_por_coordenadas` | Cota (16), óptimo local 1-opt y la instancia trampa. |
| `test_ningun_reparto_pasa_de_B` (3 esquemas) | Ningún reparto gasta más de B. |
| `test_con_mucho_presupuesto_los_tres_encuentran_una_config_buena` | Con B grande los tres repartos eligen bien. |
| `test_uniforme_rechaza_B_menor_que_C` | `ValueError` si B < \|C\|. |

### 12.3 Validación experimental [E2]

**Tabla 32. Resumen de ajustes (resumen_ajustes.csv)**

| Algoritmo | Crece | Tamaños | Pendiente log-log medida | Pendiente teórica |
|---|---|---|---|---|
| Fuerza bruta | n (250–8000) | 6 | 0,98 | 1,00 |
| Backtracking, peor caso | n (250–8000) | 6 | 0,99 | 1,00 |
| Backtracking, peor caso | \|C\| = 3^m (9–6561) | 7 | 0,96 | 1,01 |
| Successive Halving | \|C\| = 2^R (16–4096) | 9 | 1,21 | 1,19 |
| Descenso por coordenadas | n0 (25–1600) | 7 | 0,90 | 1,00 |

Además: las consultas de Successive Halving coinciden exactamente con la fórmula en todos los casos; el descenso por coordenadas nunca supera su cota; y en E6 llega al óptimo global en el 77 % de las instancias sin interacción entre ranuras y en el 45 % con la interacción más alta (84–97 % con 5 arranques).

## 13. Solución de problemas

**Tabla 33. Problemas frecuentes**

| Síntoma | Causa | Solución |
|---|---|---|
| `RuntimeError: No hay GPU` al cargar el modelo | El entorno de Colab no tiene GPU. | Entorno de ejecución ▸ Cambiar tipo ▸ T4 GPU, reiniciar y ejecutar desde la celda 1. |
| `ModuleNotFoundError: algoritmos` en Colab (segunda entrega) | `RAMA = "main"` y la segunda entrega aún no está fusionada; la descarga falla. | Poner `RAMA = "parte2/algoritmos-y-experimentos"` o fusionar la rama en `main`; reiniciar la sesión. |
| Colab usa una versión vieja de los módulos | Los `.py` ya estaban descargados en la sesión. | Reiniciar la sesión (o borrar los `.py` de `/content`) y ejecutar de nuevo. |
| Errores de importación tras instalar en Colab | La sesión no se reinició después de la instalación. | Entorno de ejecución ▸ Reiniciar sesión y continuar desde la celda 2. |
| La GPU se queda sin memoria | Lotes con prompts largos. | Bajar `lote` o el `presupuesto` del oráculo. |
| La sesión se desconecta o se agota la cuota de GPU | Límites de Colab gratuito. | Volver a ejecutar: el caché en Drive conserva lo generado. |
| `PresupuestoAgotado` | La siguiente evaluación pasaría de B. | Comportamiento esperado: cada fase devuelve lo mejor visto. Subir B si se necesita más búsqueda. |
| `ValueError: B=… < \|C\|=…` | `reparto_uniforme` o `ucb1` con B menor que \|C\|. | Usar B ≥ \|C\|. |
| `No module named pytest` | Faltan las dependencias de desarrollo. | `pip install -r requirements-dev.txt`. |
| La evaluación se detiene por un verificador | Respuesta vacía en ciertas familias (`IndexError`). | El cuaderno de evaluación usa `blindar`; en código propio, aplicar `evaluacion.blindar(oraculo)`. |
| El modo demostración difiere en alguna instancia de 18,4 % | Generación por lotes en fp16. | Diferencia esperada y pequeña. |
| En la salida de la búsqueda aparecen dos `est=` | `estrategia` y `estilo` comparten abreviatura. | El primero es estrategia y el segundo estilo; los CSV no se ven afectados. |

## 14. Limitaciones y supuestos

### 14.1 Supuestos

- El modelo, el catálogo y los verificadores son fijos. Con τ = 0 la generación es determinista y el caché es exacto.
- Las 100 instancias de búsqueda representan la distribución de las de validación.
- En la segunda entrega, el modelo sintético conserva lo esencial del problema real (opciones que cubren y rompen reglas, calificación todo-o-nada) y cuenta las consultas igual que el oráculo real.

### 14.2 Limitaciones

- **Óptimo local [E1].** La búsqueda garantiza un óptimo local 1-opt, no el global.
- **Ruido de muestreo [E1].** Con 100 instancias, el error estándar de una precisión cercana al 20 % es de unos ±4 puntos.
- **Recordatorio ausente [E1].** Si el archivo de prueba no trae `restriccion`, `cierre 3` no agrega texto y su ventaja puede desaparecer.
- **Caché por id [Curso].** El caché del oráculo identifica las instancias por `id`; el cuaderno de evaluación usa un caché por archivo para no mezclar datos.
- **Validación sobre el oráculo simulado [E2].** Los algoritmos de la segunda entrega se midieron con instancias sintéticas, como pide el enunciado. Aplicar Successive Halving al sistema real (|C| = 32 768, n0 = 2) costaría ≈ 983 000 consultas, inviable con la GPU disponible.
- **Tiempos dependientes de la máquina [E2].** Los segundos medidos cambian entre equipos; lo que se compara es la forma del crecimiento.

## 15. Mantenimiento y extensión

### 15.1 Agregar un algoritmo [E2]

1. Implementarlo en `algoritmos.py` con la firma `f(p, oraculo, ..., rng=None)` y devolver `(config, stats)`.
2. Cobrar toda consulta a través de `oraculo.evaluar` o `oraculo.consultar`, para que se respete B.
3. Añadir pruebas en `tests/test_parte2.py`: que no pase de B y que coincida con el exacto en instancias pequeñas.
4. Si debe compararse en el reparto, agregarlo a `experimentos.ESQUEMAS`.

### 15.2 Agregar un experimento [E2]

1. Escribir una función `exp_*` en `experimentos.py` que devuelva filas y use `guardar_csv` y `grafica_vs_teoria`.
2. Llamarla desde `correr_todo` y, si corresponde, desde `parte2_G01.ipynb`.

### 15.3 Cambiar el espacio de búsqueda

- Real [E1]: el catálogo vive en `oraculo.py` (código del curso); `k_por_ranura` en `busqueda.py` debe coincidir con el número de opciones.
- Sintético [E2]: el parámetro `ks` de `sintetico.generar` define las ranuras y sus opciones.

### 15.4 Buenas prácticas

- Ejecutar `python -m pytest -q tests/` antes de cada commit.
- No modificar `oraculo.py`, `ayudas.py` ni `datos_visibles.json`.
- Mantener los módulos propios sin dependencias de GPU, para que se puedan probar en cualquier equipo.
- Trabajar en una rama y fusionar a `main` por pull request.

### 15.5 Trabajo futuro

- Variante de recocido simulado o algoritmo genético (opcional en el enunciado; se implementaron la temperatura y UCB1).
- Comparación con búsqueda aleatoria sobre el oráculo real (`busqueda_aleatoria` ya está implementada).
- Aplicar Successive Halving y el reparto adaptativo al oráculo real si se dispone de más horas de GPU.

## 16. Glosario

**Tabla 34. Términos del proyecto**

| Término | Definición |
|---|---|
| Ranura | Posición del prompt que recibe un texto instruccional: rol, estrategia, formato, estilo o cierre. |
| Opción | Uno de los textos posibles de una ranura (índices 0 a 7). |
| Configuración | Elección de una opción por ranura más una temperatura. |
| Instancia | Petición con sus restricciones verificables. |
| Familia de restricción | Tipo de regla verificable, por ejemplo `detectable_format:title`. |
| Todo-o-nada | Una instancia solo cuenta como acierto si cumple todas sus restricciones. |
| Oráculo | Componente que, dada una configuración y unas instancias, devuelve la precisión y los fallos. |
| Consulta | Generar y verificar una respuesta para una (configuración, instancia). |
| Presupuesto B | Máximo de consultas permitidas. |
| Caché | Respuestas ya generadas que se reutilizan sin costo de GPU. |
| Cribado | Fase que evalúa cada opción sola para medir su efecto. |
| Óptimo local 1-opt | Configuración que ninguna otra que cambie una sola ranura mejora. |
| Poda por cota superior | Descartar una rama cuando su mejor resultado posible no supera la mejor solución hallada. |
| Successive Halving | Método por rondas que descarta la mitad peor y duplica las instancias de las sobrevivientes. |
| UCB1 | Estrategia de bandidos que reparte consultas según la media más un intervalo de confianza. |
| Pérdida (regret) | Diferencia de precisión entre el óptimo y la configuración elegida. |
| Instancia sintética | Problema generado con `sintetico.generar` para medir los algoritmos sin GPU. |

## 17. Referencias

Agrawal, L. A., Tan, S., Soylu, D., Ziems, N., Khare, R., Opsahl-Ong, K., Singhvi, A., Shandilya, H., Ryan, M. J., Jiang, M., Potts, C., Sen, K., Dimakis, A. G., Stoica, I., Klein, D., Zaharia, M., & Khattab, O. (2025). GEPA: Reflective prompt evolution can outperform reinforcement learning (arXiv:2507.19457). https://arxiv.org/abs/2507.19457

Auer, P., Cesa-Bianchi, N., & Fischer, P. (2002). Finite-time analysis of the multiarmed bandit problem. Machine Learning, 47(2–3), 235–256.

DanielMelo404. (2026). Proyecto-Oraculo-AyD [Repositorio de software]. GitHub. https://github.com/DanielMelo404/Proyecto-Oraculo-AyD

Fisher, M. L., Nemhauser, G. L., & Wolsey, L. A. (1978). An analysis of approximations for maximizing submodular set functions—II. Mathematical Programming Study, 8, 73–87.

Karnin, Z., Koren, T., & Somekh, O. (2013). Almost optimal exploration in multi-armed bandits. Proceedings of the 30th International Conference on Machine Learning, 1238–1246.

Pyatkin, V., Malik, S., Graf, V., Ivison, H., Huang, S., Dasigi, P., Lambert, N., & Hajishirzi, H. (2025). Generalizing verifiable instruction following (arXiv:2507.02833). https://arxiv.org/abs/2507.02833

Qwen Team. (2025). Qwen3 technical report (arXiv:2505.09388). https://arxiv.org/abs/2505.09388
