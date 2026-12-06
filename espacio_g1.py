"""
espacio_g1.py — El espacio del G1 en la segunda entrega · Grupo G01
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

La guía de la segunda entrega fija el espacio del G1:

    5 ranuras × 8 opciones, temperatura 0.0   →  |C| = 8^5 = 32 768
    con temperatura 0.0, 0.3 y 0.7            →  |C| = 3 · 32 768 = 98 304
    búsqueda: las 100 instancias con split = "busqueda" de datos_visibles.json
    validación: las 87 con split = "validacion" (NO se usan para buscar)

Este módulo arma ese espacio con dos cajas intercambiables:

- `oraculo_simulado()`  Caja sin GPU con la MISMA forma que el oráculo real:
  las mismas 100 + 87 instancias (con sus restricciones reales, campo `ids`),
  las mismas 5 ranuras de 8 opciones y las opciones limpia y pesada de
  `oraculo.LIMPIA` / `oraculo.PESADA`. Cada opción cubre o rompe familias de
  restricciones (modelo de `sintetico.py`). Es determinista con la semilla,
  así que los controles se reproducen sin editar nada.

- `CajaReal`  Adaptador del `oraculo.Oraculo` del curso (necesita GPU): cobra
  una consulta por (configuración, instancia) y usa el caché del oráculo.
  Los algoritmos no distinguen una caja de la otra.

Por qué la evidencia se corre con la caja simulada: una consulta real cuesta
≈ 1,8 s de GPU (3 min por 100 instancias en la primera entrega), así que las
280 376 consultas de la eliminación sucesiva serían ≈ 140 horas de T4. El
NÚMERO de consultas no depende de la caja: sale del algoritmo.

Solo usa la biblioteca estándar.
"""

import json
import os
import random

from sintetico import TEMPERATURAS, OraculoSintetico, Problema

RANURAS = ("rol", "estrategia", "formato", "estilo", "cierre")
K = 8                                     # opciones por ranura
ABREV = {"rol": "rol", "estrategia": "estr", "formato": "form", "estilo": "esti", "cierre": "cier"}
KS = (K,) * len(RANURAS)                  # (8, 8, 8, 8, 8)

# Copiados de oraculo.py (ese módulo importa torch, aquí no hace falta).
LIMPIA = {"rol": 5, "estrategia": 2, "formato": 0, "estilo": 6, "cierre": 3}
PESADA = {"rol": 0, "estrategia": 0, "formato": 1, "estilo": 1, "cierre": 0}

RUTA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos_visibles.json")

SEMILLA = 2026                            # semilla fija de toda la evidencia


def usar_datos(ruta):
    """Cambia el archivo de instancias de todo el módulo (opción --datos)."""
    global RUTA_DATOS
    RUTA_DATOS = os.path.abspath(ruta)


def _normalizar(x, i):
    """Acepta instancias con menos campos que datos_visibles.json:
    `id` → posición; `ids` → [familia] o [restriccion]."""
    x = dict(x)
    x.setdefault("id", i)
    if not x.get("ids"):
        x["ids"] = [str(x.get("familia") or x.get("restriccion") or "sin_familia")]
    return x


def cargar_particiones(ruta=None):
    """(busqueda, validacion) en el orden del archivo.

    Con datos_visibles.json: las 100 instancias con split = "busqueda" y las
    87 con split = "validacion" (las "descartada" no se usan).
    Con otro archivo sin campo `split`: las primeras ⌈100/187⌉ ≈ 53 % para
    búsqueda y el resto para validación (la misma proporción)."""
    with open(ruta or RUTA_DATOS, encoding="utf-8") as fh:
        datos = json.load(fh)
    if isinstance(datos, dict):           # {"instancias": [...]} u otra clave
        datos = next(v for v in datos.values() if isinstance(v, list))
    datos = [_normalizar(x, i) for i, x in enumerate(datos)]
    busqueda = [x for x in datos if x.get("split") == "busqueda"]
    validacion = [x for x in datos if x.get("split") == "validacion"]
    if not busqueda:
        corte = max(1, round(len(datos) * 100 / 187))
        busqueda, validacion = datos[:corte], datos[corte:] or datos[:corte]
    return busqueda, validacion


def tam_espacio(con_temperatura=False):
    return K ** len(RANURAS) * (len(TEMPERATURAS) if con_temperatura else 1)


def a_dict(c):
    """Tupla (r, e, f, s, ci[, t]) → config en el formato de entrega.json."""
    d = {r: int(o) for r, o in zip(RANURAS, c)}
    d["temperatura"] = float(TEMPERATURAS[c[5]]) if len(c) > 5 else 0.0
    return d


def etiqueta(c):
    """(5, 2, 0, 6, 3) → 'rol5·estr2·form0·esti6·cier3' (y '·τ0.3' si aplica)."""
    partes = [f"{ABREV[r]}{o}" for r, o in zip(RANURAS, c)]
    if len(c) > 5:
        partes.append(f"τ{TEMPERATURAS[c[5]]}")
    return "·".join(partes)


# ─────────────────────────────────────────────────────────────────────
#  Caja simulada con la forma del oráculo real
# ─────────────────────────────────────────────────────────────────────


def _azar_estable(semilla, clave):
    """[0, 1) determinista (no depende del PYTHONHASHSEED)."""
    return random.Random(f"{semilla}|{clave}").random()


def oraculo_simulado(semilla=SEMILLA, con_temperatura=False, p_fuera=0.62, ruta=None):
    """Devuelve (p_busqueda, p_validacion): dos `sintetico.Problema` con el
    mismo catálogo de 5 × 8 opciones; el primero con las 100 instancias de
    búsqueda y el segundo con las 87 de validación.

    Familias: las 50 restricciones distintas (`ids`) de las 187 instancias
    + una familia "fuera de alcance" que ninguna opción cubre (el modelo
    1.7B no la cumple con ningún prompt). Con probabilidad `p_fuera` una
    instancia la exige; así el techo queda cerca del 35-40 %, del orden de
    lo que se vio en la primera entrega (mejor config: 21 %).

    Catálogo (por ranura s):
      opción limpia   no rompe nada; cubre cada familia con prob. 0.45
                      (la de `cierre` repite las restricciones: prob. 0.85)
      opción pesada   cubre con prob. 0.10 y rompe con prob. 0.45
      las otras seis  cubren con prob. 0.25 y rompen con prob. 0.12
    """
    busq, val = cargar_particiones(ruta)
    familias = sorted({i for x in busq + val for i in x["ids"]})
    bit = {f: j for j, f in enumerate(familias)}
    FUERA = 1 << len(familias)
    F = len(familias) + 1
    rng = random.Random(semilla)

    cubre, rompe = [], []
    for ranura in RANURAS:
        cs, rs = [], []
        for o in range(K):
            if o == LIMPIA[ranura]:
                pc, pr = (0.85 if ranura == "cierre" else 0.45), 0.0
            elif o == PESADA[ranura]:
                pc, pr = 0.10, 0.45
            else:
                pc, pr = 0.25, 0.12
            cub = sum(1 << j for j in range(F - 1) if rng.random() < pc)
            rom = sum(1 << j for j in range(F - 1) if not cub >> j & 1 and rng.random() < pr)
            cs.append(cub)
            rs.append(rom)
        cubre.append(cs)
        rompe.append(rs)

    def reglas(instancias):
        out = []
        for x in instancias:
            r = sum(1 << bit[i] for i in x["ids"])
            if _azar_estable(semilla, f"fuera|{x['id']}") < p_fuera:
                r |= FUERA
            out.append(r)
        return out

    ks = KS
    if con_temperatura:
        ks = KS + (len(TEMPERATURAS),)
        cubre = cubre + [[0] * len(TEMPERATURAS)]
        rompe = rompe + [[0] * len(TEMPERATURAS)]
    dist = dict(familias=F, reglas_min=2, reglas_max=3, pesos=[1.0] * F)
    p_b = Problema(ks, cubre, rompe, reglas(busq), con_temperatura, semilla, dist)
    p_v = Problema(ks, cubre, rompe, reglas(val), con_temperatura, semilla + 1, dist)
    for p, xs in ((p_b, busq), (p_v, val)):
        p.ids = [x["id"] for x in xs]
        p.familias = familias + ["fuera_de_alcance"]
    return p_b, p_v


def caja_simulada(problema, presupuesto=None):
    """La caja que cobra consultas (y hace cumplir B si se da)."""
    return OraculoSintetico(problema, presupuesto)


class _Resultado:
    def __init__(self, precision, trazas, n):
        self.precision, self.trazas, self.n = precision, trazas, n


class OraculoDict:
    """La caja simulada con la interfaz de `oraculo.Oraculo`
    (evaluar(config_dict, instancias, semilla) → precision, trazas, n; `cache`),
    para correr la SOLUCIÓN BASE de la primera entrega (`busqueda.py` +
    `registro.Registro`) sin GPU. Una ranura ausente no cubre ni rompe nada,
    como en el oráculo real (no pega texto). La traza nombra la primera
    familia que falló."""

    def __init__(self, p_busqueda, p_validacion=None):
        self.donde = {}
        for p in (p_busqueda, p_validacion):
            if p is not None:
                for i, iid in enumerate(p.ids):
                    self.donde[iid] = (p, i)
        self.p = p_busqueda
        self.cache = {}

    def _exito(self, config, iid, semilla):
        from sintetico import RUIDO, _azar
        p, i = self.donde[iid]
        r, cub = p.reglas[i], 0
        for s, ranura in enumerate(RANURAS):
            if ranura not in config:
                continue
            o = config[ranura]
            mal = p.rompe[s][o] & r
            if mal:
                return 0, p.familias[(mal & -mal).bit_length() - 1]
            cub |= p.cubre[s][o]
        falta = r & ~cub
        if falta:
            return 0, p.familias[(falta & -falta).bit_length() - 1]
        t = TEMPERATURAS.index(float(config.get("temperatura", 0.0)))
        if t > 0 and _azar(semilla, tuple(config.get(x, -1) for x in RANURAS), iid) < RUIDO[t]:
            return 0, "muestreo_con_temperatura"
        return 1, None

    def evaluar(self, config, instancias, semilla=1):
        clave_c = json.dumps(config, sort_keys=True)
        ok, trazas = 0, []
        for x in instancias:
            k = (clave_c, x["id"], semilla)
            if k not in self.cache:
                self.cache[k] = self._exito(config, x["id"], semilla)
            r, violo = self.cache[k]
            ok += r
            if not r:
                trazas.append({"id": x["id"], "violo": violo, "salida": "(simulada)"})
        return _Resultado(ok / len(instancias), trazas, len(instancias))


# ─────────────────────────────────────────────────────────────────────
#  Adaptador del oráculo real (Colab con GPU)
# ─────────────────────────────────────────────────────────────────────


class CajaReal:
    """Misma interfaz que `OraculoSintetico` sobre `oraculo.Oraculo`.

    consultar(c, i)   una consulta: la config c (tupla) sobre la instancia i
    evaluar(c, idx)   aciertos de c en esas instancias (cobra len(idx))

    `consultas` cuenta TODAS las consultas lógicas, también las que el caché
    del oráculo responde sin generar: el costo del modelo es el lógico.
    """

    def __init__(self, oraculo, instancias, semilla=1, presupuesto=None):
        self.o = oraculo
        self.instancias = instancias
        self.semilla = semilla
        self.presupuesto = presupuesto
        self.consultas = 0

    def _cobrar(self, k):
        from registro import PresupuestoAgotado
        if self.presupuesto is not None and self.consultas + k > self.presupuesto:
            raise PresupuestoAgotado(f"B={self.presupuesto} agotado")
        self.consultas += k

    def evaluar(self, c, indices):
        indices = list(indices)
        self._cobrar(len(indices))
        r = self.o.evaluar(a_dict(c), [self.instancias[i] for i in indices], semilla=self.semilla)
        return round(r.precision * r.n)

    def consultar(self, c, i):
        return self.evaluar(c, [i])

    @property
    def restante(self):
        return None if self.presupuesto is None else self.presupuesto - self.consultas
