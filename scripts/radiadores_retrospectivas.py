r"""ECL-132: tres citas por sprint y composición de capturas existentes.

Desde la raíz, sin cambiar dependencias de la aplicación (PowerShell)::

    python -m venv .tmp-ecl132/venv
    .\.tmp-ecl132\venv\Scripts\python.exe -m pip install matplotlib==3.11.2
    .\.tmp-ecl132\venv\Scripts\python.exe scripts/radiadores_retrospectivas.py

Solo escribe dos PNG nuevos en docs/04 Cierre/img/. No modifica las fuentes.
Las citas se verifican contra las retrospectivas antes de generar las imágenes.
"""

import re
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "docs/04 Cierre/img"
RETROS = ROOT / "docs/03 Implementación"
FILAS = [
    (
        "Sprint 1 · análisis previo; acciones propuestas",
        RETROS / "Sprint 01/04 Retrospectiva del Sprint V_1_0_0.md",
        (
            "Los README de backend y frontend documentan configuración de CORS, roles y límites de la interfaz de vehículos, lo que ayuda a preparar una demostración fiel.",
            "Reproducibilidad no comprobada por otra persona",
            "Validación cruzada del README de ECL-29 en un entorno limpio, anotando comandos y resultados sin secretos.",
        ),
    ),
    (
        "Sprint 2 · retrospectiva al cierre del 25/10",
        RETROS / "Sprint 02/04 Retrospectiva del Sprint V_1_0_0.md",
        (
            "la colaboración entre líneas resolvió bloqueos, como la colisión de migraciones del 09/10, corregida el mismo día.",
            "El cierre se concentró al final y no reflejó el avance real",
            "Ratificar las BDD antes de implementar",
        ),
    ),
    (
        "Sprint 3 · acciones A9–A13 registradas",
        RETROS / "Sprint 03/02 Retrospectiva del Sprint V_1_0_0.md",
        (
            "El CI con base de datos real detecta lo que las pruebas unitarias no ven.",
            "Varias aprobaciones se dieron sin comentario sobre lo revisado",
            "Cortar el alcance de un PR de más de 10 archivos o con más de un día abierto, con ticket para el resto",
        ),
    ),
    (
        "Sprint 4 · corte del 19/11; acción A22",
        ROOT / "docs/03 Inplementación/Sprint 4/02 Retrospectiva del Sprint V_1_0_0.md",
        (
            "Medimos antes de afirmar.",
            "Jira volvió a ir detrás de GitHub.",
            "Al abrir un PR, su ticket pasa a «En curso»; al integrarlo, a «Finalizada», el mismo día",
        ),
    ),
]


def normalizar(texto: str) -> str:
    return re.sub(r"\s+", " ", texto.replace("**", "")).strip()


def retrospectivas() -> None:
    fig, axes = plt.subplots(4, 3, figsize=(16, 12), dpi=150)
    fig.patch.set_facecolor("white")
    fig.suptitle("Retrospectivas · EcoLogística Lima", x=0.04, ha="left", fontsize=23)
    titulos = ("Qué funcionó", "Qué mejorar", "Acciones")
    for fila, (titulo, fuente, citas) in enumerate(FILAS):
        original = normalizar(fuente.read_text(encoding="utf-8"))
        for columna, cita in enumerate(citas):
            if normalizar(cita) not in original:
                raise ValueError(f"Cita no encontrada en {fuente}: {cita}")
            ax = axes[fila, columna]
            ax.set_facecolor(("#eef7f0", "#fff5e6", "#edf3fc")[columna])
            ax.set_xticks([])
            ax.set_yticks([])
            for borde in ax.spines.values():
                borde.set_color("#ced5df")
            if fila == 0:
                ax.set_title(titulos[columna], fontsize=17, pad=30, loc="left")
            if columna == 0:
                ax.text(
                    0, 1.06, titulo, transform=ax.transAxes, fontsize=11, weight="bold"
                )
            ax.text(
                0.05,
                0.9,
                textwrap.fill(f"«{cita}»", width=43),
                va="top",
                fontsize=12,
                color="#172b4d",
                linespacing=1.5,
            )
            ax.text(0.05, 0.05, f"Fuente: retrospectiva S{fila + 1}", fontsize=9)
    fig.text(
        0.04,
        0.025,
        "Tres entradas textuales por sprint. Las acciones citadas no implican cumplimiento verificado.\n"
        "Fuentes: docs/03 Implementación/Sprint 01–03 y docs/03 Inplementación/Sprint 4; rutas exactas en el script y el informe.",
        fontsize=10,
        color="#344563",
    )
    fig.subplots_adjust(
        left=0.04, right=0.98, top=0.88, bottom=0.1, hspace=0.35, wspace=0.08
    )
    fig.savefig(IMG / "radiador-retrospectivas.png")
    plt.close(fig)


def tablero() -> None:
    fuentes = [IMG / f"tablero-sprint4-{i}.png" for i in (1, 2, 3)]
    font_path = matplotlib.font_manager.findfont("DejaVu Sans")
    fuente = ImageFont.truetype(font_path, 20)
    ancho, alto_cabecera = 1024, 88
    partes = []
    for ruta in fuentes:
        with Image.open(ruta) as original:
            partes.append(original.convert("RGB").resize((ancho, original.height * 2)))
    salida = Image.new(
        "RGB", (ancho, sum(p.height for p in partes) + alto_cabecera * 3), "white"
    )
    draw, y = ImageDraw.Draw(salida), 0
    for numero, parte in enumerate(partes, 1):
        draw.text(
            (16, y + 12),
            f"Jira · Sprint 4 · captura {numero}/3 · insumo del 25/11/2026",
            font=fuente,
            fill="#172b4d",
        )
        draw.text(
            (16, y + 42),
            f"Fuente: tablero-sprint4-{numero}.png · composición, sin actualizar estados",
            font=fuente,
            fill="#344563",
        )
        salida.paste(parte, (0, y + alto_cabecera))
        y += alto_cabecera + parte.height
    salida.save(IMG / "radiador-tablero-sprint4.png")


if __name__ == "__main__":
    IMG.mkdir(parents=True, exist_ok=True)
    retrospectivas()
    tablero()
    print(
        "12 citas verificadas; generados radiador-retrospectivas.png y radiador-tablero-sprint4.png"
    )
