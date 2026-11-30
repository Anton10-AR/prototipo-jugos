"""Carga 10 pedidos de prueba (ficticios) en una base nueva: milagro_prueba.db
Uso:  python seed_prueba.py [--completo]   y luego   MILAGRO_DB=milagro_prueba.db python app.py"""
import os, sqlite3, sys
from datetime import date, timedelta

PEDIDOS = [("Cliente 01", 6), ("Cliente 02", 12), ("Cliente 03", 4), ("Cliente 04", 20),
           ("Cliente 05", 8), ("Cliente 06", 15), ("Cliente 07", 3), ("Cliente 08", 10),
           ("Cliente 09", 7), ("Cliente 10", 5)]

if __name__ == "__main__":
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "milagro_prueba.db")
    if os.path.exists(ruta):
        os.remove(ruta)
    os.environ["MILAGRO_DB"] = ruta
    import app
    with app.app.app_context():
        d = app.db()
        for cliente, n in PEDIDOS:
            d.execute("INSERT INTO pedido(cliente,cantidad,fecha_entrega) VALUES(?,?,?)",
                      (cliente, n, (date.today() + timedelta(days=1)).isoformat()))
        d.commit()
    if "--completo" in sys.argv:   # planifica, crea los 5 lotes y entrega los 10 pedidos
        c = app.app.test_client()
        c.post("/planificar")
        for i in range(1, len(PEDIDOS) + 1):
            c.post(f"/pedidos/{i}/entregar")
    print("Base de prueba creada:", ruta, "con", len(PEDIDOS), "pedidos,",
          sum(n for _, n in PEDIDOS), "botellas.")
