"""
mediciones_g1.py — Tiempo de cada pieza nueva en (al menos) cinco tamaños,
contrastado con su T(n) · Grupo G01 · Segunda entrega

    python mediciones_g1.py          → evidencia/mediciones.csv y evidencia/med_*.png

Para cada pieza se mide el tiempo (mediana de 3 corridas, semilla fija) y
la cantidad que cuenta su T(n). Se ajusta t ≈ c·T(n) por mínimos cuadrados
(c = Σ t·T / Σ T²) y se reporta la razón t/T en cada tamaño: si T(n) es la
función correcta, esa razón se mantiene casi constante.

    pieza                 tamaño que crece            T(n) (deducida en el informe)
    eliminación sucesiva  |C| = 8^m, m = 1..5         Σ_r |C_r|·min(2^r, n) consultas, ·m por consulta
    ES + temperatura      |C| = 3·8^m, m = 1..5       ídem
    búsqueda local        m = 1..5 (Σk = 8m)          ≤ (1 + I·Σk)·n consultas, ·m por consulta
    recocido simulado     iteraciones I = 50..1600    ≤ (1 + I)·n consultas, ·m por consulta
    reparto uniforme      B = K..16K                  Θ(B) consultas de O(1)
    UCB1                  B = K..16K                  O(K + B·G) operaciones
"""

import csv
import os
import sys
import random
import statistics as st
import time

import espacio_g1 as E
import sintetico as S
import variantes_g1 as V

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidencia")
SEMILLA = E.SEMILLA


def _sub(p, m):
    """El mismo catálogo y las mismas instancias, con solo las m primeras
    ranuras (más la temperatura si p la tiene)."""
    idx = list(range(m)) + ([p.m - 1] if p.temperatura else [])
    return S.Problema(tuple(p.ks[i] for i in idx), [p.cubre[i] for i in idx],
                      [p.rompe[i] for i in idx], p.reglas, p.temperatura, p.semilla_ruido, p.dist)


def _cron(fn, reps=3):
    ts, out = [], None
    for _ in range(reps):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return st.median(ts), out


def _filas(pieza, variable, xs, ts, Ts, extra=None):
    c = sum(t * T for t, T in zip(ts, Ts)) / sum(T * T for T in Ts)
    filas = []
    for k, (x, t, T) in enumerate(zip(xs, ts, Ts)):
        f = {"pieza": pieza, "variable": variable, "tamano": x, "segundos": round(t, 6),
             "T": T, "c_ajustada": c, "t_sobre_T": t / T, "prediccion_cT": c * T}
        if extra:
            f.update(extra[k])
        filas.append(f)
    return filas


def medir_es(con_temperatura):
    p, _ = E.oraculo_simulado(con_temperatura=con_temperatura)
    xs, ts, Ts, extra = [], [], [], []
    for m in range(1, 6):
        q = _sub(p, m)
        def corrida():
            caja = S.OraculoSintetico(q)
            V.eliminacion_sucesiva(q, caja, n0=1, rng=random.Random(SEMILLA))
            return caja.consultas
        t, consultas = _cron(corrida)
        formula = V.costo_eliminacion_sucesiva(q.tam_C, 1, q.n)
        assert consultas == formula
        xs.append(q.tam_C); ts.append(t); Ts.append(formula * q.m)
        extra.append({"consultas": consultas, "consultas_formula": formula})
    nombre = "es_temperatura" if con_temperatura else "eliminacion_sucesiva"
    return _filas(nombre, "|C|", xs, ts, Ts, extra)


def medir_coordenadas(I=10):
    p, _ = E.oraculo_simulado()
    rng0 = random.Random(SEMILLA)
    xs, ts, Ts, extra = [], [], [], []
    for m in range(1, 6):
        q = _sub(p, m)
        ini = tuple(rng0.randrange(k) for k in q.ks)
        def corrida():
            caja = S.OraculoSintetico(q)
            _, s = V.coordenadas(q, caja, inicio=ini, max_iter=I)
            return caja.consultas, s["pasadas"]
        t, (consultas, pasadas) = _cron(corrida)
        cota = (1 + pasadas * sum(q.ks)) * q.n
        assert consultas <= cota
        xs.append(m); ts.append(t); Ts.append(consultas * q.m)
        extra.append({"consultas": consultas, "cota_consultas": cota, "pasadas": pasadas})
    return _filas("busqueda_local", "m", xs, ts, Ts, extra)


def medir_recocido():
    p, _ = E.oraculo_simulado()
    xs, ts, Ts, extra = [], [], [], []
    for I in (50, 100, 200, 400, 800, 1600):
        def corrida():
            caja = S.OraculoSintetico(p)
            _, s = V.recocido_simulado(p, caja, inicio=(0,) * 5, iteraciones=I,
                                       alfa=0.995, rng=random.Random(SEMILLA))
            return caja.consultas
        t, consultas = _cron(corrida)
        cota = (1 + I) * p.n
        assert consultas <= cota
        xs.append(I); ts.append(t); Ts.append(consultas * p.m + I)
        extra.append({"consultas": consultas, "cota_consultas": cota})
    return _filas("recocido_simulado", "I", xs, ts, Ts, extra)


def medir_repartos():
    p, _ = E.oraculo_simulado()
    M = V.mascaras(p)
    K, n = len(M), p.n
    filas = []
    for nombre, fn in (("reparto_uniforme", V.reparto_uniforme), ("ucb1", V.ucb1)):
        xs, ts, Ts, extra = [], [], [], []
        for f in (1, 2, 4, 8, 16):
            B = f * K
            t, (_, s) = _cron(lambda: fn(M, n, B, random.Random(SEMILLA)))
            if nombre == "ucb1":
                T = s["operaciones"]            # K + Σ_t G_t (G_t ≤ G_max)
            else:
                T = B
            xs.append(B); ts.append(t); Ts.append(T)
            extra.append({"consultas": s["consultas"],
                          **({"G_max": s["grupos_max"], "cota_K_mas_BG": K + (B - K) * s["grupos_max"]}
                             if nombre == "ucb1" else {})})
        filas += _filas(nombre, "B", xs, ts, Ts, extra)
    return filas


def graficar(filas):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (sin matplotlib: solo CSV)")
        return
    for pieza in dict.fromkeys(f["pieza"] for f in filas):
        fs = [f for f in filas if f["pieza"] == pieza]
        fig, ax = plt.subplots(figsize=(5.2, 3.6))
        xs = [f["tamano"] for f in fs]
        ax.plot(xs, [f["segundos"] for f in fs], "o", color="#1f5fa8", label="medido")
        ax.plot(xs, [f["prediccion_cT"] for f in fs], "-", color="#444444", label="c·T(n) ajustada")
        if fs[0]["variable"] in ("|C|", "B", "I"):
            ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel(fs[0]["variable"]); ax.set_ylabel("segundos")
        ax.set_title(pieza.replace("_", " "))
        ax.grid(alpha=0.3); ax.legend(frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(DIR, f"med_{pieza}.png"), dpi=130)
        plt.close(fig)


def main():
    try:                                  # Windows: consola/redirección en cp1252
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    os.makedirs(DIR, exist_ok=True)
    filas = []
    for nombre, fn in (("eliminación sucesiva", lambda: medir_es(False)),
                       ("ES + temperatura", lambda: medir_es(True)),
                       ("búsqueda local", medir_coordenadas),
                       ("recocido simulado", medir_recocido),
                       ("reparto uniforme y UCB1", medir_repartos)):
        print(f"midiendo {nombre} …")
        filas += fn()
    campos = sorted({k for f in filas for k in f}, key=lambda k: (k not in (
        "pieza", "variable", "tamano", "segundos", "T", "t_sobre_T", "c_ajustada", "prediccion_cT"), k))
    ruta = os.path.join(DIR, "mediciones.csv")
    with open(ruta, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=campos)
        w.writeheader()
        w.writerows(filas)
    graficar(filas)
    print(f"\n{'pieza':<22} {'tamaño':>9} {'seg':>9} {'T(n)':>12} {'t/T':>10}")
    for f in filas:
        print(f"{f['pieza']:<22} {f['tamano']:>9} {f['segundos']:>9.4f} {f['T']:>12} {f['t_sobre_T']:>10.2e}")
    print(f"→ {os.path.relpath(ruta)} y evidencia/med_*.png")


if __name__ == "__main__":
    main()
