r"""ECL-131: tres tableros reproducibles desde el CSV de ECL-130.

Instalación aislada desde la raíz (PowerShell)::

    python -m venv .tmp-graficos-cierre
    .\.tmp-graficos-cierre\Scripts\python.exe -m pip install matplotlib==3.11.2
    .\.tmp-graficos-cierre\Scripts\python.exe scripts/graficos_cierre.py

No modifica los datos ni las dependencias del backend o frontend. El último
registro es el corte real del cierre, aunque el sprint aún no haya terminado.
BAC: subtotal de docs/02 Planificación/04 Presupuesto del proyecto V_1_0_0.md.
SPI, CPI y CSI se leen del CSV: su redondeo puede impedir que SPI × CPI
coincida exactamente con CSI. No se recalculan a partir de índices redondeados.
La captura del flujo acumulado de Jira se incorpora por separado.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "docs/04 Cierre/datos/evm-por-sprint.csv"
IMG = ROOT / "docs/04 Cierre/img"
BAC = 114_000.0  # Sin la reserva de contingencia de USD 13 680.
AZUL, NARANJA, MORADO = "#0072B2", "#B35C00", "#7C3A88"


@dataclass(frozen=True)
class Sprint:
    nombre: str
    fecha: date
    pv: float
    ev: float
    ac: float
    spi: float
    cpi: float
    csi: float


def leer(ruta: Path = CSV) -> list[Sprint]:
    """Rechaza valores ausentes, no finitos o fechas fuera de orden."""
    filas = []
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        for fila in csv.DictReader(archivo):
            valores = [
                float(fila[c])
                for c in ("PV_acum", "EV_acum", "AC_acum", "SPI", "CPI", "CSI")
            ]
            if not all(math.isfinite(v) and v > 0 for v in valores):
                raise ValueError("PV, EV, AC e índices deben ser positivos y finitos")
            sprint = Sprint(
                fila["sprint"].strip(), date.fromisoformat(fila["fecha_fin"]), *valores
            )
            if not sprint.nombre or any(s.nombre == sprint.nombre for s in filas):
                raise ValueError("Cada sprint debe tener un nombre único")
            if filas and sprint.fecha <= filas[-1].fecha:
                raise ValueError("Las fechas deben estar en orden creciente")
            filas.append(sprint)
    if not filas:
        raise ValueError("El CSV no contiene sprints")
    return filas


def numero(valor: float, decimales: int = 2) -> str:
    return f"{valor:,.{decimales}f}".replace(",", " ").replace(".", ",")


def lienzo(titulo: str) -> tuple[Figure, Axes]:
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100, facecolor="white")
    ax.set_title(titulo, loc="left", fontsize=21, fontweight="bold", pad=28)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.18)
    ax.set_axisbelow(True)
    return fig, ax


def guardar(fig: Figure, nombre: str, filas: list[Sprint]) -> None:
    fig.text(
        0.06,
        0.035,
        "Fuente: evm-por-sprint.csv (ECL-130). "
        f"Corte: {filas[-1].fecha:%d/%m/%Y}. BAC: USD 114 000; "
        "contingencia excluida.",
        fontsize=12,
    )
    medidor = nombre == "tablero-medidores.png"
    fig.subplots_adjust(
        left=0.18 if medidor else 0.11,
        right=0.94,
        bottom=0.29 if medidor else 0.19,
        top=0.85,
    )
    IMG.mkdir(parents=True, exist_ok=True)
    fig.savefig(IMG / nombre, dpi=100, facecolor="white")
    plt.close(fig)
    print(nombre)


def tendencia(filas: list[Sprint]) -> None:
    fig, ax = lienzo("Valor ganado: tendencia acumulada por sprint")
    for campo, etiqueta, color, marcador, linea in (
        ("pv", "PV · Valor planificado", AZUL, "o", "--"),
        ("ev", "EV · Valor ganado", NARANJA, "s", "-"),
        ("ac", "AC · Costo real", MORADO, "^", "-."),
    ):
        valores = [getattr(f, campo) for f in filas]
        ax.plot(
            [f.fecha for f in filas],
            valores,
            label=etiqueta,
            color=color,
            marker=marcador,
            linestyle=linea,
            lw=3,
            ms=9,
        )
        ax.annotate(
            numero(valores[-1]),
            (filas[-1].fecha, valores[-1]),
            xytext=(0, 12),
            textcoords="offset points",
            ha="center",
            color=color,
            fontweight="bold",
        )
    ax.axhline(BAC, color="#333333", ls=":", lw=2, label="BAC · USD 114 000")
    ax.set_xticks(
        [f.fecha for f in filas], [f"{f.nombre}\n{f.fecha:%d/%m/%Y}" for f in filas]
    )
    ax.set_xlabel("Fin del sprint / fecha de corte para Cierre", labelpad=12)
    ax.set_ylabel("Valor acumulado (USD)")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 0)))
    ax.set_ylim(0, max(BAC, *(f.ev for f in filas)) * 1.2)
    ax.margins(x=0.09)
    ax.legend(loc="upper left", ncols=2, fontsize=12)
    guardar(fig, "tablero-evm-tendencia.png", filas)


def burbujas(filas: list[Sprint]) -> None:
    fig, ax = lienzo("Costo y cronograma: área de burbuja proporcional a CSI")
    xmax = max(1.3, max(f.spi for f in filas) * 1.18)
    ymax = max(1.4, max(f.cpi for f in filas) * 1.25)
    ax.set(
        xlim=(0, xmax),
        ylim=(0, ymax),
        xlabel="SPI · EV / PV (índice)",
        ylabel="CPI · EV / AC (índice)",
    )
    ax.axvline(1, color="#333333", ls="--", lw=1.5)
    ax.axhline(1, color="#333333", ls="--", lw=1.5)
    for x, y, texto in (
        (0.02, ymax - 0.25, "Atrasado y bajo presupuesto"),
        (1.02, ymax - 0.25, "Adelantado y\nbajo presupuesto"),
        (0.02, 0.2, "Atrasado y sobre presupuesto"),
        (1.02, 0.2, "Adelantado y\nsobre presupuesto"),
    ):
        ax.text(x, y, texto, fontsize=11, va="bottom", color="#444444")
    colores = [AZUL, NARANJA, MORADO, "#00785A", "#555555"]
    for i, f in enumerate(filas):
        ax.scatter(
            f.spi,
            f.cpi,
            s=f.csi * 360,
            color=colores[i % 5],
            alpha=0.55,
            edgecolors="#222222",
            linewidths=1.5,
        )
        ax.annotate(
            f"{f.nombre} · CSI {numero(f.csi)}",
            (f.spi, f.cpi),
            xytext=(0, 48 if i % 2 == 0 else -53),
            textcoords="offset points",
            ha="center",
            fontsize=12,
            fontweight="bold",
            bbox={"facecolor": "white", "alpha": 0.85, "edgecolor": "none", "pad": 2},
            arrowprops={"arrowstyle": "-", "color": "#444444"},
        )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 1)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 1)))
    fig.text(
        0.11,
        0.105,
        "CSI = SPI × CPI antes del redondeo. "
        "CPI alto: diferencia de valorización empresarial/académica.",
        fontsize=12,
    )
    guardar(fig, "tablero-burbujas-spi-cpi.png", filas)


def medidores(filas: list[Sprint]) -> None:
    ultimo = filas[-1]
    fig, ax = lienzo(f"Estado al {ultimo.fecha:%d/%m/%Y}: índices y avance ganado")
    valores = [ultimo.spi, ultimo.cpi, ultimo.ev / BAC]
    limite = max(1.2, max(valores) * 1.2)
    for inicio, fin, color, patron, etiqueta in (
        (0, 0.85, "#F4CBC5", "///", "Rojo: < 0,85"),
        (0.85, 0.95, "#F6D88C", "...", "Ámbar: ≥ 0,85 y < 0,95"),
        (0.95, limite, "#CCE5DC", "\\\\", "Verde: ≥ 0,95"),
    ):
        ax.axvspan(
            inicio,
            fin,
            facecolor=color,
            hatch=patron,
            edgecolor="#888888",
            alpha=0.5,
            label=etiqueta,
        )
    for y, valor in enumerate(valores):
        estado = "Verde" if valor >= 0.95 else "Ámbar" if valor >= 0.85 else "Rojo"
        texto = numero(valor) if y < 2 else f"{numero(valor * 100)} %"
        ax.barh(y, valor, height=0.18, color=AZUL, edgecolor="#222222")
        ax.plot(valor, y, "D", color="#222222", ms=9)
        ax.text(
            valor + limite * 0.025,
            y,
            f"{texto} · {estado}",
            va="center",
            fontweight="bold",
            fontsize=14,
        )
    ax.axvline(1, color="#222222", ls="--", label="Referencia: 1,00 / 100 %")
    ax.set_yticks([0, 1, 2], ["SPI (EV / PV)", "CPI (EV / AC)", "Avance (EV / BAC)"])
    ax.set(
        xlim=(0, limite),
        ylim=(2.65, -0.65),
        xlabel="Índice / proporción del BAC (1,00 = 100 %)",
    )
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: numero(v, 1)))
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncols=2, fontsize=12)
    guardar(fig, "tablero-medidores.png", filas)


def main() -> None:
    plt.rcParams.update({"font.size": 14, "font.family": "DejaVu Sans"})
    filas = leer()
    tendencia(filas)
    burbujas(filas)
    medidores(filas)


if __name__ == "__main__":
    main()
