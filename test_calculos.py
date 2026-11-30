"""Pruebas de los cálculos contra las cifras del Excel del proyecto."""
import unittest
from datetime import date

import calculos


class TestCalculos(unittest.TestCase):
    def test_lista_de_compras_de_una_tanda(self):
        esperado = {"Espinaca": 2.6, "Apio": 1.66, "Perejil": 0.6, "Hinojo": 0.4,
                    "Rúcula": 0.2, "Jengibre": 0.04, "Manzana": 3.0, "Kiwi": 1.0,
                    "Limón": 10, "Menta (infusión)": 3.0}
        obtenido = {n: c for n, _, c, _ in calculos.lista_compras(20)}
        for insumo, cant in esperado.items():
            self.assertAlmostEqual(obtenido[insumo], cant, places=3, msg=insumo)
        self.assertEqual(obtenido["Tapa"], 20)

    def test_costo_por_botella_coincide_con_el_excel(self):
        # Excel: 540.480,06 Bs de insumos y envases / 30.000 botellas
        self.assertAlmostEqual(calculos.costo_por_botella(), 540480.06 / 30000, places=3)

    def test_tiempo_de_una_tanda(self):
        self.assertEqual(calculos.minutos_por_tanda(), 170)

    def test_tandas_necesarias(self):
        for faltan, tandas in [(-5, 0), (0, 0), (1, 1), (20, 1), (21, 2), (45, 3), (60, 3)]:
            self.assertEqual(calculos.tandas_necesarias(faltan), tandas, faltan)

    def test_vencimiento_y_estado(self):
        self.assertEqual(calculos.fecha_vencimiento(date(2026, 11, 30)), date(2026, 12, 3))
        hoy = date(2026, 12, 1)
        self.assertEqual(calculos.estado_lote(date(2026, 11, 30), hoy), "vencido")
        self.assertEqual(calculos.estado_lote(date(2026, 12, 2), hoy), "por vencer")
        self.assertEqual(calculos.estado_lote(date(2026, 12, 5), hoy), "vigente")

    def test_fifo(self):
        lotes = [(1, 5), (2, 20), (3, 20)]
        self.assertEqual(calculos.asignar_fifo(lotes, 30), [(1, 5), (2, 20), (3, 5)])
        self.assertEqual(calculos.asignar_fifo(lotes, 3), [(1, 3)])
        self.assertIsNone(calculos.asignar_fifo(lotes, 46))


if __name__ == "__main__":
    unittest.main()
