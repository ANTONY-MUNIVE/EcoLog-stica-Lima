"""Verifica datos inválidos y generación real de los PNG de ECL-131.

python -m unittest discover -s scripts/tests -p test_graficos_cierre.py
"""

from __future__ import annotations

import csv
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "graficos_cierre.py"
SPEC = importlib.util.spec_from_file_location("graficos_cierre", SCRIPT)
graficos = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = graficos
SPEC.loader.exec_module(graficos)


class GraficosCierreTests(unittest.TestCase):
    def test_csv_invalido(self) -> None:
        campos = [
            "sprint",
            "fecha_fin",
            "PV_acum",
            "EV_acum",
            "AC_acum",
            "SPI",
            "CPI",
            "CSI",
        ]
        base = ["S1", "2026-10-08", "100", "90", "80", ".9", "1.125", "1.01"]
        casos = [
            [],
            [base, base],
            [base, ["S2", "2026-10-07", *base[2:]]],
            [["", *base[1:]]],
        ]
        for valor in ("nan", "inf", "-1", "0"):
            casos.append([[*base[:2], valor, *base[3:]]])
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / "evm.csv"
            for filas in casos:
                with self.subTest(filas=filas):
                    with ruta.open("w", encoding="utf-8", newline="") as archivo:
                        writer = csv.writer(archivo)
                        writer.writerow(campos)
                        writer.writerows(filas)
                    with self.assertRaises(ValueError):
                        graficos.leer(ruta)

    def test_genera_tres_png_sin_modificar_csv(self) -> None:
        original = graficos.CSV.read_bytes()
        filas = graficos.leer()
        self.assertEqual(filas[-1].nombre, "Cierre")
        self.assertAlmostEqual(filas[-1].ev / graficos.BAC, 0.9043478)
        with tempfile.TemporaryDirectory() as temporal:
            with patch.object(graficos, "IMG", Path(temporal)):
                graficos.main()
            imagenes = list(Path(temporal).glob("*.png"))
            self.assertEqual(len(imagenes), 3)
            for ruta in imagenes:
                with Image.open(ruta) as imagen:
                    self.assertEqual(imagen.size, (1600, 900))
                    self.assertEqual(
                        imagen.convert("RGB").getpixel((0, 0)), (255, 255, 255)
                    )
        self.assertEqual(graficos.CSV.read_bytes(), original)

    def test_fronteras_del_semaforo(self) -> None:
        """Genera los tres estados incluso si otro corte trae índices bajos."""
        fila = graficos.Sprint(
            "Prueba",
            graficos.date(2026, 12, 2),
            100,
            graficos.BAC * 0.85,
            100,
            0.84,
            0.95,
            0.8,
        )
        with tempfile.TemporaryDirectory() as temporal:
            with patch.object(graficos, "IMG", Path(temporal)):
                graficos.medidores([fila])
            self.assertTrue((Path(temporal) / "tablero-medidores.png").is_file())


if __name__ == "__main__":
    unittest.main()
