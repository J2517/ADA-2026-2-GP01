"""
controles_g1.py — Casos de control de la segunda entrega · Grupo G01
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

Un comando por caso de control (semilla fija: espacio_g1.SEMILLA = 2026).
Cada caso imprime el resultado y guarda en evidencia/<caso>.json:
resultado, tiempo (s), traza y semilla.

    python controles_g1.py base             solución base de la 1ª entrega (sigue corriendo)
    python controles_g1.py backtracking     referencia exacta sobre las 32 768
    python controles_g1.py es               eliminación sucesiva: 280 376 consultas
    python controles_g1.py es-temperatura   ES + temperatura (98 304 configs): 841 428 consultas
    python controles_g1.py local            búsqueda local por coordenadas: una corrida sobre las 100
    python controles_g1.py contraejemplo    búsqueda local desde (A1, B1) se queda en 1; recocido sale
    python controles_g1.py local-vs-recocido   recocido simulado contra búsqueda local (30 inicios)
    python controles_g1.py ucb1-vs-uniforme    UCB1 contra reparto uniforme, 5 valores de B, 100 repeticiones
    python controles_g1.py todos            todos los anteriores

Opciones (se pueden combinar con cualquier caso):
    --datos ARCHIVO.json   usa otras instancias en vez de datos_visibles.json
                           (si no traen `split`: ≈ 53 % búsqueda, resto validación);
                           la evidencia va a evidencia/<ARCHIVO>/
    --rapido               menos repeticiones (UCB1: 10; recocido: 10 inicios)
    --regla 1              sustentación individual: regla 1 en la eliminación
                           sucesiva y en la búsqueda local
                           (python controles_g1.py es local --regla 1)

Cada ejecución guarda además el log completo de la consola en
<carpeta de evidencia>/log_<fecha>_<hora>.txt.

Ningún caso usa las 87 instancias de validación para buscar: solo se mide
en ellas la configuración ya elegida.
"""

import json
import os
import random
import statistics as st
import sys
import time

import algoritmos as A
import espacio_g1 as E
import sintetico as S
import variantes_g1 as V

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "evidencia")
SEMILLA = E.SEMILLA
REGLA = 0          # sustentación individual: --regla 1 (0 = lo entregado)


def _guardar(caso, datos):
    datos = {"datos": os.path.basename(E.RUTA_DATOS), **datos}
    os.makedirs(DIR, exist_ok=True)
    ruta = os.path.join(DIR, f"{caso}.json")
    with open(ruta, "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1, default=list)
    print(f"  → evidencia: {os.path.relpath(ruta)}")
    return datos


def _medir(p_b, p_v, c):
    return {"config": E.a_dict(c), "etiqueta": E.etiqueta(c),
            "aciertos_busqueda": p_b.aciertos(c), "precision_busqueda": p_b.precision(c),
            "precision_validacion": round(p_v.precision(c), 4)}


# ─────────────────────────────────────────────────────────────────────


def caso_base():
    """La solución base de la primera entrega (busqueda.py, fases 0–3) sobre
    la caja simulada, con la misma interfaz que el oráculo real."""
    import busqueda as Bq
    import registro as R
    p_b, p_v = E.oraculo_simulado()
    busq, val = E.cargar_particiones()
    o = E.OraculoDict(p_b, p_v)
    t0 = time.perf_counter()
    reg = R.Registro(o, busq, verbose=False)
    base, tabla = Bq.cribado(reg, E.K)
    cand, _ = Bq.podar(tabla, conservar=3)
    ini = Bq.inicio_desde_cribado(tabla)
    cfg, p, _, _ = Bq.ascenso(reg, ini, cand)
    cfg, p, pasadas, conv = Bq.ascenso(reg, cfg, Bq.todas_las_opciones(E.K), fase="3-verificacion")
    seg = time.perf_counter() - t0
    c = tuple(cfg[r] for r in E.RANURAS)
    res = {"caso": "base", "semilla": SEMILLA, "segundos": round(seg, 3),
           "resultado": {**_medir(p_b, p_v, c), "evaluaciones": len(reg.filas),
                         "consultas": reg.consultas, "optimo_local_1opt": conv,
                         "precision_sin_instrucciones": base.precision},
           "traza": [{"n": f["n"], "fase": f["fase"], "config": f["config"],
                      "precision": f["precision"], "familias": dict(f["familias"])}
                     for f in reg.filas]}
    print(f"Solución base: {E.etiqueta(c)}  precisión {p:.0%}  "
          f"({len(reg.filas)} evaluaciones, {reg.consultas} consultas, 1-opt={conv}, {seg:.2f}s)")
    return _guardar("base", res)


def caso_backtracking():
    p_b, p_v = E.oraculo_simulado()
    t0 = time.perf_counter()
    c, a, stt = A.backtracking(p_b)
    seg = time.perf_counter() - t0
    res = {"caso": "backtracking", "semilla": SEMILLA, "segundos": round(seg, 4),
           "resultado": {**_medir(p_b, p_v, c), "tam_C": p_b.tam_C, "n": p_b.n},
           "traza": stt}
    print(f"Backtracking (referencia exacta): {E.etiqueta(c)}  {a}/{p_b.n} aciertos  "
          f"nodos {stt['nodos']} de {stt['nodos_peor_caso']}  podados {stt['podados']}  {seg:.3f}s")
    return _guardar("backtracking", res)


def _caso_es(con_temperatura):
    nombre = ("es-temperatura" if con_temperatura else "es") + (f"_regla{REGLA}" if REGLA else "")
    p_b, p_v = E.oraculo_simulado(con_temperatura=con_temperatura)
    caja = E.caja_simulada(p_b)
    t0 = time.perf_counter()
    c, stt = V.eliminacion_sucesiva(p_b, caja, n0=1, rng=random.Random(SEMILLA), regla=REGLA)
    seg = time.perf_counter() - t0
    esperado = V.costo_eliminacion_sucesiva(p_b.tam_C, 1, p_b.n)
    _, opt, _ = A.backtracking(p_b)
    res = {"caso": nombre, "semilla": SEMILLA, "segundos": round(seg, 3),
           "resultado": {**_medir(p_b, p_v, c), "tam_C": p_b.tam_C, "n0": 1, "n": p_b.n,
                         "consultas": caja.consultas, "consultas_formula": esperado,
                         "optimo_backtracking": opt, "regla": REGLA,
                         **{k: v for k, v in stt.items() if k not in ("rondas", "consultas", "regla")}},
           "traza": stt["rondas"]}
    print(f"Eliminación sucesiva |C| = {p_b.tam_C}, n0 = 1, n = {p_b.n}"
          + (f"   · regla {REGLA}" if REGLA else ""))
    print(f"  {'r':>2} {'|C_r|':>6} {'n_r':>4} {'consultas':>9} {'acumulado':>9}")
    for x in stt["rondas"]:
        print(f"  {x['ronda']:>2} {x['candidatos']:>6} {x['n_r']:>4} {x['consultas']:>9} {x['acumulado']:>9}")
    if REGLA == 1:
        g = stt["ganadora_rondas"]
        print(f"  regla 1: la última ronda dejó {E.etiqueta(g)} con {stt['aciertos_ganadora_rondas']}/{p_b.n}")
        for x in stt["cambios"]:
            print(f"  regla 1: {E.RANURAS[x['ranura']]} {x['de']} → {x['a']}:"
                  f" {x['aciertos_antes']}/{p_b.n} → {x['aciertos_despues']}/{p_b.n}  (aceptado)")
        print(f"  regla 1: ningún otro cambio de una ranura sube la precisión")
    print(f"  TOTAL {caja.consultas} consultas" + ("" if REGLA else f" (fórmula {esperado})")
          + f"  ganadora {E.etiqueta(c)}"
          f"  {p_b.aciertos(c)}/{p_b.n} (óptimo {opt})  validación {p_v.precision(c):.1%}  {seg:.2f}s")
    print(f"  Configuración elegida: {E.a_dict(c)}")
    print(f"  Precisión sobre las {p_b.n} instancias de búsqueda: {p_b.aciertos(c)}/{p_b.n} = {p_b.precision(c):.1%}")
    if not REGLA:
        assert caja.consultas == esperado
    return _guardar(nombre, res)


def caso_es():
    return _caso_es(False)


def caso_es_temperatura():
    return _caso_es(True)


def caso_local():
    """Una corrida de la búsqueda local por coordenadas sobre las 100
    instancias de búsqueda, desde el primer inicio al azar de
    `local-vs-recocido` (semilla 2026). Con --regla 1 usa la regla 1."""
    p_b, p_v = E.oraculo_simulado()
    _, opt, _ = A.backtracking(p_b)
    ini = tuple(random.Random(SEMILLA).randrange(E.K) for _ in E.RANURAS)
    caja = S.OraculoSintetico(p_b)
    t0 = time.perf_counter()
    c, stt = V.coordenadas(p_b, caja, inicio=ini, regla=REGLA)
    seg = time.perf_counter() - t0
    nombre = "local" + (f"_regla{REGLA}" if REGLA else "")
    res = {"caso": nombre, "semilla": SEMILLA, "segundos": round(seg, 4),
           "resultado": {**_medir(p_b, p_v, c), "inicio": E.etiqueta(ini), "consultas": caja.consultas,
                         "pasadas": stt["pasadas"], "convergio": stt["convergio"],
                         "optimo_backtracking": opt, "regla": REGLA},
           "traza": stt}
    print(f"Búsqueda local por coordenadas desde {E.etiqueta(ini)}, n = {p_b.n}"
          + (f"   · regla {REGLA}" if REGLA else ""))
    if REGLA == 1:
        for x in stt["cambios_fin_de_pasada"]:
            print(f"  regla 1: fin de la pasada {x['pasada']}: {E.RANURAS[x['ranura']]} {x['de']} → {x['a']}:"
                  f" {x['aciertos_antes']}/{p_b.n} → {x['aciertos_despues']}/{p_b.n}  (aceptado)")
        print(f"  regla 1: al terminar la última pasada, ningún índice nuevo en ninguna ranura sube la precisión")
    print(f"  ganadora {E.etiqueta(c)}  {p_b.aciertos(c)}/{p_b.n} (óptimo {opt})  {stt['pasadas']} pasada(s)"
          f"  {caja.consultas} consultas  validación {p_v.precision(c):.1%}  {seg:.3f}s")
    print(f"  Configuración elegida: {E.a_dict(c)}")
    print(f"  Precisión sobre las {p_b.n} instancias de búsqueda: {p_b.aciertos(c)}/{p_b.n} = {p_b.precision(c):.1%}")
    return _guardar(nombre, res)


def caso_contraejemplo():
    """Dos ranuras A y B con dos opciones. f(A1,B1) = 1, f(A2,B1) = f(A1,B2) = 0,
    f(A2,B2) = 2. Desde (A1,B1) ningún cambio de UNA ranura mejora: la
    búsqueda local se queda en 1. El recocido acepta bajar a 0 y llega a 2."""
    p = S.trampa_optimo_local(g=2, h=1)
    tabla = {f"(A{a + 1},B{b + 1})": p.aciertos((a, b)) for a in range(2) for b in range(2)}
    t0 = time.perf_counter()
    c_l, st_l = V.coordenadas(p, S.OraculoSintetico(p), inicio=(0, 0))
    t_l = time.perf_counter() - t0
    t0 = time.perf_counter()
    c_r, st_r = V.recocido_simulado(p, S.OraculoSintetico(p), inicio=(0, 0), iteraciones=50,
                                    T0=2.0, alfa=0.95, rng=random.Random(SEMILLA))
    t_r = time.perf_counter() - t0
    _, opt, _ = A.backtracking(p)
    nom = lambda c: f"(A{c[0] + 1},B{c[1] + 1})"
    res = {"caso": "contraejemplo", "semilla": SEMILLA,
           "resultado": {"tabla_f": tabla, "busqueda_local": {"final": nom(c_l), "valor": p.aciertos(c_l),
                                                              "convergio": st_l["convergio"],
                                                              "segundos": round(t_l, 5)},
                         "recocido": {"final": nom(c_r), "valor": p.aciertos(c_r),
                                      "aceptadas_peores": st_r["aceptadas_peores"],
                                      "segundos": round(t_r, 5)},
                         "optimo": opt},
           "traza": {"recocido": [{**x, "propuesta": nom(x["propuesta"]), "actual": nom(x["actual"])}
                                  for x in st_r["traza"][:15]]}}
    print("Contraejemplo de la búsqueda local:", tabla)
    print(f"  búsqueda local desde (A1,B1) → {nom(c_l)} con valor {p.aciertos(c_l)} (convergió: {st_l['convergio']})")
    print(f"  recocido simulado desde (A1,B1) → {nom(c_r)} con valor {p.aciertos(c_r)} "
          f"(aceptó {st_r['aceptadas_peores']} pasos peores)   óptimo = {opt}")
    assert p.aciertos(c_l) == 1 and p.aciertos(c_r) == opt == 2
    return _guardar("contraejemplo", res)


def caso_local_vs_recocido(inicios=30, iteraciones=400):
    p_b, p_v = E.oraculo_simulado()
    _, opt, _ = A.backtracking(p_b)
    rng0 = random.Random(SEMILLA)
    filas = []
    t0 = time.perf_counter()
    for k in range(inicios):
        ini = tuple(rng0.randrange(E.K) for _ in E.RANURAS)
        cl = S.OraculoSintetico(p_b)
        c_l, s_l = V.coordenadas(p_b, cl, inicio=ini)
        cr = S.OraculoSintetico(p_b)
        c_r, s_r = V.recocido_simulado(p_b, cr, inicio=ini, iteraciones=iteraciones,
                                       rng=random.Random(SEMILLA + k))
        filas.append({"inicio": E.etiqueta(ini),
                      "local_aciertos": p_b.aciertos(c_l), "local_consultas": cl.consultas,
                      "local_validacion": round(p_v.precision(c_l), 4),
                      "recocido_aciertos": p_b.aciertos(c_r), "recocido_consultas": cr.consultas,
                      "recocido_validacion": round(p_v.precision(c_r), 4)})
    seg = time.perf_counter() - t0

    def resumen(clave):
        xs = [f[clave] for f in filas]
        return {"media": round(st.mean(xs), 3), "desv": round(st.pstdev(xs), 3), "min": min(xs), "max": max(xs)}

    res = {"caso": "local-vs-recocido", "semilla": SEMILLA, "segundos": round(seg, 2),
           "resultado": {"optimo_backtracking": opt, "inicios": inicios, "iteraciones_recocido": iteraciones,
                         "local_aciertos": resumen("local_aciertos"),
                         "recocido_aciertos": resumen("recocido_aciertos"),
                         "local_consultas": resumen("local_consultas"),
                         "recocido_consultas": resumen("recocido_consultas"),
                         "local_llega_al_optimo": sum(f["local_aciertos"] == opt for f in filas),
                         "recocido_llega_al_optimo": sum(f["recocido_aciertos"] == opt for f in filas)},
           "traza": filas}
    r = res["resultado"]
    print(f"Búsqueda local vs recocido simulado ({inicios} inicios al azar, |C| = 32 768, óptimo {opt}):")
    print(f"  local:    aciertos {r['local_aciertos']}  consultas {r['local_consultas']['media']:.0f}  "
          f"óptimo en {r['local_llega_al_optimo']}/{inicios}")
    print(f"  recocido: aciertos {r['recocido_aciertos']}  consultas {r['recocido_consultas']['media']:.0f}  "
          f"óptimo en {r['recocido_llega_al_optimo']}/{inicios}   ({seg:.1f}s)")
    return _guardar("local-vs-recocido", res)


def caso_ucb1_vs_uniforme(factores=(1, 2, 4, 8, 16), repeticiones=100):
    p_b, p_v = E.oraculo_simulado()
    K, n = p_b.tam_C, p_b.n
    t0 = time.perf_counter()
    M = V.mascaras(p_b)
    configs = list(p_b.configuraciones())
    t_mask = time.perf_counter() - t0
    opt = max(bin(m).count("1") for m in M)
    filas = []
    print(f"UCB1 vs reparto uniforme  (K = {K}, n = {n}, óptimo {opt}/{n}, {repeticiones} repeticiones)")
    print(f"  {'B':>8} {'B/K':>4} | {'uniforme':>18} | {'UCB1':>18} | {'s unif':>7} {'s ucb1':>7}")
    for f in factores:
        B = f * K
        pu, pc, vu, vc, tu, tc = [], [], [], [], 0.0, 0.0
        for rep in range(repeticiones):
            a = time.perf_counter()
            ju, su = V.reparto_uniforme(M, n, B, random.Random(SEMILLA * 1000 + rep))
            tu += time.perf_counter() - a
            a = time.perf_counter()
            jc, sc = V.ucb1(M, n, B, random.Random(SEMILLA * 1000 + rep))
            tc += time.perf_counter() - a
            assert su["consultas"] <= B and sc["consultas"] == B
            pu.append(V.precision_de(M[ju], n)); pc.append(V.precision_de(M[jc], n))
            vu.append(p_v.precision(configs[ju])); vc.append(p_v.precision(configs[jc]))
        fila = {"B": B, "B_sobre_K": f,
                "uniforme_media": round(st.mean(pu), 4), "uniforme_desv": round(st.pstdev(pu), 4),
                "ucb1_media": round(st.mean(pc), 4), "ucb1_desv": round(st.pstdev(pc), 4),
                "uniforme_validacion": round(st.mean(vu), 4), "ucb1_validacion": round(st.mean(vc), 4),
                "ucb1_gana": sum(c > u for c, u in zip(pc, pu)), "empates": sum(c == u for c, u in zip(pc, pu)),
                "seg_uniforme": round(tu / repeticiones, 4), "seg_ucb1": round(tc / repeticiones, 4)}
        filas.append(fila)
        print(f"  {B:>8} {f:>4} | {fila['uniforme_media']:6.1%} ± {fila['uniforme_desv']:5.1%}    | "
              f"{fila['ucb1_media']:6.1%} ± {fila['ucb1_desv']:5.1%}    | {fila['seg_uniforme']:7.3f} {fila['seg_ucb1']:7.3f}")
    res = {"caso": "ucb1-vs-uniforme", "semilla": SEMILLA,
           "segundos": round(time.perf_counter() - t0, 2), "segundos_mascaras": round(t_mask, 2),
           "resultado": {"K": K, "n": n, "optimo": opt / n, "repeticiones": repeticiones},
           "traza": filas}
    return _guardar("ucb1-vs-uniforme", res)


CASOS = {
    "base": caso_base,
    "backtracking": caso_backtracking,
    "es": caso_es,
    "es-temperatura": caso_es_temperatura,
    "local": caso_local,
    "contraejemplo": caso_contraejemplo,
    "local-vs-recocido": caso_local_vs_recocido,
    "ucb1-vs-uniforme": caso_ucb1_vs_uniforme,
}


class _Tee:
    """Escribe a la consola y al archivo de log a la vez."""
    def __init__(self, *flujos):
        self.flujos = flujos

    def write(self, texto):
        for f in self.flujos:
            f.write(texto)
            f.flush()

    def flush(self):
        for f in self.flujos:
            f.flush()


def main(argv):
    global DIR, REGLA
    try:                                  # Windows: consola/redirección en cp1252
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    args, rapido = list(argv), False
    if "--rapido" in args:
        args.remove("--rapido")
        rapido = True
    if "--regla" in args:
        i = args.index("--regla")
        if i + 1 >= len(args) or args[i + 1] != "1":
            sys.exit("uso: --regla 1   (solo existe la regla 1, sobre `es` y `local`)")
        REGLA = int(args.pop(i + 1))
        args.pop(i)
    if "--datos" in args:
        i = args.index("--datos")
        if i + 1 >= len(args):
            sys.exit("uso: --datos ARCHIVO.json")
        ruta = args.pop(i + 1)
        args.pop(i)
        if not os.path.isfile(ruta):
            sys.exit(f"no existe el archivo de datos: {ruta}")
        E.usar_datos(ruta)
        DIR = os.path.join(DIR, os.path.splitext(os.path.basename(ruta))[0])
    pedidos = args or ["todos"]
    if pedidos == ["todos"]:
        pedidos = list(CASOS)
    for nombre in pedidos:
        if nombre not in CASOS:
            sys.exit(f"caso desconocido: {nombre}. Opciones: {', '.join(CASOS)} o todos")

    os.makedirs(DIR, exist_ok=True)
    base_log = os.path.join(DIR, time.strftime("log_%Y%m%d_%H%M%S") + (f"_regla{REGLA}" if REGLA else ""))
    ruta_log, k = base_log + ".txt", 2
    while os.path.exists(ruta_log):       # dos corridas en el mismo segundo
        ruta_log, k = f"{base_log}_{k}.txt", k + 1
    with open(ruta_log, "w", encoding="utf-8") as log:
        consola = sys.stdout
        sys.stdout = _Tee(consola, log)
        try:
            busq, val = E.cargar_particiones()
            print(f"Proyecto Oráculo · G01 · controles G1 · {time.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"datos: {E.RUTA_DATOS}  ({len(busq)} búsqueda + {len(val)} validación)")
            print(f"semilla: {SEMILLA}   casos: {', '.join(pedidos)}" + ("   [rápido]" if rapido else "")
                  + (f"   [regla {REGLA}]" if REGLA else ""))
            t0 = time.perf_counter()
            for nombre in pedidos:
                print(f"\n══ {nombre} ══")
                if rapido and nombre == "ucb1-vs-uniforme":
                    CASOS[nombre](repeticiones=10)
                elif rapido and nombre == "local-vs-recocido":
                    CASOS[nombre](inicios=10)
                else:
                    CASOS[nombre]()
            print(f"\nTotal: {time.perf_counter() - t0:.1f} s")
            print(f"log: {os.path.relpath(ruta_log)}")
        finally:
            sys.stdout = consola


if __name__ == "__main__":
    main(sys.argv[1:])
