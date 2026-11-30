"""Prueba del flujo completo: pedido -> planificación -> lote -> entrega -> trazabilidad."""
import os, tempfile, unittest

_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
os.environ["MILAGRO_DB"] = _tmp.name
import app as a  # noqa: E402


class TestFlujo(unittest.TestCase):
    def setUp(self):
        a.app.config["TESTING"] = True
        self.c = a.app.test_client()

    def pedido(self, cliente, n):
        return self.c.post("/pedidos", data={"cliente": cliente, "cantidad": n,
                                              "fecha_entrega": "2026-12-01"}, follow_redirects=True)

    def test_flujo(self):
        for cl, n in [("Ana", 15), ("Luis", 30), ("Rosa", 5)]:
            self.pedido(cl, n)
        r = self.c.get("/planificar").get_data(as_text=True)
        self.assertIn("<b>3</b> tanda(s)", r)          # 50 botellas -> 3 tandas de 20
        self.assertIn("510 min", r)                      # 3 x 170
        self.c.post("/planificar", follow_redirects=True)
        with a.app.app_context():
            lotes = a.lotes_con_estado()
        self.assertEqual([l["stock"] for l in lotes], [20, 20, 20])
        self.c.post("/pedidos/1/entregar")
        self.c.post("/pedidos/2/entregar")
        with a.app.app_context():
            stocks = [l["stock"] for l in a.lotes_con_estado()]
            ent = a.db().execute("SELECT lote_id,cantidad FROM entrega WHERE pedido_id=2 ORDER BY id").fetchall()
        # pedido 1 (15) sale del lote 1; pedido 2 (30) toma 5 del lote 1, 20 del 2 y 5 del 3
        self.assertEqual(stocks, [0, 0, 15])
        self.assertEqual([(e["lote_id"], e["cantidad"]) for e in ent], [(1, 5), (2, 20), (3, 5)])
        # el pedido 3 (5 botellas) sí alcanza con las 15 que quedan
        self.c.post("/pedidos/3/entregar")
        with a.app.app_context():
            self.assertEqual(sum(l["stock"] for l in a.lotes_con_estado()), 10)

    def test_sin_stock(self):
        self.pedido("Grande", 500)
        r = self.c.post("/pedidos/4/entregar", follow_redirects=True).get_data(as_text=True)
        self.assertIn("No hay stock vigente suficiente", r)

    def test_validaciones(self):
        r = self.pedido("", 5).get_data(as_text=True)
        self.assertIn("Escriba el cliente", r)
        r = self.pedido("X", 0).get_data(as_text=True)
        self.assertIn("mayor que cero", r)
        r = self.c.post("/pedidos/999/entregar", follow_redirects=True).get_data(as_text=True)
        self.assertIn("no existe", r)


if __name__ == "__main__":
    unittest.main()
