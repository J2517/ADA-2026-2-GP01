"""
experimentos.py — Validación experimental de la segunda parte · Grupo G01
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

Mide, con instancias sintéticas de tamaño creciente, el tiempo real y el
número de operaciones/consultas de cada algoritmo, y lo contrasta con la
función T(n) deducida en docs/PARTE2_ANALISIS.md.

Cómo se contrasta (como en clase): para cada tamaño se calcula f(n) teórica,
se ajusta UNA constante c por mínimos cuadrados (T_med ≈ c·f(n)) y se
grafica lo medido junto a c·f(n). Si la teoría es correcta, el cociente
T_med / f(n) se mantiene casi constante al crecer n.

Uso:
    python experimentos.py            # todo (≈ 3–6 min en un portátil)
    python experimentos.py rapido     # versión corta para probar

Escribe CSV y PNG en resultados_parte2/.
"""

import csv
import math
import os
import random
import statistics
import sys
import time

import algoritmos as A
import sintetico as S

SALIDA = "resultados_parte2"

# Paleta categórica validada (primeros 3 tonos: pasan CVD en todas las parejas)
AZUL, NARANJA, AQUA = "#257de0", "#f47230", "#00b894"
TEXTO, TEXTO2, REJILLA = "#191919", "#666666", "#e6e6e6"


# ─────────────────────────────────────────────────────────────────────
#  Utilidades
# ─────────────────────────────────────────────────────────────────────


def cronometrar(fn, repeticiones=3):
    """Mediana de `repeticiones` corridas (segundos) y el último resultado."""
    tiempos, res = [], None
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        res = fn()
        tiempos.append(time.perf_counter() - t0)
    return statistics.median(tiempos), res


def ajustar(medidos, teoricos):
    """c que minimiza Σ (t − c·f)²: c = Σ t·f / Σ f²."""
    num = sum(t * f for t, f in zip(medidos, teoricos))
    den = sum(f * f for f in teoricos)
    return num / den if den else 0.0


def pendiente_loglog(xs, ys):
    """Pendiente de la recta de mínimos cuadrados en escala log-log."""
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def guardar_csv(nombre, filas):
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, nombre)
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    return ruta


def _ejes(ax, titulo, xlab, ylab):
    ax.set_title(titulo, color=TEXTO, fontsize=11, loc="left")
    ax.set_xlabel(xlab, color=TEXTO2)
    ax.set_ylabel(ylab, color=TEXTO2)
    ax.grid(True, color=REJILLA, linewidth=0.8)
    ax.set_axisbelow(True)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    for lado in ("left", "bottom"):
        ax.spines[lado].set_color("#bbbbbb")
    ax.tick_params(colors=TEXTO2)


def grafica_vs_teoria(nombre, xs, medidos, teoricos, titulo, xlab, ylab, etiqueta_f,
                      logx=False, logy=False):
    """Puntos medidos + curva c·f(n) ajustada. Devuelve c."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    c = ajustar(medidos, teoricos)
    fig, ax = plt.subplots(figsize=(6.4, 4))
    ax.plot(xs, [c * f for f in teoricos], "--", color=NARANJA, linewidth=2,
            label=f"teoría: c·{etiqueta_f}  (c = {c:.3g})")
    ax.plot(xs, medidos, "o-", color=AZUL, linewidth=2, markersize=8,
            markeredgecolor="white", markeredgewidth=1.5, label="medido")
    if logx:
        ax.set_xscale("log", base=2)
    if logy:
        ax.set_yscale("log")
    _ejes(ax, titulo, xlab, ylab)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, nombre), dpi=150)
    plt.close(fig)
    return c


# ─────────────────────────────────────────────────────────────────────
#  E1 · Exacto: crecimiento en n (|C| fijo)
# ─────────────────────────────────────────────────────────────────────


def exp_exacto_n(tamanos=(250, 500, 1000, 2000, 4000, 8000), reps=3):
    """Backtracking y fuerza bruta con ks = (2,2,3,3,4), |C| = 144 y n creciente.
    Teoría: T(|C|, n) = Θ(|C|·n) para fuerza bruta y O(|C|·n) para el
    backtracking; con |C| fijo, ambos lineales en n."""
    ks = (2, 2, 3, 3, 4)
    N = A.nodos_peor_caso(ks)
    filas = []
    for n in tamanos:
        p = S.generar(n, ks=ks, semilla=1)
        pc = S.peor_caso_poda(n, ks)
        t_fb, (_, a_fb, st_fb) = cronometrar(lambda: A.fuerza_bruta(p), reps)
        t_bt, (_, a_bt, st_bt) = cronometrar(lambda: A.backtracking(p), reps)
        t_pc, (_, _, st_pc) = cronometrar(lambda: A.backtracking(pc), reps)
        assert a_fb == a_bt
        filas.append({
            "n": n, "C": p.tam_C,
            "t_fuerza_bruta": t_fb, "ops_fuerza_bruta": st_fb["operaciones"],
            "t_bt_aleatorio": t_bt, "ops_bt_aleatorio": st_bt["operaciones"],
            "nodos_bt_aleatorio": st_bt["nodos"],
            "t_bt_peor_caso": t_pc, "ops_bt_peor_caso": st_pc["operaciones"],
            "nodos_bt_peor_caso": st_pc["nodos"], "nodos_teoricos": N,
            "cota_ops_teorica": n * (N + p.tam_C) + n,
        })
    guardar_csv("e1_exacto_n.csv", filas)
    xs = [f["n"] for f in filas]
    f_teo = [f["C"] * f["n"] for f in filas]
    grafica_vs_teoria("e1_fuerza_bruta_n.png", xs, [f["t_fuerza_bruta"] for f in filas], f_teo,
                      "Fuerza bruta: tiempo contra n  (|C| = 144)", "n (instancias)",
                      "tiempo (s)", "|C|·n")
    grafica_vs_teoria("e1_backtracking_n.png", xs, [f["t_bt_peor_caso"] for f in filas], f_teo,
                      "Backtracking, peor caso de poda: tiempo contra n  (|C| = 144)",
                      "n (instancias)", "tiempo (s)", "|C|·n")
    return filas


# ─────────────────────────────────────────────────────────────────────
#  E2 · Exacto: crecimiento en m (|C| = k^m exponencial) y efecto de la poda
# ─────────────────────────────────────────────────────────────────────


def exp_exacto_m(ms=(2, 3, 4, 5, 6, 7, 8), k=3, n=200, reps=1, semillas=5):
    """Con m ranuras de k opciones: |C| = k^m. Peor caso de la poda: se
    generan exactamente N = (k^{m+1} − k)/(k − 1) nodos. En instancias
    aleatorias se mide cuánto del árbol recorre la poda en realidad."""
    filas = []
    for m in ms:
        ks = (k,) * m
        N = A.nodos_peor_caso(ks)
        pc = S.peor_caso_poda(n, ks)
        t_pc, (_, _, st_pc) = cronometrar(lambda: A.backtracking(pc), reps)
        nodos_al, t_al = [], []
        for s in range(semillas):
            p = S.generar(n, ks=ks, semilla=s)
            t, (_, _, st) = cronometrar(lambda: A.backtracking(p), reps)
            nodos_al.append(st["nodos"])
            t_al.append(t)
        t_fb = None
        if k ** m <= 3 ** 7:
            p = S.generar(n, ks=ks, semilla=0)
            t_fb, _ = cronometrar(lambda: A.fuerza_bruta(p), reps)
        filas.append({
            "m": m, "C": k ** m, "n": n, "nodos_teoricos": N,
            "nodos_peor_caso": st_pc["nodos"], "t_peor_caso": t_pc,
            "nodos_aleatorio_media": statistics.mean(nodos_al),
            "fraccion_arbol_aleatorio": statistics.mean(nodos_al) / N,
            "t_aleatorio_media": statistics.mean(t_al),
            "t_fuerza_bruta": t_fb if t_fb is not None else "",
        })
    guardar_csv("e2_exacto_m.csv", filas)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    xs = [f["C"] for f in filas]
    fig, ax = plt.subplots(figsize=(6.4, 4))
    ax.plot(xs, [f["nodos_teoricos"] for f in filas], "--", color=NARANJA, linewidth=2,
            label=r"peor caso teórico  $N = (k^{m+1} - k)/(k - 1)$")
    ax.plot(xs, [f["nodos_peor_caso"] for f in filas], "o", color=AZUL, markersize=9,
            markeredgecolor="white", markeredgewidth=1.5, label="medido, instancia de peor caso")
    ax.plot(xs, [f["nodos_aleatorio_media"] for f in filas], "s-", color=AQUA, linewidth=2,
            markersize=8, markeredgecolor="white", markeredgewidth=1.5,
            label=f"medido, instancias aleatorias (media de {semillas})")
    ax.set_xscale("log")
    ax.set_yscale("log")
    _ejes(ax, f"Backtracking: nodos generados contra |C| = {k}^m", "|C| (escala log)",
          "nodos (escala log)")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "e2_poda_nodos.png"), dpi=150)
    plt.close(fig)

    grafica_vs_teoria("e2_peor_caso_tiempo.png", xs, [f["t_peor_caso"] for f in filas],
                      [(f["nodos_teoricos"] + f["C"]) * n for f in filas],
                      f"Backtracking, peor caso: tiempo contra |C|  (n = {n})",
                      "|C| (escala log)", "tiempo (s, escala log)", "(N + |C|)·n",
                      logx=True, logy=True)
    return filas


# ─────────────────────────────────────────────────────────────────────
#  E3 · Successive Halving
# ─────────────────────────────────────────────────────────────────────


def exp_sh(Rs=(4, 5, 6, 7, 8, 9, 10, 11, 12), n0=2, reps=3):
    """|C| = 2^R (R ranuras binarias). Teoría: exactamente |C|·n0·log2|C|
    consultas, independiente de n (siempre que n ≥ n0·|C|/2)."""
    filas = []
    n = n0 * 2 ** (max(Rs) - 1)
    for R in Rs:
        p = S.generar(n, ks=(2,) * R, semilla=R)
        holder = {}

        def correr():
            o = S.OraculoSintetico(p)
            A.successive_halving(p, o, n0=n0, rng=random.Random(0))
            holder["c"] = o.consultas

        t, _ = cronometrar(correr, reps)
        C = 2 ** R
        filas.append({"R": R, "C": C, "n": n, "n0": n0, "consultas_medidas": holder["c"],
                      "consultas_teoricas": C * n0 * R, "t": t})
    guardar_csv("e3_sh_C.csv", filas)
    xs = [f["C"] for f in filas]
    grafica_vs_teoria("e3_sh_tiempo.png", xs, [f["t"] for f in filas],
                      [f["C"] * math.log2(f["C"]) for f in filas],
                      f"Successive Halving: tiempo contra |C|  (n0 = {n0})", "|C| (escala log2)",
                      "tiempo (s, escala log)", "|C|·log2|C|", logx=True, logy=True)

    # Independencia de n
    filas_n = []
    for n in (256, 512, 1024, 2048, 4096, 8192):
        p = S.generar(n, ks=(2,) * 8, semilla=3)
        o = S.OraculoSintetico(p)
        A.successive_halving(p, o, n0=n0, rng=random.Random(0))
        filas_n.append({"n": n, "C": 256, "consultas": o.consultas,
                        "teoricas": 256 * n0 * 8})
    guardar_csv("e3_sh_independencia_n.csv", filas_n)

    # Casos del enunciado: |C| = 144 (n = 150) y |C| = 3840
    casos = []
    for ks, n in (((2, 2, 3, 3, 4), 150), ((2, 2, 3, 3, 4), 512), ((4, 4, 4, 6, 10), 4096)):
        p = S.generar(n, ks=ks, semilla=5)
        o = S.OraculoSintetico(p)
        A.successive_halving(p, o, n0=n0, rng=random.Random(0))
        C = p.tam_C
        casos.append({"C": C, "n": n, "consultas_medidas": o.consultas,
                      "formula_exacta_ceil": A.costo_sh(C, n0, n),
                      "formula_sin_tope": A.costo_sh(C, n0),
                      "C_n0_log2C": round(C * n0 * math.log2(C), 1),
                      "rondas": math.ceil(math.log2(C))})
    guardar_csv("e3_sh_casos_enunciado.csv", casos)
    return filas, filas_n, casos


# ─────────────────────────────────────────────────────────────────────
#  E4 · Descenso por coordenadas
# ─────────────────────────────────────────────────────────────────────


def exp_coordenadas(n0s=(25, 50, 100, 200, 400, 800, 1600), I=3, n=5000, reps=5):
    """Teoría: a lo sumo (1 + I·Σk_s)·n0 consultas → O(I·m·k_max·n0)."""
    ks = (2, 2, 3, 3, 4)
    p = S.generar(n, ks=ks, semilla=11)
    cota_eval = 1 + I * sum(ks)
    filas = []
    for n0 in n0s:
        ts, cs, ev = [], [], []
        for r in range(reps):
            o = S.OraculoSintetico(p)
            t0 = time.perf_counter()
            _, st = A.coordenadas(p, o, n0=n0, max_iter=I, rng=random.Random(r))
            ts.append(time.perf_counter() - t0)
            cs.append(o.consultas)
            ev.append(st["evaluaciones_nuevas"])
        filas.append({"n0": n0, "I": I, "t_mediana": statistics.median(ts),
                      "consultas_media": statistics.mean(cs), "consultas_max": max(cs),
                      "evaluaciones_nuevas_media": statistics.mean(ev),
                      "cota_consultas": cota_eval * n0})
    guardar_csv("e4_coordenadas_n0.csv", filas)
    grafica_vs_teoria("e4_coordenadas_tiempo.png", [f["n0"] for f in filas],
                      [f["t_mediana"] for f in filas], [I * sum(ks) * f["n0"] for f in filas],
                      f"Descenso por coordenadas: tiempo contra n0  (I = {I}, Σk = {sum(ks)})",
                      "n0 (preguntas por evaluación)", "tiempo (s)", "I·Σk·n0")

    filas_k = []
    for k in range(2, 9):
        pk = S.generar(2000, ks=(k,) * 5, semilla=k)
        evs = []
        for r in range(reps):
            _, st = A.coordenadas(pk, S.OraculoSintetico(pk), n0=100, max_iter=I,
                                  rng=random.Random(r))
            evs.append(st["evaluaciones"])
        filas_k.append({"k_max": k, "m": 5, "evaluaciones_media": statistics.mean(evs),
                        "evaluaciones_max": max(evs), "cota": 1 + I * 5 * k})
    guardar_csv("e4_coordenadas_k.csv", filas_k)
    return filas, filas_k


# ─────────────────────────────────────────────────────────────────────
#  E5 · Reparto del presupuesto: uniforme vs adaptativo vs UCB1
# ─────────────────────────────────────────────────────────────────────


ESQUEMAS = (("uniforme", A.reparto_uniforme, AZUL),
            ("adaptativo (SH con B)", A.sh_con_presupuesto, NARANJA),
            ("UCB1", A.ucb1, AQUA))


def exp_reparto(factores=(1, 2, 4, 8, 16, 32, 64), semillas=30, n=150, n_prueba=3000,
                con_temperatura=False, sufijo=""):
    """Mismo B para los tres esquemas. Se busca con n = 150 instancias y la
    config elegida se mide en n_prueba instancias NUEVAS de la misma
    distribución (precisión esperada). Se compara contra el óptimo exacto
    en ese conjunto de prueba (backtracking)."""
    filas = []
    for s in range(semillas):
        p = S.generar(n, semilla=1000 + s, con_temperatura=con_temperatura)
        prueba = p.con_instancias(n_prueba, semilla=5000 + s)
        _, opt, _ = A.backtracking(prueba)
        acc_opt = opt / n_prueba
        for f in factores:
            B = f * p.tam_C
            for nombre, fn, _ in ESQUEMAS:
                o = S.OraculoSintetico(p, presupuesto=B)
                c, st = fn(p, o, B, rng=random.Random(s * 1000 + f))
                acc = prueba.precision(c)
                filas.append({"semilla": s, "C": p.tam_C, "B": B, "B_sobre_C": f,
                              "esquema": nombre, "consultas": o.consultas,
                              "precision_prueba": acc, "optimo_prueba": acc_opt,
                              "regret": acc_opt - acc,
                              "razon": acc / acc_opt if acc_opt else 1.0,
                              "es_optima": int(acc >= acc_opt - 1e-12),
                              "ceros_uniforme": st.get("ceros", "")})
    guardar_csv(f"e5_reparto{sufijo}.csv", filas)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for nombre, _, color in ESQUEMAS:
        med, err, hit = [], [], []
        for f in factores:
            r = [x["regret"] for x in filas if x["esquema"] == nombre and x["B_sobre_C"] == f]
            h = [x["es_optima"] for x in filas if x["esquema"] == nombre and x["B_sobre_C"] == f]
            med.append(100 * statistics.mean(r))
            err.append(100 * statistics.stdev(r) / math.sqrt(len(r)))
            hit.append(100 * statistics.mean(h))
        axs[0].errorbar(factores, med, yerr=err, fmt="o-", color=color, linewidth=2,
                        markersize=8, markeredgecolor="white", markeredgewidth=1.5,
                        capsize=3, label=nombre)
        axs[1].plot(factores, hit, "o-", color=color, linewidth=2, markersize=8,
                    markeredgecolor="white", markeredgewidth=1.5, label=nombre)
    C = filas[0]["C"]
    for ax in axs:
        ax.set_xscale("log", base=2)
    _ejes(axs[0], f"Pérdida frente al óptimo (|C| = {C}, {semillas} instancias)",
          "B / |C|  (preguntas por configuración en promedio)",
          "puntos de precisión perdidos (menor es mejor)")
    _ejes(axs[1], "Veces que se elige la configuración óptima",
          "B / |C|", "% de instancias (mayor es mejor)")
    axs[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, f"e5_reparto{sufijo}.png"), dpi=150)
    plt.close(fig)
    return filas


# ─────────────────────────────────────────────────────────────────────
#  E6 · Riesgo de óptimos locales del descenso por coordenadas
# ─────────────────────────────────────────────────────────────────────


def exp_optimos_locales(p_rompes=(0.0, 0.04, 0.08, 0.16, 0.24), semillas=100, n=150,
                        reinicios=5):
    """Con la muestra completa (n0 = n) el único error posible del descenso
    es estancarse en un óptimo local. Se mide, contra el exacto, cuántas
    veces llega al óptimo global y qué fracción de él alcanza, con 1 arranque
    y con `reinicios` arranques aleatorios. p_rompe controla cuánto
    interactúan las ranuras (una opción que rompe reglas acopla ranuras)."""
    filas = []
    for pr in p_rompes:
        for s in range(semillas):
            p = S.generar(n, p_rompe=pr, semilla=7000 + s)
            _, opt, _ = A.backtracking(p)
            rng = random.Random(s)
            vals = []
            for _ in range(reinicios):
                c, _ = A.coordenadas(p, S.OraculoSintetico(p), n0=n, max_iter=50, rng=rng,
                                     muestra=list(range(n)))
                vals.append(p.aciertos(c))
            filas.append({"p_rompe": pr, "semilla": s, "optimo": opt,
                          "un_arranque": vals[0], "mejor_de_reinicios": max(vals),
                          "razon_1": vals[0] / opt if opt else 1.0,
                          "razon_r": max(vals) / opt if opt else 1.0,
                          "global_1": int(vals[0] == opt), "global_r": int(max(vals) == opt)})
    # Imagen de la reducción (cobertura pura): cota 1/2 de Fisher–Nemhauser–Wolsey
    for s in range(semillas):
        rng = random.Random(9000 + s)
        U = list(range(40))
        Ss = [set(rng.sample(U, rng.randint(2, 10))) for _ in range(10)]
        p = S.desde_cobertura(U, Ss, 3)
        _, opt, _ = A.backtracking(p)
        c, _ = A.coordenadas(p, S.OraculoSintetico(p), n0=p.n, max_iter=50, rng=rng,
                             muestra=list(range(p.n)))
        v = p.aciertos(c)
        filas.append({"p_rompe": "cobertura", "semilla": s, "optimo": opt, "un_arranque": v,
                      "mejor_de_reinicios": v, "razon_1": v / opt, "razon_r": v / opt,
                      "global_1": int(v == opt), "global_r": int(v == opt)})
    guardar_csv("e6_optimos_locales.csv", filas)

    resumen = []
    for pr in list(p_rompes) + ["cobertura"]:
        sub = [f for f in filas if f["p_rompe"] == pr]
        resumen.append({"p_rompe": pr,
                        "global_1_arranque_%": 100 * statistics.mean(f["global_1"] for f in sub),
                        f"global_{reinicios}_arranques_%": 100 * statistics.mean(f["global_r"] for f in sub),
                        "razon_media_1": statistics.mean(f["razon_1"] for f in sub),
                        "razon_minima_1": min(f["razon_1"] for f in sub)})
    guardar_csv("e6_optimos_locales_resumen.csv", resumen)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    etiquetas = [str(r["p_rompe"]) for r in resumen]
    x = list(range(len(resumen)))
    fig, ax = plt.subplots(figsize=(6.8, 4))
    w = 0.38
    ax.bar([i - w / 2 - 0.01 for i in x], [r["global_1_arranque_%"] for r in resumen], w,
           color=AZUL, label="1 arranque")
    ax.bar([i + w / 2 + 0.01 for i in x], [r[f"global_{reinicios}_arranques_%"] for r in resumen], w,
           color=NARANJA, label=f"mejor de {reinicios} arranques")
    ax.set_xticks(x, etiquetas)
    ax.set_ylim(0, 105)
    _ejes(ax, "Descenso por coordenadas: ¿llega al óptimo global?",
          "p_rompe (interacción entre ranuras)  ·  'cobertura' = imagen de la reducción",
          f"% de {semillas} instancias")
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "e6_optimos_locales.png"), dpi=150)
    plt.close(fig)
    return filas, resumen


# ─────────────────────────────────────────────────────────────────────
#  E7 · Variante con temperatura: |C| = 144 → 432
# ─────────────────────────────────────────────────────────────────────


def exp_temperatura(n=150, n0=2, I=3):
    filas = []
    for temp in (False, True):
        p = S.generar(n, semilla=21, con_temperatura=temp)
        _, a, st = A.backtracking(p)
        o = S.OraculoSintetico(p)
        A.successive_halving(p, o, n0=n0, rng=random.Random(0))
        filas.append({
            "temperatura": temp, "ks": "x".join(map(str, p.ks)), "C": p.tam_C,
            "nodos_peor_caso": A.nodos_peor_caso(p.ks), "nodos_medidos_bt": st["nodos"],
            "peor_caso_consultas_exacto": p.tam_C * n,
            "sh_consultas_sin_tope": A.costo_sh(p.tam_C, n0),
            "sh_consultas_con_tope_n": A.costo_sh(p.tam_C, n0, n),
            "sh_consultas_medidas": o.consultas,
            "coord_eval_por_pasada": sum(p.ks), "coord_cota_consultas": (1 + I * sum(p.ks)) * n0,
        })
    guardar_csv("e7_temperatura.csv", filas)
    return filas


# ─────────────────────────────────────────────────────────────────────
#  Resumen: constante ajustada, estabilidad de T/f y pendiente log-log
# ─────────────────────────────────────────────────────────────────────


def resumen_ajustes(r):
    """Una fila por (algoritmo, variable que crece). Si T(n) = Θ(f(n)), el
    cociente T_med/f debe ser casi constante (cv pequeño) y la pendiente
    log-log de lo medido debe parecerse a la de f."""
    casos = []
    e1 = r["e1"]
    for nombre, col in (("fuerza bruta", "t_fuerza_bruta"), ("backtracking peor caso", "t_bt_peor_caso"),
                        ("backtracking aleatorio", "t_bt_aleatorio")):
        casos.append((nombre, "n", [f["n"] for f in e1], [f[col] for f in e1],
                      [f["C"] * f["n"] for f in e1], "|C|·n"))
    e2 = r["e2"]
    casos.append(("backtracking peor caso", "|C| = 3^m", [f["C"] for f in e2],
                  [f["t_peor_caso"] for f in e2], [(f["nodos_teoricos"] + f["C"]) * f["n"] for f in e2],
                  "(N+|C|)·n"))
    e3 = r["e3"][0]
    casos.append(("successive halving", "|C| = 2^R", [f["C"] for f in e3], [f["t"] for f in e3],
                  [f["C"] * math.log2(f["C"]) for f in e3], "|C|·log2|C|"))
    e4 = r["e4"][0]
    casos.append(("coordenadas", "n0", [f["n0"] for f in e4], [f["t_mediana"] for f in e4],
                  [f["I"] * 14 * f["n0"] for f in e4], "I·Σk·n0"))
    filas = []
    for alg, var, xs, ts, fs, etiqueta in casos:
        coc = [t / f for t, f in zip(ts, fs)]
        filas.append({
            "algoritmo": alg, "crece": var, "f_teorica": etiqueta, "tamanos": len(xs),
            "rango": f"{xs[0]}–{xs[-1]}", "c_ajustada": ajustar(ts, fs),
            "cv_T_sobre_f": statistics.stdev(coc) / statistics.mean(coc),
            "pendiente_loglog_medida": pendiente_loglog(xs, ts),
            "pendiente_loglog_teorica": pendiente_loglog(xs, fs),
        })
    guardar_csv("resumen_ajustes.csv", filas)
    return filas


# ─────────────────────────────────────────────────────────────────────


def correr_todo(rapido=False):
    os.makedirs(SALIDA, exist_ok=True)
    t0 = time.perf_counter()
    if rapido:
        r = {
            "e1": exp_exacto_n(tamanos=(100, 200, 400, 800, 1600), reps=1),
            "e2": exp_exacto_m(ms=(2, 3, 4, 5, 6), semillas=2),
            "e3": exp_sh(Rs=(4, 5, 6, 7, 8), reps=1),
            "e4": exp_coordenadas(n0s=(25, 50, 100, 200, 400), reps=2, n=1000),
            "e5": exp_reparto(factores=(1, 4, 16), semillas=4),
            "e6": exp_optimos_locales(p_rompes=(0.0, 0.08), semillas=10),
            "e7": exp_temperatura(),
        }
    else:
        r = {
            "e1": exp_exacto_n(),
            "e2": exp_exacto_m(),
            "e3": exp_sh(),
            "e4": exp_coordenadas(),
            "e5": exp_reparto(),
            "e5t": exp_reparto(factores=(1, 2, 4, 8, 16, 32), semillas=15,
                               con_temperatura=True, sufijo="_temperatura"),
            "e6": exp_optimos_locales(),
            "e7": exp_temperatura(),
        }
    r["resumen"] = resumen_ajustes(r)
    print(f"Listo en {time.perf_counter() - t0:.0f} s. Resultados en {SALIDA}/")
    return r


if __name__ == "__main__":
    correr_todo(rapido=len(sys.argv) > 1 and sys.argv[1] == "rapido")
