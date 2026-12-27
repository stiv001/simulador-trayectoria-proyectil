"""Interfaz del simulador: formulario (tkinter) y animación (matplotlib).

    python simulador.py                      abre la ventana
    python simulador.py --guardar salida.gif  guarda la animación sin ventana
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from matplotlib.animation import FuncAnimation
from matplotlib.figure import Figure
from matplotlib.image import imread
from matplotlib.offsetbox import AnnotationBbox, OffsetImage

from fisica import Escenario, altura_proyectil, calcular_impacto

AVION = Path(__file__).parent / "recursos" / "avion.png"

# (campo de Escenario, texto, valor inicial)
CAMPOS = [
    ("altura", "Altura del avión sobre el suelo, hₐ (m)", 200),
    ("velocidad", "Velocidad del avión, V (m/s)", 150),
    ("distancia", "Distancia al borde del cañón, d (m)", 700),
    ("profundidad", "Profundidad del cañón, h꜀ (m)", 100),
    ("fondo", "Ancho del fondo, L (m)", 600),
    ("angulo", "Ángulo de las paredes, α (°)", 45),
]


def crear_animacion(figura: Figure, e: Escenario, cuadros: int = 80) -> FuncAnimation:
    impacto = calcular_impacto(e)
    fin = max(e.vertices[-1][0], impacto.x) * 1.15
    inicio = -0.08 * fin

    figura.clear()
    ax = figura.add_subplot()
    terreno = [(inicio, 0), *e.vertices, (fin, 0)]
    xs, ys = zip(*terreno)
    piso = -e.profundidad * 1.35
    ax.fill_between(xs, ys, piso, color="#c9b79c")
    ax.plot(xs, ys, color="#6b5b45", linewidth=2)
    ax.set(xlim=(inicio, fin), ylim=(piso, e.altura * 1.35),
           xlabel="Distancia horizontal (m)", ylabel="Altura (m)")
    ax.grid(alpha=0.25)

    avion = AnnotationBbox(OffsetImage(imread(AVION), zoom=0.07), (0, e.altura), frameon=False)
    ax.add_artist(avion)
    linea, = ax.plot([], [], color="#d9480f", linewidth=2)
    punto, = ax.plot([], [], "o", color="#c92a2a", markersize=8)
    xs_vuelo = np.linspace(0, impacto.x, cuadros)

    def dibujar(i: int):
        x = xs_vuelo[: i + 1]
        linea.set_data(x, altura_proyectil(e, x))
        punto.set_data([x[-1]], [altura_proyectil(e, x[-1])])
        avion.xybox = avion.xy = (x[-1], e.altura)  # misma velocidad horizontal
        if i == cuadros - 1:
            ax.set_title(f"Impacto: {impacto.lugar}  ·  x = {impacto.x:.1f} m, "
                         f"y = {impacto.y:.1f} m  ·  t = {impacto.tiempo:.2f} s")
        else:
            ax.set_title(f"t = {x[-1] / e.velocidad:.2f} s")
        return linea, punto, avion

    return FuncAnimation(figura, dibujar, frames=cuadros, interval=40, repeat=False)


def abrir_ventana() -> None:
    import tkinter as tk
    from tkinter import messagebox, ttk

    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

    ventana = tk.Tk()
    ventana.title("Simulador de trayectoria de proyectil")
    panel = ttk.Frame(ventana, padding=12)
    panel.pack(side="left", fill="y")
    figura = Figure(figsize=(9, 5), layout="constrained")
    lienzo = FigureCanvasTkAgg(figura, ventana)
    lienzo.get_tk_widget().pack(side="right", fill="both", expand=True)

    entradas = {}
    for campo, texto, valor in CAMPOS:
        ttk.Label(panel, text=texto).pack(anchor="w")
        entradas[campo] = ttk.Entry(panel)
        entradas[campo].insert(0, str(valor))
        entradas[campo].pack(fill="x", pady=(0, 8))

    animacion = None  # hay que guardarla o matplotlib la descarta

    def simular(_evento=None):
        nonlocal animacion
        try:
            e = Escenario(**{c: float(w.get().replace(",", ".")) for c, w in entradas.items()})
        except ValueError as error:
            messagebox.showerror("Dato no válido", str(error))
            return
        if animacion is not None and animacion.event_source is not None:
            animacion.event_source.stop()
        animacion = crear_animacion(figura, e)
        lienzo.draw()

    ttk.Button(panel, text="Simular", command=simular).pack(fill="x", pady=8)
    ventana.bind("<Return>", simular)
    simular()
    ventana.mainloop()


def main() -> None:
    argumentos = argparse.ArgumentParser(description="Simulador de trayectoria de proyectil")
    for campo, texto, valor in CAMPOS:
        argumentos.add_argument(f"--{campo}", type=float, default=valor, help=texto)
    argumentos.add_argument("--guardar", metavar="GIF", help="guarda la animación en un archivo")
    opciones = vars(argumentos.parse_args())
    destino = opciones.pop("guardar")
    if destino is None:
        abrir_ventana()
        return
    try:
        escenario = Escenario(**opciones)
    except ValueError as error:
        argumentos.error(str(error))
    figura = Figure(figsize=(8, 4.2), layout="constrained")
    crear_animacion(figura, escenario).save(destino, writer="pillow", fps=20, dpi=90)
    print(calcular_impacto(escenario))


if __name__ == "__main__":
    main()
