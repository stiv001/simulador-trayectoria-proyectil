# Simulador de trayectoria de proyectil

[![CI](https://github.com/stiv001/simulador-trayectoria-proyectil/actions/workflows/ci.yml/badge.svg)](https://github.com/stiv001/simulador-trayectoria-proyectil/actions/workflows/ci.yml)

Un avión vuela en horizontal y suelta un proyectil antes de llegar a un cañón. Este programa en Python calcula **dónde impacta** (en el suelo, en una pared o en el fondo del cañón) y lo muestra en una animación.

> **English:** Python simulator that computes and animates where a projectile dropped from a plane hits a trapezoidal canyon. Group project for a Numerical Methods course.

![Animación del simulador](docs/demo.gif)

## Cómo usarlo

Necesita Python 3.10 o superior.

```bash
pip install -r requirements.txt
python simulador.py
```

Se abre una ventana para cambiar los datos y repetir la simulación. También funciona sin ventana:

```bash
python simulador.py --distancia 350 --angulo 60 --guardar salida.gif
```

## El problema

| Dato | Significado |
|---|---|
| hₐ | Altura del avión sobre el suelo |
| V | Velocidad horizontal del avión |
| d | Distancia al borde del cañón al soltar el proyectil |
| h꜀ | Profundidad del cañón |
| L | Ancho del fondo del cañón |
| α | Ángulo de las paredes |

![Figura del enunciado](docs/enunciado.png)

Sin resistencia del aire, la altura en función de la distancia es:

$$y(x) = h_a - \frac{g\,x^2}{2V^2}$$

El punto de impacto es el primer cruce de esa parábola con el terreno. `fisica.py` resuelve la ecuación de segundo grado de cada tramo (suelo, paredes y fondo).

## Estructura

| Ruta | Contenido |
|---|---|
| `fisica.py` | Cálculo del impacto, sin dependencias |
| `simulador.py` | Ventana y animación |
| `tests/` | Pruebas |
| `notebook/proyecto_original.ipynb` | Versión entregada en la universidad |
| `docs/` | [Informe](docs/informe.pdf), [documentación original](docs/documentacion.pdf) y [video](docs/ejecucion.mp4) |

## Pruebas

```bash
python -m unittest discover -s tests
```

Comparan la solución exacta con un método numérico independiente (avance a pasos y bisección) en 300 casos al azar.

## Cambios respecto a la entrega original

El cuaderno original y los PDF se conservan como se entregaron. En la versión actual:

- La profundidad del cañón se usa en el cálculo; antes estaba fija en 100 m aunque se cambiara en el formulario.
- `d`, `L` y hₐ se miden como en la figura del enunciado.
- El impacto se calcula de forma exacta en lugar de avanzar a saltos de `0.05·V` metros.
- El avión y el proyectil avanzan a la misma velocidad horizontal.
- Se puede simular varias veces sin cerrar la ventana.

## Autores

Proyecto grupal de Métodos Numéricos, Escuela Politécnica Nacional (2024):

- Adrián Correa
- Stiv Quishpe
- Ian Oñate
- Jorge Yánez

La reorganización posterior del código y las pruebas son de Stiv Quishpe.
