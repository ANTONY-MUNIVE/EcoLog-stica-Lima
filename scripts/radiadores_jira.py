"""ECL-132: radiadores de información desde los informes de Jira.

Dibuja el burndown de los Sprints 1 a 4, el burnup del sprint de cierre, la
velocidad y el burnup del proyecto con los datos de
``docs/04 Cierre/datos/jira-informes.json`` (exportados de Jira el 03/12/2026)
y los guarda en ``docs/04 Cierre/img/``. Uso::

    pip install matplotlib
    python scripts/radiadores_jira.py
"""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as md  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATOS = ROOT / "docs" / "04 Cierre" / "datos" / "jira-informes.json"
IMG = ROOT / "docs" / "04 Cierre" / "img"

FUENTE = (
    "Fuente: Jira, tablero «ECL board» (proyecto ECL), Story Points. "
    "Datos de los informes de sprint consultados el 03/12/2026."
)
ALCANCE, TERMINADO, GUIA, RESTANTE, TEXTO = (
    "#c9372c",
    "#22a06b",
    "#8590a2",
    "#0c66e4",
    "#172b4d",
)


def estilo() -> None:
    for fuente in font_manager.findSystemFonts():
        if "Inter" in fuente:
            font_manager.fontManager.addfont(fuente)
    plt.rcParams.update(
        {
            "font.family": ["Inter", "DejaVu Sans"],
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "grid.color": "#e3e6ea",
            "grid.linewidth": 0.8,
            "axes.edgecolor": "#9aa3ad",
            "axes.titleweight": "bold",
            "axes.titlesize": 14,
            "figure.dpi": 150,
        }
    )


def hora(minuto: int) -> dt.datetime:
    """El informe de Jira entrega la hora de Lima como si fuera UTC."""
    return dt.datetime.fromtimestamp(minuto * 60, dt.timezone.utc).replace(tzinfo=None)


def guardar(fig, ax, nombre: str, titulo: str) -> None:
    ax.set_title(titulo, loc="left")
    ax.xaxis.set_major_formatter(md.DateFormatter("%d/%m"))
    fig.text(0.01, 0.01, FUENTE, fontsize=8, color="#626f86")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(IMG / nombre)
    plt.close(fig)
    print(nombre)


def escalones(ax, xs, ys, **kwargs) -> None:
    ax.step(xs, ys, where="post", **kwargs)


def burndown(numero: int, sprint: dict) -> None:
    puntos = sprint["pts"]
    xs = [hora(p[0]) for p in puntos]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    escalones(
        ax,
        xs,
        [p[1] - p[2] for p in puntos],
        color=RESTANTE,
        lw=2.2,
        label="Trabajo restante (SP)",
    )
    escalones(
        ax,
        xs,
        [p[1] for p in puntos],
        color=ALCANCE,
        lw=1.3,
        ls="--",
        label="Alcance del sprint (SP)",
    )
    inicial = puntos[0][1] - puntos[0][2]
    ax.plot(
        [hora(sprint["start"]), hora(sprint["end"])],
        [inicial, 0],
        color=GUIA,
        lw=1.5,
        label="Línea guía",
    )
    tope = max(p[1] for p in puntos)
    for minuto, texto, color, lado in (
        (sprint["end"], "fin planificado", GUIA, "right"),
        (sprint["complete"], "cerrado", TEXTO, "left"),
    ):
        ax.axvline(hora(minuto), color=color, ls=":", lw=1)
        ax.text(
            hora(minuto),
            tope * 1.02,
            f"{texto} {hora(minuto):%d/%m}",
            fontsize=8,
            color=color,
            ha=lado,
        )
    ax.set_ylim(0, tope * 1.12)
    ax.set_ylabel("Story Points")
    ax.legend(
        loc="lower left", frameon=True, framealpha=0.95, edgecolor="#dfe1e6", fontsize=9
    )
    final = puntos[-1]
    previo = f" ({puntos[0][2]} ya terminados antes del inicio)" if puntos[0][2] else ""
    guardar(
        fig,
        ax,
        f"radiador-burndown-sprint{numero}.png",
        f"Burndown · {sprint['nombre']} · {final[2]} de {final[1]} SP terminados "
        f"al cierre{previo}",
    )


def burnup_cierre(sprint: dict) -> None:
    puntos = sprint["pts"]
    xs = [hora(p[0]) for p in puntos]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    escalones(ax, xs, [p[1] for p in puntos], color=ALCANCE, lw=2, label="Alcance (SP)")
    escalones(
        ax,
        xs,
        [p[2] for p in puntos],
        color=TERMINADO,
        lw=2.4,
        label="Trabajo terminado (SP)",
    )
    alcance = puntos[-1][1]
    ax.plot(
        [hora(sprint["start"]), hora(sprint["end"])],
        [0, alcance],
        color=GUIA,
        lw=1.5,
        label="Línea guía",
    )
    ax.axvline(hora(sprint["now"]), color=TEXTO, ls=":", lw=1)
    ax.text(
        hora(sprint["now"]),
        alcance * 1.1,
        f"corte {hora(sprint['now']):%d/%m %H:%M}",
        fontsize=8,
        ha="right",
    )
    ax.set_ylim(0, alcance * 1.2)
    ax.set_xlim(hora(sprint["start"]), hora(sprint["end"]))
    ax.set_ylabel("Story Points")
    ax.legend(loc="center left", frameon=False, fontsize=9)
    guardar(
        fig,
        ax,
        "radiador-burnup-sprint5.png",
        f"Burnup · {sprint['nombre']} · {puntos[-1][2]} de {alcance} SP al corte",
    )


def velocidad(datos: dict) -> None:
    claves = list(datos)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ancho = 0.36
    pos = range(len(claves))
    comprometido = ax.bar(
        [i - ancho / 2 for i in pos],
        [datos[k]["comprometido"] for k in claves],
        ancho,
        color="#b3bac5",
        label="Comprometido al inicio",
    )
    terminado = ax.bar(
        [i + ancho / 2 for i in pos],
        [datos[k]["terminado"] for k in claves],
        ancho,
        color=TERMINADO,
        label="Terminado en el sprint",
    )
    for barra in [*comprometido, *terminado]:
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + 1.5,
            f"{barra.get_height():.0f}",
            ha="center",
            fontsize=10,
        )
    ax.set_xticks(list(pos), [f"Sprint {i + 1}" for i in pos])
    ax.set_ylabel("Story Points")
    ax.grid(axis="x", visible=False)
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_ylim(0, max(d["terminado"] for d in datos.values()) * 1.12)
    hechos = [datos[k]["terminado"] for k in claves]
    ax.set_title(
        f"Velocidad · {', '.join(map(str, hechos[:-1]))} y {hechos[-1]} SP terminados "
        f"(media {sum(hechos) / len(hechos):.0f})",
        loc="left",
    )
    fig.text(0.01, 0.01, FUENTE, fontsize=8, color="#626f86")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(IMG / "radiador-velocidad.png")
    plt.close(fig)
    print("radiador-velocidad.png")


def burnup_proyecto(sprints: dict) -> None:
    xs, alcance, hecho, base = [], [], [], 0
    for sprint in sprints.values():
        for minuto, total, terminado in sprint["pts"]:
            xs.append(hora(minuto))
            alcance.append(base + total)
            hecho.append(base + terminado)
        base += sprint["pts"][-1][2]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    escalones(ax, xs, alcance, color=ALCANCE, lw=1.8, label="Alcance acumulado (SP)")
    escalones(
        ax, xs, hecho, color=TERMINADO, lw=2.4, label="Trabajo terminado acumulado (SP)"
    )
    for sprint in list(sprints.values())[1:]:
        ax.axvline(hora(sprint["start"]), color="#dfe1e6", lw=1)
    ax.set_ylabel("Story Points")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    ax.set_ylim(0, max(alcance) * 1.1)
    guardar(
        fig,
        ax,
        "radiador-burnup-proyecto.png",
        f"Burnup del proyecto · {hecho[-1]} SP terminados en los 5 sprints",
    )


def main() -> None:
    estilo()
    datos = json.loads(DATOS.read_text(encoding="utf-8"))
    sprints = datos["sprints"]
    for numero, clave in enumerate(["4", "37", "38", "39"], 1):
        burndown(numero, sprints[clave])
    burnup_cierre(sprints["72"])
    velocidad(datos["velocidad"])
    burnup_proyecto(sprints)


if __name__ == "__main__":
    main()
