import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fisica import G, Escenario, altura_proyectil, calcular_impacto


def escenario(**cambios):
    datos = dict(altura=200, velocidad=150, distancia=700, profundidad=100, fondo=600, angulo=45)
    return Escenario(**{**datos, **cambios})


def terreno(e, x):
    (a, _), (b, _), (c, _), (d, _) = e.vertices
    if x <= a or x >= d:
        return 0.0
    if x < b:
        return -(x - a) * e.pendiente
    if x <= c:
        return -e.profundidad
    return (x - d) * e.pendiente


def impacto_numerico(e):
    """Avanza a pasos cortos y afina con bisección, sin usar la solución exacta."""
    x = paso = e.velocidad * 0.01
    while altura_proyectil(e, x) > terreno(e, x):
        x += paso
    bajo, alto = x - paso, x
    for _ in range(50):
        medio = (bajo + alto) / 2
        if altura_proyectil(e, medio) > terreno(e, medio):
            bajo = medio
        else:
            alto = medio
    return alto


class PruebasImpacto(unittest.TestCase):
    def test_cada_lugar_posible(self):
        casos = {
            "suelo antes del cañón": dict(distancia=2000),
            "pared izquierda": dict(distancia=950, angulo=15),
            "fondo del cañón": dict(distancia=700),
            "pared derecha": dict(distancia=350),
            "suelo después del cañón": dict(distancia=0, fondo=100),
        }
        for lugar, cambios in casos.items():
            with self.subTest(lugar=lugar):
                self.assertEqual(calcular_impacto(escenario(**cambios)).lugar, lugar)

    def test_tiempo_de_caida_conocido(self):
        impacto = calcular_impacto(escenario(distancia=5000))
        self.assertAlmostEqual(impacto.tiempo, math.sqrt(2 * 200 / G))
        self.assertAlmostEqual(impacto.x, 150 * impacto.tiempo)

    def test_coincide_con_un_metodo_numerico(self):
        azar = random.Random(1)
        for _ in range(300):
            e = Escenario(azar.uniform(10, 800), azar.uniform(20, 350), azar.uniform(0, 2500),
                          azar.uniform(10, 400), azar.uniform(0, 1500), azar.uniform(5, 89))
            impacto = calcular_impacto(e)
            with self.subTest(e=e):
                self.assertAlmostEqual(impacto.x, impacto_numerico(e), places=5)
                self.assertAlmostEqual(impacto.y, altura_proyectil(e, impacto.x), places=6)

    def test_datos_no_validos(self):
        for cambios in (dict(velocidad=0), dict(altura=-1), dict(angulo=90),
                        dict(fondo=-5), dict(distancia=math.nan)):
            with self.subTest(cambios=cambios), self.assertRaises(ValueError):
                escenario(**cambios)


class PruebasAnimacion(unittest.TestCase):
    def test_guarda_un_gif(self):
        from matplotlib.figure import Figure

        from simulador import crear_animacion
        with tempfile.TemporaryDirectory() as carpeta:
            destino = Path(carpeta) / "a.gif"
            crear_animacion(Figure(), escenario(), cuadros=3).save(destino, writer="pillow")
            self.assertGreater(destino.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
