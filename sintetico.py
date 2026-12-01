"""
sintetico.py — Instancias sintéticas y oráculo simulado · Grupo G01 · Segunda parte
Proyecto Oráculo · Análisis y Diseño de Algoritmos · Universidad de Caldas · 2026-2

El enunciado pide que la experimentación use instancias SINTÉTICAS de tamaño
creciente. Este módulo fija el modelo con el que se generan y la "caja" que
cobra las consultas.

Modelo de compatibilidad (el mismo de la reducción desde Cobertura Máxima)
------------------------------------------------------------------------
- Hay `m` ranuras (rol, estrategia, formato, estilo, cierre, …); la ranura
  `s` tiene `k_s` opciones. Una configuración es una tupla c = (c_0, …, c_{m-1}).
- Hay un universo de F familias de reglas (p. ej. "sin comas", "en JSON").
- Cada opción (s, o) CUBRE un conjunto de familias (las reglas que ayuda a
  cumplir) y ROMPE otro (las que hace incumplir, como pasa con el oráculo
  real cuando una opción alarga la respuesta o cambia el formato).
- Cada instancia i exige un conjunto de reglas R_i.
- Todo-o-nada: la instancia i se acierta con c sii
      (1) ninguna opción elegida rompe una regla de R_i, y
      (2) toda regla de R_i la cubre AL MENOS UNA opción elegida.

Los conjuntos se guardan como máscaras de bits (int), así que la
verificación de una instancia cuesta O(m) operaciones de bits.

Variante con temperatura (sección 4.5)
--------------------------------------
`generar(..., con_temperatura=True)` agrega una ranura más con 3 niveles
(τ = 0.0, 0.3, 0.7). La temperatura no cubre ni rompe reglas: con τ > 0 cada
respuesta correcta se "estropea" con probabilidad `RUIDO[τ]`. El ruido es una
función determinista de (configuración, instancia, semilla), así que la
precisión exacta sobre un conjunto fijo de instancias sigue bien definida.

Solo usa la biblioteca estándar.
"""

import hashlib
import itertools
import random
from dataclasses import dataclass, field

from registro import PresupuestoAgotado

TEMPERATURAS = (0.0, 0.3, 0.7)
RUIDO = (0.0, 0.05, 0.15)   # probabilidad de estropear una respuesta correcta, por nivel


def _popcount(x):
    return bin(x).count("1")


# ─────────────────────────────────────────────────────────────────────
#  El problema
# ─────────────────────────────────────────────────────────────────────


@dataclass
class Problema:
    """Catálogo (ks, cubre, rompe) + instancias (reglas).

    ks[s]          número de opciones de la ranura s
    cubre[s][o]    máscara de familias que cubre la opción o de la ranura s
    rompe[s][o]    máscara de familias que rompe
    reglas[i]      máscara de familias que exige la instancia i
    temperatura    True si la última ranura es la temperatura (3 niveles)
    """

    ks: tuple
    cubre: list
    rompe: list
    reglas: list
    temperatura: bool = False
    semilla_ruido: int = 0
    dist: dict = field(default_factory=dict)   # parámetros para generar más instancias

    @property
    def m(self):
        return len(self.ks)

    @property
    def n(self):
        return len(self.reglas)

    @property
    def tam_C(self):
        """|C| = Π k_s."""
        t = 1
        for k in self.ks:
            t *= k
        return t

    def configuraciones(self):
        """Las |C| configuraciones, en orden lexicográfico."""
        return itertools.product(*(range(k) for k in self.ks))

    def exito(self, c, i):
        """1 si la configuración c acierta la instancia i (todo-o-nada), 0 si no."""
        r = self.reglas[i]
        cub = 0
        for s, o in enumerate(c):
            if self.rompe[s][o] & r:
                return 0
            cub |= self.cubre[s][o]
        if r & ~cub:
            return 0
        if self.temperatura and c[-1] > 0 and _azar(self.semilla_ruido, c, i) < RUIDO[c[-1]]:
            return 0
        return 1

    def aciertos(self, c, indices=None):
        idx = range(self.n) if indices is None else indices
        return sum(self.exito(c, i) for i in idx)

    def precision(self, c, indices=None):
        idx = range(self.n) if indices is None else list(indices)
        return self.aciertos(c, idx) / len(idx) if len(idx) else 0.0

    def con_instancias(self, n, semilla):
        """El MISMO catálogo con otras n instancias de la misma distribución
        (sirve de conjunto de prueba para medir la precisión 'esperada')."""
        rng = random.Random(semilla)
        return Problema(self.ks, self.cubre, self.rompe,
                        [_regla_aleatoria(rng, **self.dist) for _ in range(n)],
                        self.temperatura, self.semilla_ruido, self.dist)


def _azar(semilla, c, i):
    """Número en [0, 1) determinista para (semilla, config, instancia)."""
    h = hashlib.blake2b(f"{semilla}|{c}|{i}".encode(), digest_size=8).digest()
    return int.from_bytes(h, "big") / 2**64


def _regla_aleatoria(rng, familias, reglas_min, reglas_max, pesos):
    q = rng.randint(reglas_min, reglas_max)
    elegidas = set()
    while len(elegidas) < q:
        elegidas.add(rng.choices(range(familias), weights=pesos)[0])
    return sum(1 << f for f in elegidas)


# ─────────────────────────────────────────────────────────────────────
#  Generadores
# ─────────────────────────────────────────────────────────────────────


def generar(n, ks=(2, 2, 3, 3, 4), familias=12, p_cubre=0.15, p_rompe=0.08,
            reglas_min=1, reglas_max=3, con_temperatura=False, semilla=0):
    """Instancia sintética aleatoria.

    Por defecto ks = (2, 2, 3, 3, 4): |C| = 144 y k_max = 4, como en el
    enunciado; con `con_temperatura=True` se agrega la ranura de 3 niveles y
    |C| = 432. Las familias tienen frecuencias desiguales (unas pocas son muy
    comunes), igual que en los datos reales.
    """
    rng = random.Random(semilla)
    cubre, rompe = [], []
    for k in ks:
        cs, rs = [], []
        for _ in range(k):
            cub = sum(1 << f for f in range(familias) if rng.random() < p_cubre)
            rom = sum(1 << f for f in range(familias)
                      if not cub >> f & 1 and rng.random() < p_rompe)
            cs.append(cub)
            rs.append(rom)
        cubre.append(cs)
        rompe.append(rs)
    if con_temperatura:
        ks = tuple(ks) + (len(TEMPERATURAS),)
        cubre.append([0] * len(TEMPERATURAS))
        rompe.append([0] * len(TEMPERATURAS))
    pesos = [1.0 / (f + 1) for f in range(familias)]          # tipo Zipf
    dist = dict(familias=familias, reglas_min=reglas_min, reglas_max=reglas_max, pesos=pesos)
    reglas = [_regla_aleatoria(rng, **dist) for _ in range(n)]
    return Problema(tuple(ks), cubre, rompe, reglas, con_temperatura, semilla, dist)


def desde_cobertura(universo, subconjuntos, k):
    """LA REDUCCIÓN (sección 4.4): Cobertura Máxima ≤p configuración de prompts.

    Entrada de Cobertura Máxima: universo U = {0, …, u-1}, subconjuntos
    S_1 … S_q ⊆ U y un entero k. Se construye:
      - k ranuras, cada una con las q opciones "elegir S_j";
      - la opción j cubre exactamente S_j y no rompe nada;
      - una instancia por elemento e ∈ U, que exige una sola regla: {e}.
    Entonces aciertos(c) = |S_{c_0} ∪ … ∪ S_{c_{k-1}}|. La construcción
    cuesta O(k·q·u) (k·q máscaras de u bits y u instancias).
    """
    u = len(universo)
    pos = {e: j for j, e in enumerate(universo)}
    mascaras = [sum(1 << pos[e] for e in S) for S in subconjuntos]
    q = len(subconjuntos)
    return Problema(
        ks=(q,) * k,
        cubre=[list(mascaras) for _ in range(k)],
        rompe=[[0] * q for _ in range(k)],
        reglas=[1 << j for j in range(u)],
        dist=dict(familias=u, reglas_min=1, reglas_max=1, pesos=[1.0] * u),
    )


def peor_caso_poda(n, ks):
    """Instancia en la que la cota superior del backtracking NO poda nada
    antes de la última ranura: solo la última ranura cubre reglas, así que
    en todo nodo interno la cota optimista vale n, mientras que toda hoja
    acierta ≈ n/k_last. El backtracking recorre el árbol completo."""
    ultima = ks[-1]
    cubre = [[0] * k for k in ks[:-1]] + [[1 << o for o in range(ultima)]]
    rompe = [[0] * k for k in ks]
    reglas = [1 << (i % ultima) for i in range(n)]
    return Problema(tuple(ks), cubre, rompe, reglas,
                    dist=dict(familias=ultima, reglas_min=1, reglas_max=1, pesos=[1.0] * ultima))


def trampa_optimo_local(g, h):
    """Dos ranuras que interactúan: el descenso por coordenadas se estanca.

    Familias: X = 0, Y = 1, Z = 2.
      - g instancias exigen {X, Y}; h instancias exigen {Z}  (h < g).
      - Ranura a: a0 cubre Z;  a1 cubre X y rompe Z.
      - Ranura b: b0 cubre Z;  b1 cubre Y y rompe Z.
    aciertos(a0, b0) = h, (a1, b0) = (a0, b1) = 0, (a1, b1) = g.
    Desde (a0, b0) ningún cambio de UNA ranura mejora, pero el óptimo es
    (a1, b1): la razón h/g puede ser tan pequeña como se quiera.
    """
    X, Y, Z = 1, 2, 4
    return Problema(
        ks=(2, 2),
        cubre=[[Z, X], [Z, Y]],
        rompe=[[0, Z], [0, Z]],
        reglas=[X | Y] * g + [Z] * h,
        dist=dict(familias=3, reglas_min=1, reglas_max=2, pesos=[1.0] * 3),
    )


# ─────────────────────────────────────────────────────────────────────
#  Oráculo simulado: cobra cada consulta y hace cumplir B
# ─────────────────────────────────────────────────────────────────────


class OraculoSintetico:
    """Una CONSULTA = generar y verificar una respuesta para (config, instancia).

    `consultas` es el costo lógico (lo que limita B). Si `presupuesto` no es
    None, la consulta que haría pasar de B lanza `PresupuestoAgotado` ANTES de
    responder, igual que `registro.Registro`. Se cobran también las consultas
    repetidas: los algoritmos que quieran reusar respuestas llevan su propio
    caché (así el conteo refleja exactamente la estrategia del algoritmo).
    """

    def __init__(self, problema, presupuesto=None):
        self.p = problema
        self.presupuesto = presupuesto
        self.consultas = 0

    def consultar(self, c, i):
        if self.presupuesto is not None and self.consultas + 1 > self.presupuesto:
            raise PresupuestoAgotado(f"B={self.presupuesto} agotado")
        self.consultas += 1
        return self.p.exito(c, i)

    def evaluar(self, c, indices):
        """Aciertos de c sobre esas instancias (cobra len(indices) consultas)."""
        indices = list(indices)
        if self.presupuesto is not None and self.consultas + len(indices) > self.presupuesto:
            raise PresupuestoAgotado(f"B={self.presupuesto} agotado")
        self.consultas += len(indices)
        return sum(self.p.exito(c, i) for i in indices)

    @property
    def restante(self):
        return None if self.presupuesto is None else self.presupuesto - self.consultas
