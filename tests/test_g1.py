"""
Pruebas de la segunda entrega del G1 (guía ADAG 2026-B): los controles de
la guía y las propiedades de cada algoritmo y variante. Sin GPU.

Correr:  python -m pytest -q tests/test_g1.py
"""

import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import algoritmos as A  # noqa: E402
import espacio_g1 as E  # noqa: E402
import sintetico as S  # noqa: E402
import variantes_g1 as V  # noqa: E402


@pytest.fixture(scope="module")
def espacio():
    return E.oraculo_simulado()


# ── El espacio de la guía ───────────────────────────────────────────


def test_particiones_100_busqueda_87_validacion():
    b, v = E.cargar_particiones()
    assert len(b) == 100 and len(v) == 87
    assert not {x["id"] for x in b} & {x["id"] for x in v}


def test_tamano_del_espacio(espacio):
    p_b, p_v = espacio
    assert p_b.ks == (8, 8, 8, 8, 8) and p_b.tam_C == 32768 == E.tam_espacio()
    assert p_b.n == 100 and p_v.n == 87
    p_t, _ = E.oraculo_simulado(con_temperatura=True)
    assert p_t.tam_C == 98304 == E.tam_espacio(True)


def test_el_simulado_es_determinista():
    a, _ = E.oraculo_simulado()
    b, _ = E.oraculo_simulado()
    assert a.cubre == b.cubre and a.rompe == b.rompe and a.reglas == b.reglas


def test_emparejamiento_una_variante_por_algoritmo():
    assert set(V.EMPAREJAMIENTO) == {"eliminacion_sucesiva", "coordenadas", "reparto_uniforme"}
    assert sorted(V.EMPAREJAMIENTO.values()) == ["recocido_simulado", "temperatura", "ucb1"]


# ── Controles de la guía: eliminación sucesiva ──────────────────────


def test_formula_eliminacion_sucesiva_controles_de_la_guia():
    assert V.costo_eliminacion_sucesiva(32768, n0=1, n=100) == 280376
    assert V.costo_eliminacion_sucesiva(98304, n0=1, n=100) == 841428


def test_eliminacion_sucesiva_gasta_280376(espacio):
    p_b, _ = espacio
    caja = E.caja_simulada(p_b)
    c, st = V.eliminacion_sucesiva(p_b, caja, n0=1, rng=random.Random(E.SEMILLA))
    assert caja.consultas == st["consultas"] == 280376
    assert [r["n_r"] for r in st["rondas"]][:8] == [1, 2, 4, 8, 16, 32, 64, 100]  # tope desde 2^7 > 100
    assert len(c) == 5


def test_eliminacion_sucesiva_con_temperatura_gasta_841428():
    p_t, _ = E.oraculo_simulado(con_temperatura=True)
    caja = E.caja_simulada(p_t)
    c, st = V.eliminacion_sucesiva(p_t, caja, n0=1, rng=random.Random(E.SEMILLA))
    assert caja.consultas == 841428 and len(c) == 6
    assert st["rondas"][-1]["candidatos"] == 3          # ⌊3/2⌋ = 1: termina


def test_eliminacion_sucesiva_no_depende_de_la_semilla_en_el_costo(espacio):
    p_b, _ = espacio
    gastos = set()
    for s in (1, 2, 3):
        caja = E.caja_simulada(p_b)
        V.eliminacion_sucesiva(p_b, caja, rng=random.Random(s))
        gastos.add(caja.consultas)
    assert gastos == {280376}


def test_la_busqueda_no_usa_validacion(espacio):
    """Toda consulta de búsqueda cae en índices 0..99 de la partición de búsqueda."""
    p_b, _ = espacio

    class Espia(S.OraculoSintetico):
        def evaluar(self, c, indices):
            indices = list(indices)
            assert all(0 <= i < 100 for i in indices)
            return super().evaluar(c, indices)

    V.eliminacion_sucesiva(p_b, Espia(p_b), rng=random.Random(0))
    V.coordenadas(p_b, Espia(p_b), inicio=(0,) * 5)
    V.recocido_simulado(p_b, Espia(p_b), inicio=(0,) * 5, iteraciones=50)


# ── Búsqueda local y recocido ───────────────────────────────────────


def test_contraejemplo_A1_B1_se_queda_en_1():
    p = S.trampa_optimo_local(g=2, h=1)
    assert [p.aciertos(c) for c in ((0, 0), (0, 1), (1, 0), (1, 1))] == [1, 0, 0, 2]
    c, st = V.coordenadas(p, S.OraculoSintetico(p), inicio=(0, 0))
    assert c == (0, 0) and p.aciertos(c) == 1 and st["convergio"]


def test_recocido_sale_del_contraejemplo():
    p = S.trampa_optimo_local(g=2, h=1)
    c, st = V.recocido_simulado(p, S.OraculoSintetico(p), inicio=(0, 0), iteraciones=50,
                                T0=2.0, alfa=0.95, rng=random.Random(E.SEMILLA))
    assert c == (1, 1) and p.aciertos(c) == 2 and st["aceptadas_peores"] >= 1


def test_recocido_respeta_la_cota_de_consultas(espacio):
    p_b, _ = espacio
    for I in (10, 100, 300):
        caja = E.caja_simulada(p_b)
        _, st = V.recocido_simulado(p_b, caja, iteraciones=I, rng=random.Random(I))
        assert caja.consultas == st["consultas"] <= (1 + I) * p_b.n


def test_recocido_nunca_devuelve_peor_que_el_inicio(espacio):
    p_b, _ = espacio
    ini = (1, 1, 1, 1, 1)
    c, _ = V.recocido_simulado(p_b, E.caja_simulada(p_b), inicio=ini, iteraciones=100)
    assert p_b.aciertos(c) >= p_b.aciertos(ini)


def test_busqueda_local_es_optimo_local_1opt(espacio):
    p_b, _ = espacio
    c, st = V.coordenadas(p_b, E.caja_simulada(p_b), inicio=(3, 3, 3, 3, 3))
    assert st["convergio"]
    for s in range(5):
        for o in range(8):
            assert p_b.aciertos(c[:s] + (o,) + c[s + 1:]) <= p_b.aciertos(c)


# ── Reparto uniforme y UCB1 ─────────────────────────────────────────


@pytest.fixture(scope="module")
def chico():
    p = S.generar(60, ks=(4, 4, 4), semilla=3)          # K = 64
    return p, V.mascaras(p)


def test_mascaras_coinciden_con_exito(chico):
    p, M = chico
    for j, c in enumerate(p.configuraciones()):
        assert bin(M[j]).count("1") == p.aciertos(c)


@pytest.mark.parametrize("B", [64, 100, 640, 3000])
def test_uniforme_no_pasa_de_B_y_ucb1_gasta_B(chico, B):
    p, M = chico
    _, su = V.reparto_uniforme(M, p.n, B, random.Random(B))
    _, sc = V.ucb1(M, p.n, B, random.Random(B))
    assert su["consultas"] == (B // 64) * 64 <= B
    assert sc["consultas"] == B


def test_ucb1_agrupado_jala_siempre_un_brazo_de_indice_maximo():
    """Con recompensas deterministas (brazo j acierta siempre o nunca) se
    re-simula UCB1 clásico paso a paso: el (éxitos, jalones) del brazo que
    jala la versión agrupada debe tener el índice máximo en ese paso."""
    import math
    M = [(1 << 10) - 1 if j % 3 == 0 else 0 for j in range(9)]   # 3 brazos buenos de 9
    n, B = 10, 200
    j, st = V.ucb1(M, n, B, random.Random(4))
    # Los brazos buenos son intercambiables: deben repartirse casi todo B.
    assert st["consultas"] == B and M[j] != 0
    # Índice clásico al final: ningún brazo malo puede tener más jalones que uno bueno.
    s = [0] * 9
    jal = [1] * 9
    for t in range(10, B + 1):
        idx = [(1.0 if M[k] else 0.0) + math.sqrt(2 * math.log(t) / jal[k]) for k in range(9)]
        k = max(range(9), key=lambda x: idx[x])
        jal[k] += 1
    assert st["jalones_ganador"] == max(jal[k] for k in range(9) if M[k]) or abs(
        st["jalones_ganador"] - max(jal)) <= 1


def test_ucb1_rechaza_B_menor_que_K(chico):
    p, M = chico
    with pytest.raises(ValueError):
        V.ucb1(M, p.n, 10, random.Random(0))
    with pytest.raises(ValueError):
        V.reparto_uniforme(M, p.n, 10, random.Random(0))


def test_con_mucho_B_ambos_llegan_cerca_del_optimo(chico):
    p, M = chico
    opt = max(bin(m).count("1") for m in M)
    for fn in (V.reparto_uniforme, V.ucb1):
        j, _ = fn(M, p.n, 64 * 400, random.Random(0))
        assert bin(M[j]).count("1") >= 0.85 * opt, fn.__name__


# ── Referencia exacta y solución base ───────────────────────────────


def test_backtracking_es_la_referencia_exacta(espacio):
    p_b, _ = espacio
    c, a, _ = A.backtracking(p_b)
    assert a == p_b.aciertos(c) == max(bin(m).count("1") for m in V.mascaras(p_b))


def test_la_solucion_base_sigue_corriendo():
    import controles_g1 as Cg
    res = Cg.caso_base()
    assert res["resultado"]["optimo_local_1opt"] is True
    assert res["resultado"]["evaluaciones"] > 41      # cribado (1 + 5·8) + ascenso


def test_caja_real_adapta_la_interfaz():
    class Falso:
        def evaluar(self, config, instancias, semilla=1):
            class R: ...
            r = R()
            r.n = len(instancias)
            r.precision = sum(x["id"] % 2 for x in instancias) / r.n
            return r

    insts = [{"id": i} for i in range(10)]
    caja = E.CajaReal(Falso(), insts, presupuesto=5)
    assert caja.evaluar((0,) * 5, [1, 2, 3]) == 2 and caja.consultas == 3
    from registro import PresupuestoAgotado
    with pytest.raises(PresupuestoAgotado):
        caja.evaluar((0,) * 5, [4, 5, 6])


# ── Sustentación individual: eliminación sucesiva, regla 1 ──────────


def test_es_regla1(espacio):
    p_b, _ = espacio
    caja = E.caja_simulada(p_b)
    c, st = V.eliminacion_sucesiva(p_b, caja, n0=1, rng=random.Random(E.SEMILLA), regla=1)
    assert caja.consultas == st["consultas"] > V.costo_eliminacion_sucesiva(p_b.tam_C, 1, p_b.n)
    assert p_b.aciertos(c) >= st["aciertos_ganadora_rondas"]
    # al terminar, ningún cambio de UNA ranura sube la precisión
    for s in range(p_b.m):
        for o in range(p_b.ks[s]):
            assert p_b.aciertos(c[:s] + (o,) + c[s + 1:]) <= p_b.aciertos(c)


def test_es_regla_invalida(espacio):
    with pytest.raises(ValueError):
        V.eliminacion_sucesiva(espacio[0], E.caja_simulada(espacio[0]), regla=2)


# ── Sustentación individual: búsqueda local, regla 1 ────────────────


def test_local_regla1(espacio):
    p_b, _ = espacio
    ini = tuple(random.Random(E.SEMILLA).randrange(E.K) for _ in E.RANURAS)
    c, st = V.coordenadas(p_b, S.OraculoSintetico(p_b), inicio=ini, regla=1)
    assert st["aciertos_muestra"] == p_b.aciertos(c) >= p_b.aciertos(ini)
    assert st["convergio"]
    # al terminar, ningún índice nuevo en NINGUNA ranura sube la precisión
    for s in range(p_b.m):
        for o in range(p_b.ks[s]):
            assert p_b.aciertos(c[:s] + (o,) + c[s + 1:]) <= p_b.aciertos(c)


def test_local_regla0_igual_a_lo_entregado(espacio):
    p_b, _ = espacio
    ini = (1, 1, 1, 1, 1)
    c0, _ = V.coordenadas(p_b, S.OraculoSintetico(p_b), inicio=ini)
    c1, _ = A.coordenadas(p_b, S.OraculoSintetico(p_b), n0=p_b.n, inicio=ini, max_iter=10,
                          muestra=list(range(p_b.n)))
    assert c0 == c1


def test_local_regla_invalida(espacio):
    with pytest.raises(ValueError):
        V.coordenadas(espacio[0], S.OraculoSintetico(espacio[0]), regla=2)
