"""
algoritmos.py — Algoritmos de la segunda parte · Grupo G01
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

Todos trabajan sobre `sintetico.Problema` y cobran sus consultas a un
`sintetico.OraculoSintetico`. Cada uno devuelve, además de la configuración
elegida, un diccionario `stats` con lo que cuenta su función de eficiencia
(nodos, operaciones, evaluaciones, consultas), para contrastarlo con la T(n)
deducida en docs/PARTE2_ANALISIS.md.

    Exactos
      fuerza_bruta            Θ(|C|·n·m)
      backtracking            peor caso O(|C|·n), poda por cota superior
    Algoritmo 2
      successive_halving      |C|·n0·log2|C| consultas (|C| potencia de 2)
    Algoritmo 3
      coordenadas             O(I·Σk_s·n0) consultas
    Algoritmo 4 (reparto de un presupuesto B)
      reparto_uniforme        B = |C|·m
      sh_con_presupuesto      adaptativo: Successive Halving de Karnin et al. (2013)
      ucb1                    variante 4.5: bandidos UCB1 (Auer et al., 2002)

Solo usa la biblioteca estándar.
"""

import math
import random

from registro import PresupuestoAgotado


# ─────────────────────────────────────────────────────────────────────
#  Exactos
# ─────────────────────────────────────────────────────────────────────


def fuerza_bruta(p):
    """Recorre las |C| configuraciones y verifica cada una en las n instancias.
    Devuelve (config, aciertos, stats). T = |C|·n verificaciones de O(m)."""
    mejor, mejor_c, ops = -1, None, 0
    for c in p.configuraciones():
        a = p.aciertos(c)
        ops += p.n
        if a > mejor:
            mejor, mejor_c = a, c
    return mejor_c, mejor, {"operaciones": ops, "hojas": p.tam_C}


def _precalculo(p):
    """Para cada profundidad d y cada instancia i (sobre las ranuras d … m-1):

    posible[d][i]   toda ranura s ≥ d tiene al menos una opción que no rompe R_i
    cubrible[d][i]  OR de lo que cubren esas opciones que no rompen R_i

    Cuesta O(m·k_max·n). posible[m] = True y cubrible[m] = 0 (no queda nada).
    """
    m, n = p.m, p.n
    posible = [[True] * n for _ in range(m + 1)]
    cubrible = [[0] * n for _ in range(m + 1)]
    for d in range(m - 1, -1, -1):
        for i, r in enumerate(p.reglas):
            ok = [o for o in range(p.ks[d]) if not p.rompe[d][o] & r]
            posible[d][i] = posible[d + 1][i] and bool(ok)
            cub = 0
            for o in ok:
                cub |= p.cubre[d][o]
            cubrible[d][i] = cubrible[d + 1][i] | cub
    return posible, cubrible


def nodos_peor_caso(ks):
    """N(ks) = Σ_{d=1}^{m} Π_{s<d} k_s: nodos del árbol sin contar la raíz.
    Con k_s = k para todo s: N = (k^{m+1} − k)/(k − 1)."""
    total, prod = 0, 1
    for k in ks:
        prod *= k
        total += prod
    return total


def backtracking(p, oraculo=None, ordenar_hijos=True, incumbente=None):
    """Backtracking sobre el árbol de las m ranuras con poda por cota superior.

    Nodo de profundidad d = prefijo (c_0, …, c_{d-1}). Se mantiene la lista
    `vivos` de instancias que TODAVÍA se pueden acertar con alguna
    completación del prefijo: i sigue viva sii
        ninguna opción del prefijo rompe R_i,
        toda ranura restante tiene una opción que no rompe R_i, y
        R_i ⊆ (lo que cubre el prefijo) ∪ cubrible[d][i].
    Son condiciones NECESARIAS de acierto, así que |vivos| es una cota
    superior optimista de los aciertos de cualquier hoja bajo ese nodo. Si
    la cota no supera a la mejor solución encontrada, la rama se corta.

    En las hojas solo hace falta verificar las instancias vivas (las demás
    fallan seguro); si se pasa `oraculo`, esas verificaciones se le cobran.

    Devuelve (config, aciertos, stats) con
      nodos         nodos generados (≤ nodos_peor_caso(ks))
      podados       ramas cortadas por la cota
      hojas         hojas verificadas
      operaciones   verificaciones elementales instancia·nodo (lo que cuenta T)
    """
    m, ks = p.m, p.ks
    R = p.reglas
    posible, cubrible = _precalculo(p)
    stats = {"nodos": 0, "podados": 0, "hojas": 0, "operaciones": 0,
             "nodos_peor_caso": nodos_peor_caso(ks)}
    mejor = [-1, None]
    if incumbente is not None:
        mejor = [p.aciertos(tuple(incumbente)), tuple(incumbente)]

    def recorrer(d, prefijo, cub, vivos):
        if d == m:
            stats["hojas"] += 1
            stats["operaciones"] += len(vivos)
            if oraculo is not None:
                a = oraculo.evaluar(prefijo, vivos)
            else:
                a = sum(p.exito(prefijo, i) for i in vivos)
            if a > mejor[0]:
                mejor[0], mejor[1] = a, prefijo
            return
        pr, cr = posible[d + 1], cubrible[d + 1]
        hijos = []
        for o in range(ks[d]):
            stats["nodos"] += 1
            stats["operaciones"] += len(vivos)
            cub2 = cub | p.cubre[d][o]
            rom = p.rompe[d][o]
            v2 = [i for i in vivos if pr[i] and not R[i] & rom and not R[i] & ~(cub2 | cr[i])]
            hijos.append((len(v2), o, cub2, v2))
        if ordenar_hijos:                       # primero lo más prometedor
            hijos.sort(key=lambda h: -h[0])
        for cota, o, cub2, v2 in hijos:
            if cota <= mejor[0]:
                stats["podados"] += 1
                continue
            recorrer(d + 1, prefijo + (o,), cub2, v2)

    raiz = [i for i in range(p.n) if posible[0][i] and not R[i] & ~cubrible[0][i]]
    stats["operaciones"] += p.n
    recorrer(0, (), 0, raiz)
    if mejor[1] is None:            # ninguna instancia se puede acertar: cualquier config sirve
        mejor = [0, tuple(0 for _ in ks)]
    return mejor[1], mejor[0], stats


# ─────────────────────────────────────────────────────────────────────
#  Algoritmo 2 · Successive Halving por rondas (Divide y Vencerás)
# ─────────────────────────────────────────────────────────────────────


def costo_sh(tam_C, n0, n=None):
    """Consultas EXACTAS que hace `successive_halving`.

    Ronda r: |C_r| candidatos (|C_0| = |C|, |C_{r+1}| = ⌈|C_r|/2⌉), cada uno
    con n_r = n0·2^r preguntas (topado en n si se da n). Se para cuando
    queda uno. Si |C| = 2^R y no hay tope: Σ_{r=0}^{R-1} (|C|/2^r)·n0·2^r
    = |C|·n0·R = |C|·n0·log2|C|.
    """
    total, c, r = 0, tam_C, 0
    while c > 1:
        nr = n0 * 2 ** r
        if n is not None:
            nr = min(nr, n)
        total += c * nr
        c = (c + 1) // 2
        r += 1
    return total


def successive_halving(p, oraculo, n0=2, configs=None, rng=None):
    """Ronda r: cada sobreviviente se evalúa en una muestra NUEVA de
    n_r = n0·2^r instancias (la misma muestra para todos en esa ronda, así
    se comparan en igualdad de condiciones); se conserva la mejor mitad
    (⌈|C_r|/2⌉, empates al azar). Devuelve (config, stats)."""
    rng = rng or random.Random(0)
    C = list(configs) if configs is not None else list(p.configuraciones())
    rondas = []
    r = 0
    while len(C) > 1:
        nr = min(n0 * 2 ** r, p.n)
        muestra = rng.sample(range(p.n), nr)
        puntaje = [(oraculo.evaluar(c, muestra), rng.random(), c) for c in C]
        puntaje.sort(reverse=True)
        rondas.append({"ronda": r, "candidatos": len(C), "n_r": nr,
                       "consultas": len(C) * nr, "mejor_muestra": puntaje[0][0] / nr})
        C = [c for _, _, c in puntaje[: (len(C) + 1) // 2]]
        r += 1
    return C[0], {"rondas": rondas, "consultas": sum(x["consultas"] for x in rondas)}


# ─────────────────────────────────────────────────────────────────────
#  Algoritmo 3 · Búsqueda local por descenso de coordenadas
# ─────────────────────────────────────────────────────────────────────


def coordenadas(p, oraculo, n0, inicio=None, max_iter=3, rng=None, muestra=None):
    """Descenso (ascenso de precisión) por coordenadas.

    Se fija UNA muestra de n0 instancias. En cada pasada, para cada ranura s
    en orden, se evalúan sus k_s opciones con las otras m−1 ranuras fijas y
    se adopta la mejor si mejora ESTRICTAMENTE. Para al converger (una pasada
    sin mejoras) o tras `max_iter` pasadas. Las configuraciones ya evaluadas
    se reusan (caché), así que una pasada cuesta a lo sumo Σ k_s evaluaciones
    de n0 consultas. Devuelve (config, stats).
    """
    rng = rng or random.Random(0)
    if muestra is None:
        muestra = rng.sample(range(p.n), min(n0, p.n))
    cache = {}
    stats = {"evaluaciones": 0, "evaluaciones_nuevas": 0, "pasadas": 0, "convergio": False}

    def f(c):
        stats["evaluaciones"] += 1
        if c not in cache:
            stats["evaluaciones_nuevas"] += 1
            cache[c] = oraculo.evaluar(c, muestra)
        return cache[c]

    actual = tuple(inicio) if inicio is not None else tuple(rng.randrange(k) for k in p.ks)
    f_actual = f(actual)
    for pasada in range(1, max_iter + 1):
        stats["pasadas"] = pasada
        mejoro = False
        for s in range(p.m):
            mejor_c, mejor_f = actual, f_actual
            for o in range(p.ks[s]):
                c = actual[:s] + (o,) + actual[s + 1:]
                v = f(c)
                if v > mejor_f:
                    mejor_c, mejor_f = c, v
            if mejor_f > f_actual:
                actual, f_actual, mejoro = mejor_c, mejor_f, True
        if not mejoro:
            stats["convergio"] = True
            break
    stats["aciertos_muestra"] = f_actual
    stats["n0"] = len(muestra)
    return actual, stats


# ─────────────────────────────────────────────────────────────────────
#  Algoritmo 4 · Reparto del presupuesto B
# ─────────────────────────────────────────────────────────────────────


def _jalar(oraculo, p, c, rng):
    """Una consulta: c sobre una instancia elegida al azar (con reemplazo)."""
    return oraculo.consultar(c, rng.randrange(p.n))


def _argmax_empates(valores, rng):
    top = max(valores)
    return rng.choice([j for j, v in enumerate(valores) if v == top])


def reparto_uniforme(p, oraculo, B, configs=None, rng=None):
    """Mismo número m = ⌊B/|C|⌋ de preguntas para cada configuración.
    Gana la de mayor precisión observada (empates al azar). T = O(|C|·m)."""
    rng = rng or random.Random(0)
    C = list(configs) if configs is not None else list(p.configuraciones())
    m = B // len(C)
    if m == 0:
        raise ValueError(f"B={B} < |C|={len(C)}: el reparto uniforme no alcanza a evaluar todas")
    aciertos = [sum(_jalar(oraculo, p, c, rng) for _ in range(m)) for c in C]
    j = _argmax_empates(aciertos, rng)
    return C[j], {"m": m, "consultas": m * len(C), "ceros": sum(a == 0 for a in aciertos)}


def sh_con_presupuesto(p, oraculo, B, configs=None, rng=None):
    """Reparto ADAPTATIVO: Successive Halving con presupuesto fijo
    (Karnin, Koren y Somekh, 2013). R = ⌈log2|C|⌉ rondas; en la ronda r cada
    sobreviviente recibe t_r = ⌊B/(|C_r|·R)⌋ preguntas nuevas y se conserva la
    mejor mitad según la media ACUMULADA. Así las configuraciones prometedoras
    reciben cada vez más preguntas y las malas se abandonan pronto.
    Gasto total ≤ Σ_r |C_r|·B/(|C_r|·R) = B."""
    rng = rng or random.Random(0)
    C = list(configs) if configs is not None else list(p.configuraciones())
    K = len(C)
    R = max(1, math.ceil(math.log2(K)))
    vivos = list(range(K))
    exitos, jalones = [0] * K, [0] * K
    try:
        for _ in range(R):
            if len(vivos) == 1:
                break
            t = max(1, B // (len(vivos) * R))
            for j in vivos:
                for _ in range(t):
                    exitos[j] += _jalar(oraculo, p, C[j], rng)
                    jalones[j] += 1
            vivos.sort(key=lambda j: (exitos[j] / jalones[j], rng.random()), reverse=True)
            vivos = vivos[: (len(vivos) + 1) // 2]
    except PresupuestoAgotado:
        pass
    medias = [exitos[j] / jalones[j] if jalones[j] else -1.0 for j in vivos]
    j = vivos[_argmax_empates(medias, rng)]
    return C[j], {"consultas": sum(jalones), "rondas": R}


def ucb1(p, oraculo, B, configs=None, rng=None):
    """Variante 4.5 · bandidos multi-brazo con UCB1 (Auer, Cesa-Bianchi y
    Fischer, 2002). Cada configuración es un brazo y cada consulta es un
    jalón con recompensa 0/1. Se jala una vez cada brazo y luego, en el paso
    t, el que maximiza  media_j + sqrt(2·ln t / n_j). Se recomienda el brazo
    MÁS JALADO (la recomendación estándar para UCB). Requiere B ≥ |C|.
    Costo de cómputo: O(B·|C|) (el índice de cada brazo cambia con t)."""
    rng = rng or random.Random(0)
    C = list(configs) if configs is not None else list(p.configuraciones())
    K = len(C)
    if B < K:
        raise ValueError(f"B={B} < |C|={K}: UCB1 necesita jalar cada brazo una vez")
    exitos = [_jalar(oraculo, p, c, rng) for c in C]
    jalones = [1] * K
    for t in range(K + 1, B + 1):
        lt = 2.0 * math.log(t)
        mejor_j, mejor_v = 0, -1.0
        for j in range(K):
            v = exitos[j] / jalones[j] + math.sqrt(lt / jalones[j])
            if v > mejor_v:
                mejor_j, mejor_v = j, v
        exitos[mejor_j] += _jalar(oraculo, p, C[mejor_j], rng)
        jalones[mejor_j] += 1
    top = max(jalones)
    candidatos = [j for j in range(K) if jalones[j] == top]
    j = max(candidatos, key=lambda j: (exitos[j] / jalones[j], rng.random()))
    return C[j], {"consultas": sum(jalones), "jalones_ganador": jalones[j]}
