"""Cálculo del punto de impacto de un proyectil sobre un terreno con un cañón.

El cañón es un trapecio isósceles invertido. El nivel del suelo es y = 0 y el
fondo del cañón está en y = -profundidad (ver docs/enunciado.png).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

G = 9.81  # aceleración de la gravedad, m/s²


@dataclass(frozen=True)
class Escenario:
    altura: float       # h_a: altura del avión sobre el suelo (m)
    velocidad: float    # V: velocidad horizontal del avión (m/s)
    distancia: float    # d: distancia al borde del cañón al soltar (m)
    profundidad: float  # h_c: profundidad del cañón (m)
    fondo: float        # L: ancho del fondo del cañón (m)
    angulo: float       # α: inclinación de las paredes (grados)

    def __post_init__(self):
        for nombre, valor in vars(self).items():
            if not math.isfinite(valor):
                raise ValueError(f"{nombre} debe ser un número finito")
        for nombre in ("altura", "velocidad", "profundidad"):
            if getattr(self, nombre) <= 0:
                raise ValueError(f"{nombre} debe ser mayor que 0")
        for nombre in ("distancia", "fondo"):
            if getattr(self, nombre) < 0:
                raise ValueError(f"{nombre} no puede ser negativo")
        if not 0 < self.angulo < 90:
            raise ValueError("angulo debe estar entre 0 y 90 grados")

    @property
    def pendiente(self) -> float:
        return math.tan(math.radians(self.angulo))

    @property
    def vertices(self) -> list[tuple[float, float]]:
        """Las cuatro esquinas del cañón. El proyectil se suelta en x = 0."""
        a = self.distancia
        b = a + self.profundidad / self.pendiente
        c = b + self.fondo
        d = c + self.profundidad / self.pendiente
        return [(a, 0.0), (b, -self.profundidad), (c, -self.profundidad), (d, 0.0)]


@dataclass(frozen=True)
class Impacto:
    x: float
    y: float
    tiempo: float
    lugar: str


def altura_proyectil(e: Escenario, x: float) -> float:
    """Altura del proyectil cuando ha avanzado x metros: y = h_a - g·x² / 2V²."""
    return e.altura - G * x**2 / (2 * e.velocidad**2)


def calcular_impacto(e: Escenario) -> Impacto:
    """Primer punto donde la parábola toca el terreno (solución exacta)."""
    (a, _), (b, _), (c, _), (d, _) = e.vertices
    k = G / (2 * e.velocidad**2)

    def en(x: float, y: float, lugar: str) -> Impacto:
        return Impacto(x, y, x / e.velocidad, lugar)

    x_suelo = math.sqrt(e.altura / k)
    if x_suelo <= a:
        return en(x_suelo, 0.0, "suelo antes del cañón")
    if x_suelo >= d:
        return en(x_suelo, 0.0, "suelo después del cañón")

    # Pared izquierda: h_a - k·x² = -m·(x - a)
    m = e.pendiente
    x = (m + math.sqrt(m * m + 4 * k * (e.altura - m * a))) / (2 * k) \
        if e.altura - m * a >= -m * m / (4 * k) else math.inf
    if a <= x <= b:
        return en(x, -m * (x - a), "pared izquierda")

    x = math.sqrt((e.altura + e.profundidad) / k)
    if b <= x <= c:
        return en(x, -e.profundidad, "fondo del cañón")

    # Pared derecha: h_a - k·x² = m·(x - d)
    x = (-m + math.sqrt(m * m + 4 * k * (e.altura + m * d))) / (2 * k)
    return en(x, m * (x - d), "pared derecha")
