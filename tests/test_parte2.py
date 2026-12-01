"""
Pruebas de la segunda parte (`sintetico.py` y `algoritmos.py`). Sin GPU.

Correr:  python -m pytest -q tests/
"""

import itertools
import math
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import algoritmos as A  # noqa: E402
import sintetico as S  # noqa: E402
from registro import PresupuestoAgotado  # noqa: E402


# ── Modelo sintético ────────────────────────────────────────────────


def test_tamano_del_espacio_como_en_el_enunciado():
    assert S.generar(10).tam_C == 144
    p = S.generar(10, con_temperatura=True)
    assert p.tam_C == 432 and p.m == 6 and max(p.ks) == 4


def test_mismas_instancias_con_misma_semilla_y_otra_muestra_misma_distribucion():
    a, b = S.generar(50, semilla=3), S.generar(50, semilla=3)
    assert a.reglas == b.reglas and a.cubre == b.cubre
    t = a.con_instancias(80, semilla=9)
    assert t.cubre is a.cubre and t.n == 80


def test_oraculo_cobra_y_respeta_B():
    p = S.generar(20)
    o = S.OraculoSintetico(p, presupuesto=25)
    o.evaluar((0, 0, 0, 0, 0), range(20))
    assert o.consultas == 20 and o.restante == 5
    with pytest.raises(PresupuestoAgotado):
        o.evaluar((0, 0, 0, 0, 1), range(20))
    assert o.consultas == 20          # no se gastó nada de más


# ── Exactos ─────────────────────────────────────────────────────────


@pytest.mark.parametrize("semilla", range(8))
def test_backtracking_igual_a_fuerza_bruta(semilla):
    p = S.generar(60, semilla=semilla, con_temperatura=semilla % 2 == 1)
    _, a_bt, st = A.backtracking(p)
    _, a_fb, _ = A.fuerza_bruta(p)
    assert a_bt == a_fb
    assert st["nodos"] <= st["nodos_peor_caso"]


def test_nodos_peor_caso_formula_cerrada():
    for k in range(2, 6):
        for m in range(1, 6):
            assert A.nodos_peor_caso((k,) * m) == (k ** (m + 1) - k) // (k - 1)


def test_peor_caso_no_poda_ningun_nodo_interno():
    ks = (3, 3, 3, 4)
    p = S.peor_caso_poda(40, ks)
    _, a, st = A.backtracking(p)
    assert a == 10                                    # n / k_last
    assert st["nodos"] == A.nodos_peor_caso(ks)       # se generan todos los nodos
    internos = A.nodos_peor_caso(ks[:-1])
    assert st["podados"] < A.nodos_peor_caso(ks) - internos + 1   # solo se cortan hojas


# ── Reducción desde Cobertura Máxima ────────────────────────────────


def _max_cobertura_bruta(U, Ss, k):
    return max(len(set().union(*comb)) for comb in itertools.combinations(Ss, k))


@pytest.mark.parametrize("semilla", range(10))
def test_reduccion_desde_cobertura_maxima_preserva_el_optimo(semilla):
    rng = random.Random(semilla)
    U = list(range(rng.randint(6, 12)))
    Ss = [set(rng.sample(U, rng.randint(1, 5))) for _ in range(rng.randint(4, 7))]
    k = rng.randint(1, 3)
    p = S.desde_cobertura(U, Ss, k)
    # (⇒/⇐) cada config c cubre exactamente |∪ S_{c_s}| elementos
    for c in itertools.islice(p.configuraciones(), 200):
        assert p.aciertos(c) == len(set().union(*(Ss[j] for j in c)))
    _, a, _ = A.backtracking(p)
    assert a == _max_cobertura_bruta(U, Ss, k)


@pytest.mark.parametrize("semilla", range(15))
def test_coordenadas_es_media_aproximacion_en_cobertura(semilla):
    """Sobre la imagen de la reducción (una regla por instancia, nada rompe)
    un óptimo local 1-swap cubre ≥ 1/2 del óptimo (Fisher, Nemhauser y
    Wolsey, 1978: búsqueda local en una matroide de partición)."""
    rng = random.Random(100 + semilla)
    U = list(range(30))
    Ss = [set(rng.sample(U, rng.randint(2, 9))) for _ in range(8)]
    p = S.desde_cobertura(U, Ss, 3)
    _, opt, _ = A.backtracking(p)
    c, st = A.coordenadas(p, S.OraculoSintetico(p), n0=p.n, max_iter=50, rng=rng)
    assert st["convergio"]
    assert p.aciertos(c) >= opt / 2


# ── Successive Halving ──────────────────────────────────────────────


def test_costo_sh_potencia_de_dos_es_C_n0_log2C():
    for R in range(1, 11):
        C = 2 ** R
        assert A.costo_sh(C, 2) == C * 2 * R


def test_sh_gasta_exactamente_lo_que_dice_la_formula():
    p = S.generar(4096, ks=(2,) * 8, semilla=1)           # |C| = 256
    o = S.OraculoSintetico(p)
    _, st = A.successive_halving(p, o, n0=2)
    assert o.consultas == st["consultas"] == A.costo_sh(256, 2) == 256 * 2 * 8


def test_sh_no_depende_de_n():
    gastos = set()
    for n in (512, 1024, 4096):
        p = S.generar(n, ks=(2,) * 8, semilla=2)
        o = S.OraculoSintetico(p)
        A.successive_halving(p, o, n0=2)
        gastos.add(o.consultas)
    assert gastos == {256 * 2 * 8}


def test_costo_sh_144_con_tope_y_sin_tope():
    assert A.costo_sh(144, 2) == 2656            # 144 no es potencia de 2: se usa ⌈·/2⌉
    p = S.generar(150, semilla=4)                # n = 150 topa la última ronda (256 > 150)
    o = S.OraculoSintetico(p)
    A.successive_halving(p, o, n0=2)
    assert o.consultas == A.costo_sh(144, 2, n=150)


# ── Coordenadas ─────────────────────────────────────────────────────


def test_coordenadas_respeta_la_cota_de_costo():
    p = S.generar(500, semilla=5)
    o = S.OraculoSintetico(p)
    I, n0 = 3, 40
    _, st = A.coordenadas(p, o, n0=n0, max_iter=I, rng=random.Random(1))
    assert st["evaluaciones"] <= 1 + I * sum(p.ks)
    assert o.consultas == st["evaluaciones_nuevas"] * n0 <= (1 + I * sum(p.ks)) * n0


def test_coordenadas_es_optimo_local_en_la_muestra():
    p = S.generar(200, semilla=6)
    c, st = A.coordenadas(p, S.OraculoSintetico(p), n0=200, max_iter=20, rng=random.Random(2))
    assert st["convergio"]
    base = p.aciertos(c)
    for s in range(p.m):
        for o in range(p.ks[s]):
            assert p.aciertos(c[:s] + (o,) + c[s + 1:]) <= base


def test_trampa_atrapa_al_descenso_por_coordenadas():
    p = S.trampa_optimo_local(g=50, h=5)
    c, st = A.coordenadas(p, S.OraculoSintetico(p), n0=p.n, inicio=(0, 0))
    assert c == (0, 0) and p.aciertos(c) == 5 and st["convergio"]
    _, opt, _ = A.backtracking(p)
    assert opt == 50


# ── Reparto del presupuesto ─────────────────────────────────────────


@pytest.mark.parametrize("fn", [A.reparto_uniforme, A.sh_con_presupuesto, A.ucb1])
def test_ningun_reparto_pasa_de_B(fn):
    p = S.generar(150, semilla=7)
    for B in (144, 300, 1440):
        o = S.OraculoSintetico(p, presupuesto=B)
        c, st = fn(p, o, B, rng=random.Random(B))
        assert o.consultas <= B and len(c) == p.m


def test_con_mucho_presupuesto_los_tres_encuentran_una_config_buena():
    p = S.generar(150, semilla=8)
    _, opt, _ = A.backtracking(p)
    for fn in (A.reparto_uniforme, A.sh_con_presupuesto, A.ucb1):
        o = S.OraculoSintetico(p)
        c, _ = fn(p, o, 144 * 200, rng=random.Random(0))
        assert p.aciertos(c) >= 0.85 * opt, fn.__name__


def test_uniforme_rechaza_B_menor_que_C():
    p = S.generar(10)
    with pytest.raises(ValueError):
        A.reparto_uniforme(p, S.OraculoSintetico(p), 100)
