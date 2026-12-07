"""
variantes_g1.py — Los tres algoritmos y sus variantes · Grupo G01 · Segunda entrega
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

Emparejamiento declarado (cada algoritmo recibe exactamente una variante y
las tres variantes quedan cubiertas):

    algoritmo                      variante
    ─────────────────────────────  ─────────────────────────────────────
    eliminación sucesiva           temperatura (0.0, 0.3, 0.7): |C| = 98 304
    búsqueda local por coordenadas metaheurística: recocido simulado
    reparto uniforme               UCB1 (Auer, Cesa-Bianchi y Fischer, 2002)

El backtracking de la primera parte (`algoritmos.backtracking`) queda como
referencia exacta del óptimo sobre las 100 instancias de búsqueda.

Todos reciben un `sintetico.Problema` (o el espacio de `espacio_g1`) y le
cobran sus consultas a una caja (`OraculoSintetico` o `espacio_g1.CajaReal`).

Solo usa la biblioteca estándar.
"""

import math
import random

EMPAREJAMIENTO = {
    "eliminacion_sucesiva": "temperatura",
    "coordenadas": "recocido_simulado",
    "reparto_uniforme": "ucb1",
}


# ─────────────────────────────────────────────────────────────────────
#  Eliminación sucesiva (+ variante temperatura)
# ─────────────────────────────────────────────────────────────────────


def costo_eliminacion_sucesiva(tam_C, n0=1, n=100):
    """Consultas EXACTAS de `eliminacion_sucesiva`.

    Ronda r: |C_r| sobrevivientes, cada uno con n_r = min(n0·2^r, n)
    instancias; pasan ⌊|C_r|/2⌋. Se para cuando queda uno.

        T = Σ_{r ≥ 0, |C_r| > 1} |C_r| · min(n0·2^r, n)

    |C| = 32 768, n0 = 1, n = 100  →  280 376
    |C| = 98 304, n0 = 1, n = 100  →  841 428
    """
    total, c, r = 0, tam_C, 0
    while c > 1:
        total += c * min(n0 * 2 ** r, n)
        c //= 2
        r += 1
    return total


def eliminacion_sucesiva(p, oraculo, n0=1, rng=None, configs=None, regla=0):
    """Successive Halving / eliminación sucesiva por rondas.

    En la ronda r, todos los sobrevivientes se evalúan en la MISMA muestra
    de n_r = min(n0·2^r, n) instancias de búsqueda (sin reemplazo, nueva en
    cada ronda; cuando n_r = n es el conjunto completo). Pasan los
    ⌊|C_r|/2⌋ mejores; los empates se rompen al azar con `rng` (semilla fija).

    Devuelve (config, stats) con la traza de cada ronda.

    Sustentación individual · regla 1 (`regla=1`; con `regla=0` queda
    exactamente lo entregado): al salir de la última ronda se prueba cambiar
    el índice de UNA sola ranura de la configuración ganadora. Si la
    precisión sobre las n instancias de búsqueda sube, se acepta, y se sigue
    hasta que ningún cambio suba. Cada vecino nuevo cuesta n consultas.
    """
    if regla not in (0, 1):
        raise ValueError(f"regla debe ser 0 o 1 (llegó {regla})")
    rng = rng or random.Random(0)
    C = list(configs) if configs is not None else list(p.configuraciones())
    rondas, r, acumulado = [], 0, 0
    while len(C) > 1:
        nr = min(n0 * 2 ** r, p.n)
        muestra = rng.sample(range(p.n), nr)
        puntaje = [(oraculo.evaluar(c, muestra), rng.random(), c) for c in C]
        puntaje.sort(reverse=True)
        acumulado += len(C) * nr
        pasan = len(C) // 2
        rondas.append({"ronda": r, "candidatos": len(C), "n_r": nr, "consultas": len(C) * nr,
                       "acumulado": acumulado, "pasan": pasan,
                       "mejor_aciertos": puntaje[0][0], "corte_aciertos": puntaje[pasan - 1][0]})
        C = [c for _, _, c in puntaje[:pasan]]
        r += 1

    if regla == 0:
        return C[0], {"rondas": rondas, "consultas": acumulado}

    # Regla 1: ascenso por cambios de una ranura sobre las n instancias.
    todas = list(range(p.n))
    cache = {}

    def f(c):
        nonlocal acumulado
        if c not in cache:
            cache[c] = oraculo.evaluar(c, todas)
            acumulado += p.n
        return cache[c]

    ganadora_rondas = actual = C[0]
    f_actual = f(actual)
    cambios = []
    while True:
        mejor, f_mejor = actual, f_actual
        for s in range(p.m):
            for o in range(p.ks[s]):
                if o != actual[s]:
                    vecino = actual[:s] + (o,) + actual[s + 1:]
                    if f(vecino) > f_mejor:
                        mejor, f_mejor = vecino, f(vecino)
        if f_mejor <= f_actual:
            break
        s = next(k for k in range(p.m) if mejor[k] != actual[k])
        cambios.append({"ranura": s, "de": actual[s], "a": mejor[s],
                        "aciertos_antes": f_actual, "aciertos_despues": f_mejor})
        actual, f_actual = mejor, f_mejor
    return actual, {"rondas": rondas, "consultas": acumulado, "regla": 1,
                    "ganadora_rondas": ganadora_rondas,
                    "aciertos_ganadora_rondas": cache[ganadora_rondas],
                    "cambios": cambios}


# ─────────────────────────────────────────────────────────────────────
#  Búsqueda local por coordenadas (+ variante recocido simulado)
# ─────────────────────────────────────────────────────────────────────
#  La búsqueda local por coordenadas es `algoritmos.coordenadas`; aquí se
#  llama con la muestra completa de búsqueda (n0 = n = 100).


def coordenadas(p, oraculo, inicio=None, max_iter=10, rng=None, regla=0):
    """Búsqueda local por coordenadas sobre las n instancias de búsqueda.

    En cada pasada, para cada ranura en turno, se prueban sus índices con las
    otras ranuras fijas y se adopta el mejor si sube la precisión.

    Sustentación individual · regla 1 (`regla=1`; con `regla=0` queda
    exactamente lo entregado, `algoritmos.coordenadas`): al terminar cada
    pasada se prueba un índice nuevo en CUALQUIER ranura, no solo en la del
    turno. Si la precisión sube, se acepta (el mejor de esos cambios) y se
    hace otra pasada. El recocido simulado no se modifica.
    """
    if regla not in (0, 1):
        raise ValueError(f"regla debe ser 0 o 1 (llegó {regla})")
    if regla == 0:
        from algoritmos import coordenadas as _coord
        return _coord(p, oraculo, n0=p.n, inicio=inicio, max_iter=max_iter, rng=rng,
                      muestra=list(range(p.n)))

    rng = rng or random.Random(0)
    muestra = list(range(p.n))
    cache = {}
    stats = {"evaluaciones": 0, "evaluaciones_nuevas": 0, "pasadas": 0, "convergio": False,
             "regla": 1, "cambios_fin_de_pasada": []}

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
        for s in range(p.m):                    # la ranura en turno, las demás fijas
            mejor_c, mejor_f = actual, f_actual
            for o in range(p.ks[s]):
                c = actual[:s] + (o,) + actual[s + 1:]
                v = f(c)
                if v > mejor_f:
                    mejor_c, mejor_f = c, v
            if mejor_f > f_actual:
                actual, f_actual, mejoro = mejor_c, mejor_f, True
        # Regla 1: al terminar la pasada, un índice nuevo en cualquier ranura.
        mejor_c, mejor_f = actual, f_actual
        for s in range(p.m):
            for o in range(p.ks[s]):
                if o != actual[s]:
                    c = actual[:s] + (o,) + actual[s + 1:]
                    v = f(c)
                    if v > mejor_f:
                        mejor_c, mejor_f = c, v
        if mejor_f > f_actual:
            s = next(k for k in range(p.m) if mejor_c[k] != actual[k])
            stats["cambios_fin_de_pasada"].append({"pasada": pasada, "ranura": s, "de": actual[s],
                                                   "a": mejor_c[s], "aciertos_antes": f_actual,
                                                   "aciertos_despues": mejor_f})
            actual, f_actual, mejoro = mejor_c, mejor_f, True
        if not mejoro:
            stats["convergio"] = True
            break
    stats["aciertos_muestra"] = f_actual
    stats["n0"] = len(muestra)
    return actual, stats


def recocido_simulado(p, oraculo, inicio=None, iteraciones=400, T0=2.0, alfa=0.99,
                      rng=None, muestra=None):
    """Recocido simulado (Kirkpatrick, Gelatt y Vecchi, 1983) sobre el mismo
    vecindario de la búsqueda local: cambiar UNA ranura.

    En cada iteración se propone un vecino al azar (ranura y opción
    distinta, uniformes). Con Δ = f(vecino) − f(actual) en aciertos:
    se acepta si Δ ≥ 0, o con probabilidad e^{Δ/T} si Δ < 0. La temperatura
    baja geométricamente: T_t = T0·alfa^t. Se devuelve la mejor vista.

    Las configuraciones ya evaluadas se reusan (caché): consultas
    ≤ (1 + iteraciones)·n.
    """
    rng = rng or random.Random(0)
    muestra = list(range(p.n)) if muestra is None else list(muestra)
    cache = {}
    st = {"iteraciones": iteraciones, "evaluaciones_nuevas": 0, "aceptadas_peores": 0,
          "traza": []}

    def f(c):
        if c not in cache:
            st["evaluaciones_nuevas"] += 1
            cache[c] = oraculo.evaluar(c, muestra)
        return cache[c]

    actual = tuple(inicio) if inicio is not None else tuple(rng.randrange(k) for k in p.ks)
    f_act = f(actual)
    mejor, f_mejor = actual, f_act
    T = T0
    for t in range(1, iteraciones + 1):
        s = rng.randrange(p.m)
        o = rng.randrange(p.ks[s] - 1)
        o = o + 1 if o >= actual[s] else o          # opción distinta de la actual
        vecino = actual[:s] + (o,) + actual[s + 1:]
        f_vec = f(vecino)
        delta = f_vec - f_act
        if delta >= 0 or rng.random() < math.exp(delta / T):
            if delta < 0:
                st["aceptadas_peores"] += 1
            actual, f_act = vecino, f_vec
            if f_act > f_mejor:
                mejor, f_mejor = actual, f_act
        st["traza"].append({"t": t, "T": round(T, 4), "propuesta": vecino, "f_propuesta": f_vec,
                            "actual": actual, "f_actual": f_act, "f_mejor": f_mejor})
        T *= alfa
    st["aciertos_muestra"] = f_mejor
    st["consultas"] = st["evaluaciones_nuevas"] * len(muestra)
    return mejor, st


# ─────────────────────────────────────────────────────────────────────
#  Reparto uniforme (+ variante UCB1) sobre las 32 768 configuraciones
# ─────────────────────────────────────────────────────────────────────
#  Una consulta = una configuración sobre UNA instancia de búsqueda elegida
#  al azar (con reemplazo). Para correr 100 repeticiones sobre 32 768 brazos
#  se precalcula, una sola vez, la máscara de aciertos de cada configuración
#  en las n instancias: jalar el brazo j con la instancia i es leer un bit.
#  El conteo de consultas es el mismo que con la caja.


def mascaras(p):
    """mascara[j] = bits de las instancias que acierta la j-ésima config
    (orden de p.configuraciones()). Costo único Θ(|C|·n·m)."""
    out = []
    for c in p.configuraciones():
        m = 0
        for i in range(p.n):
            if p.exito(c, i):
                m |= 1 << i
        out.append(m)
    return out


def reparto_uniforme(mask, n, B, rng):
    """Cada una de las K configuraciones recibe m = ⌊B/K⌋ consultas; gana la
    de más aciertos observados (empates al azar). Consultas = K·m ≤ B.
    T = Θ(K·m) = Θ(B)."""
    K = len(mask)
    m = B // K
    if m == 0:
        raise ValueError(f"B={B} < K={K}")
    rr = rng.randrange
    obs = [sum(mask[j] >> rr(n) & 1 for _ in range(m)) for j in range(K)]
    top = max(obs)
    gan = [j for j in range(K) if obs[j] == top]
    return rng.choice(gan), {"m": m, "consultas": K * m, "empatados": len(gan), "max_obs": top}


def ucb1(mask, n, B, rng):
    """UCB1: se jala cada brazo una vez; en el paso t se jala el brazo que
    maximiza  x̄_j + sqrt(2·ln t / n_j).  Se recomienda el más jalado
    (empate: mayor media, luego al azar). Consultas = B exactas.

    Implementación: dos brazos con el mismo (éxitos, jalones) tienen el mismo
    índice, así que se guardan AGRUPADOS por jalones n_j y éxitos s_j. Para
    cada n_j solo compite el grupo de mayor s_j. Un paso cuesta O(G), con G
    el número de valores distintos de n_j (G ≪ K), en lugar de O(K):
    T = O(K + B·G). Es exactamente UCB1; solo cambia la contabilidad.
    """
    K = len(mask)
    if B < K:
        raise ValueError(f"B={B} < K={K}: UCB1 jala cada brazo una vez")
    rr = rng.randrange
    exitos = [mask[j] >> rr(n) & 1 for j in range(K)]
    jalones = [1] * K
    grupos = {1: {}}                          # n -> {s -> [brazos]}
    for j in range(K):
        grupos[1].setdefault(exitos[j], []).append(j)
    G_max, ops = 1, K
    for t in range(K + 1, B + 1):
        ops += len(grupos)
        lt = 2.0 * math.log(t)
        mejor_v, mejor_n, mejor_s = -1.0, 0, 0
        for nj, porS in grupos.items():
            s = max(porS)
            v = s / nj + math.sqrt(lt / nj)
            if v > mejor_v:
                mejor_v, mejor_n, mejor_s = v, nj, s
        lista = grupos[mejor_n][mejor_s]
        k = rr(len(lista))
        lista[k], lista[-1] = lista[-1], lista[k]
        j = lista.pop()
        if not lista:
            del grupos[mejor_n][mejor_s]
            if not grupos[mejor_n]:
                del grupos[mejor_n]
        x = mask[j] >> rr(n) & 1
        exitos[j] += x
        jalones[j] += 1
        grupos.setdefault(jalones[j], {}).setdefault(exitos[j], []).append(j)
        if len(grupos) > G_max:
            G_max = len(grupos)
    top = max(jalones)
    cand = [j for j in range(K) if jalones[j] == top]
    mejor_media = max(exitos[j] for j in cand)
    cand = [j for j in cand if exitos[j] == mejor_media]
    j = rng.choice(cand)
    return j, {"consultas": sum(jalones), "jalones_ganador": top, "grupos_max": G_max,
               "operaciones": ops}


def precision_de(mask_j, n):
    return bin(mask_j).count("1") / n
