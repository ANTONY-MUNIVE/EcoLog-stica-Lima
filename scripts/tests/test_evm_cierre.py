"""Pruebas de scripts/evm_cierre.py (ECL-130).

Uso: python -m unittest discover -s scripts/tests
"""

from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import evm_cierre as evm  # noqa: E402


def horas(integrante: str, sprint: str, valor: str) -> dict[str, str]:
    return {
        "integrante": integrante,
        "rol": "-",
        "sprint": sprint,
        "horas": valor,
        "animo": "4",
    }


class IndicesTest(unittest.TestCase):
    def test_indices_con_numeros_conocidos(self) -> None:
        fila = evm.Fila("S1", date(2026, 10, 8), pv=1000.0, ev=800.0, ac=400.0)
        self.assertAlmostEqual(fila.sv, -200.0)
        self.assertAlmostEqual(fila.cv, 400.0)
        self.assertAlmostEqual(fila.spi, 0.8)
        self.assertAlmostEqual(fila.cpi, 2.0)
        self.assertAlmostEqual(fila.csi, 1.6)

    def test_eac_con_las_tres_formulas(self) -> None:
        resultado = evm.eac(bac=1000.0, ac=500.0, ev=400.0, cpi=0.8, spi=0.5)
        valores = list(resultado.values())
        self.assertAlmostEqual(valores[0], 1250.0)
        self.assertAlmostEqual(valores[1], 2500.0)
        self.assertAlmostEqual(valores[2], 500.0 + 600.0 / 0.4)


class ValoresTest(unittest.TestCase):
    def test_pv_lineal_y_acotado_al_bac(self) -> None:
        self.assertEqual(evm.pv_acumulado(evm.INICIO_PLAN), 0.0)
        self.assertEqual(evm.pv_acumulado(evm.FIN_PLAN), evm.BAC)
        mitad = evm.INICIO_PLAN + (evm.FIN_PLAN - evm.INICIO_PLAN) / 2
        self.assertAlmostEqual(
            evm.pv_acumulado(mitad), evm.BAC / 2, delta=evm.BAC / 200
        )

    def test_ev_es_proporcional_a_los_sp_de_la_linea_base(self) -> None:
        self.assertAlmostEqual(evm.ev_acumulado(evm.SP_LINEA_BASE), evm.BAC)
        self.assertAlmostEqual(evm.ev_acumulado(23), evm.BAC * 0.2)

    def test_la_linea_base_suma_los_sp_finalizados(self) -> None:
        self.assertLessEqual(
            sum(s.sp_linea_base for s in evm.SPRINTS), evm.SP_LINEA_BASE
        )


class CostoTest(unittest.TestCase):
    def test_costo_es_horas_por_tarifa_del_rol(self) -> None:
        costo = evm.costo_por_sprint(
            [
                horas("Antony Munive", "S1", "2"),
                horas("Julio Naupari", "S1", "1.5"),
                horas("José Delgadillo", "Cierre", "4"),
            ]
        )
        self.assertAlmostEqual(costo["S1"], 2 * 50 + 1.5 * 40)
        self.assertAlmostEqual(costo["Cierre"], 4 * 35)
        self.assertEqual(costo["S2"], 0.0)

    def test_rechaza_integrantes_y_sprints_desconocidos(self) -> None:
        with self.assertRaises(ValueError):
            evm.costo_por_sprint([horas("Otra Persona", "S1", "1")])
        with self.assertRaises(ValueError):
            evm.costo_por_sprint([horas("Antony Munive", "S9", "1")])
        with self.assertRaises(ValueError):
            evm.costo_por_sprint([horas("Antony Munive", "S1", "-1")])

    def test_calcular_acumula_y_corta_en_la_fecha_del_calculo(self) -> None:
        filas = evm.calcular(
            [horas("Frank Yupanqui", s.clave, "10") for s in evm.SPRINTS],
            corte=date(2026, 12, 2),
        )
        self.assertEqual([f.sprint for f in filas], [s.clave for s in evm.SPRINTS])
        self.assertEqual(filas[-1].fecha_fin, date(2026, 12, 2))
        self.assertAlmostEqual(filas[-1].ac, 5 * 10 * 30)
        self.assertTrue(
            all(a.ev <= b.ev and a.ac <= b.ac for a, b in zip(filas, filas[1:]))
        )


if __name__ == "__main__":
    unittest.main()
