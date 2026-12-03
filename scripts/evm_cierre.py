"""ECL-130: análisis de valor ganado (EVM) del cierre de EcoLogística Lima.

Lee las horas reales del formulario de cierre
(``docs/04 Cierre/datos/horas-y-animo.csv``) y escribe
``docs/04 Cierre/datos/evm-por-sprint.csv`` con PV, EV y AC acumulados por
sprint y sus índices. También imprime las cifras del reporte 03 (periodo
actual, acumulado actual y acumulado anterior, los tres EAC, ETC y VAC).

Criterios (explicados en el reporte 03):

- BAC = USD 114 000: subtotal del presupuesto sin la contingencia de
  USD 13 680, que no entra en PV, EV ni AC.
- PV: el BAC repartido en forma lineal entre el inicio (31/08/2026) y el
  cierre académico (18/12/2026) del cronograma del Acta (16 semanas).
- EV: BAC × SP finalizados de la línea base / 115 SP de la línea base
  (12 historias y 8 enablers del backlog del 11/09/2026). El trabajo que se
  agregó después (Green IT, inspecciones, documentos) no suma valor ganado.
- AC: horas reales de cada integrante × tarifa de su rol en el presupuesto,
  más el gasto real en licencias e infraestructura (USD 0: planes gratuitos).

Solo usa la librería estándar. Uso::

    python scripts/evm_cierre.py
    python scripts/evm_cierre.py --corte 2026-12-04
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATOS = ROOT / "docs" / "04 Cierre" / "datos"
HORAS_CSV = DATOS / "horas-y-animo.csv"
EVM_CSV = DATOS / "evm-por-sprint.csv"

# docs/02 Planificación/04 Presupuesto del proyecto V_1_0_0.md
BAC = 114_000.00
CONTINGENCIA = 13_680.00
GASTO_NO_LABORAL_REAL = 0.00  # Jira, GitHub, SonarCloud y Render en planes gratuitos

# Tarifa USD/h del rol del presupuesto que corresponde a cada integrante.
TARIFAS = {
    "Julio Naupari": ("Project Manager", 40.00),
    "Antony Munive": ("Senior Backend / Optimization Developer", 50.00),
    "José Delgadillo": ("Frontend Developer", 35.00),
    "Giancarlo Soto": ("UI/UX Designer", 30.00),
    "Frank Yupanqui": ("QA Engineer (BDD y criterios de aceptación)", 30.00),
}

# Cronograma del Acta de constitución V_1_1_0 (16 semanas).
INICIO_PLAN = date(2026, 8, 31)
FIN_PLAN = date(2026, 12, 18)

# docs/02 Planificación/02 Artefactos Jira V_1_0_0.md: 68 SP + 47 SP.
SP_LINEA_BASE = 115


@dataclass(frozen=True)
class Sprint:
    clave: str
    nombre: str
    fin: date
    sp_linea_base: int  # SP de la línea base finalizados en el sprint (Jira)


# Fin de cada periodo según Jira; el último se corta en la fecha del cálculo.
SPRINTS = (
    Sprint("S1", "Sprint 1 - Base Operativa", date(2026, 10, 8), 28),
    Sprint("S2", "Sprint 2 - Gestión operativa", date(2026, 10, 25), 27),
    Sprint("S3", "Sprint 3 - Calidad y Seguridad", date(2026, 11, 3), 5),
    Sprint("S4", "Sprint 4 - Rutas y Cierre MVP", date(2026, 11, 20), 39),
    Sprint("Cierre", "Sprint 5 - Cierre del proyecto", date(2026, 12, 4), 5),
)


@dataclass(frozen=True)
class Fila:
    sprint: str
    fecha_fin: date
    pv: float
    ev: float
    ac: float

    @property
    def sv(self) -> float:
        return self.ev - self.pv

    @property
    def cv(self) -> float:
        return self.ev - self.ac

    @property
    def spi(self) -> float:
        return self.ev / self.pv

    @property
    def cpi(self) -> float:
        return self.ev / self.ac

    @property
    def csi(self) -> float:
        return self.spi * self.cpi


def pv_acumulado(corte: date, bac: float = BAC) -> float:
    """Valor planificado lineal entre el inicio y el fin del cronograma."""
    if corte <= INICIO_PLAN:
        return 0.0
    if corte >= FIN_PLAN:
        return bac
    total = (FIN_PLAN - INICIO_PLAN).days
    return bac * (corte - INICIO_PLAN).days / total


def ev_acumulado(sp_finalizados: int, bac: float = BAC) -> float:
    return bac * sp_finalizados / SP_LINEA_BASE


def costo_por_sprint(filas_csv: list[dict[str, str]]) -> dict[str, float]:
    """Horas × tarifa del rol, sumadas por sprint."""
    costo: dict[str, float] = {s.clave: 0.0 for s in SPRINTS}
    for fila in filas_csv:
        integrante = fila["integrante"]
        if integrante not in TARIFAS:
            raise ValueError(f"Integrante sin tarifa: {integrante}")
        if fila["sprint"] not in costo:
            raise ValueError(f"Sprint desconocido: {fila['sprint']}")
        horas = float(fila["horas"])
        if horas < 0:
            raise ValueError(f"Horas negativas para {integrante}")
        costo[fila["sprint"]] += horas * TARIFAS[integrante][1]
    return costo


def calcular(filas_csv: list[dict[str, str]], corte: date) -> list[Fila]:
    costo = costo_por_sprint(filas_csv)
    filas: list[Fila] = []
    sp = 0
    ac = GASTO_NO_LABORAL_REAL
    for sprint in SPRINTS:
        fin = min(sprint.fin, corte)
        sp += sprint.sp_linea_base
        ac += costo[sprint.clave]
        filas.append(Fila(sprint.clave, fin, pv_acumulado(fin), ev_acumulado(sp), ac))
    return filas


def eac(bac: float, ac: float, ev: float, cpi: float, spi: float) -> dict[str, float]:
    return {
        "EAC1 = BAC / CPI": bac / cpi,
        "EAC2 = BAC / (CPI × SPI)": bac / (cpi * spi),
        "EAC3 = AC + (BAC - EV) / (CPI × SPI)": ac + (bac - ev) / (cpi * spi),
    }


def leer_horas(ruta: Path = HORAS_CSV) -> list[dict[str, str]]:
    with ruta.open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def escribir(filas: list[Fila], ruta: Path = EVM_CSV) -> None:
    with ruta.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(
            [
                "sprint",
                "fecha_fin",
                "PV_acum",
                "EV_acum",
                "AC_acum",
                "SV",
                "CV",
                "SPI",
                "CPI",
                "CSI",
            ]
        )
        for f in filas:
            w.writerow(
                [
                    f.sprint,
                    f.fecha_fin.isoformat(),
                    f"{f.pv:.2f}",
                    f"{f.ev:.2f}",
                    f"{f.ac:.2f}",
                    f"{f.sv:.2f}",
                    f"{f.cv:.2f}",
                    f"{f.spi:.2f}",
                    f"{f.cpi:.2f}",
                    f"{f.csi:.2f}",
                ]
            )


def usd(valor: float) -> str:
    return f"USD {valor:,.2f}"


def resumen(filas: list[Fila]) -> str:
    actual, anterior = filas[-1], filas[-2]
    lineas = [
        f"Corte: {actual.fecha_fin.isoformat()} | BAC {usd(BAC)} "
        f"(contingencia aparte: {usd(CONTINGENCIA)})",
        "",
    ]
    periodo = {
        "PV": actual.pv - anterior.pv,
        "EV": actual.ev - anterior.ev,
        "AC": actual.ac - anterior.ac,
    }
    periodo["SV"] = periodo["EV"] - periodo["PV"]
    periodo["CV"] = periodo["EV"] - periodo["AC"]
    lineas.append("Métrica | Periodo actual | Acumulado actual | Acumulado anterior")
    for m in ("PV", "EV", "AC", "SV", "CV"):
        a, b = (getattr(actual, m.lower()), getattr(anterior, m.lower()))
        lineas.append(f"{m} | {usd(periodo[m])} | {usd(a)} | {usd(b)}")
    spi_periodo = periodo["EV"] / periodo["PV"]
    cpi_periodo = periodo["EV"] / periodo["AC"]
    lineas.append(f"SPI | {spi_periodo:.2f} | {actual.spi:.2f} | {anterior.spi:.2f}")
    lineas.append(f"CPI | {cpi_periodo:.2f} | {actual.cpi:.2f} | {anterior.cpi:.2f}")
    lineas += [
        "",
        f"PV/BAC {actual.pv / BAC:.2%} | EV/BAC {actual.ev / BAC:.2%} | "
        f"AC/BAC {actual.ac / BAC:.2%}",
        "",
    ]
    for nombre, valor in eac(BAC, actual.ac, actual.ev, actual.cpi, actual.spi).items():
        lineas.append(
            f"{nombre}: {usd(valor)} | ETC {usd(valor - actual.ac)} | "
            f"VAC {usd(BAC - valor)}"
        )
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--corte",
        type=date.fromisoformat,
        default=date(2026, 12, 2),
        help="fecha de corte del periodo actual (AAAA-MM-DD)",
    )
    args = parser.parse_args(argv)
    filas = calcular(leer_horas(), args.corte)
    escribir(filas)
    sys.stdout.reconfigure(encoding="utf-8")
    print(resumen(filas))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
