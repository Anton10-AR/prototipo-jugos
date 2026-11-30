"""Milagro Verde: producción, pedidos y trazabilidad por lote.
Ejecutar:  python app.py   y abrir http://127.0.0.1:5000"""
import os
import sqlite3
from datetime import date

from flask import Flask, flash, g, redirect, render_template, request, url_for

import calculos
import config

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("MILAGRO_DB", os.path.join(BASE, "milagro.db"))

app = Flask(__name__)
app.secret_key = "prototipo-academico"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS pedido(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  cliente TEXT NOT NULL,
  cantidad INTEGER NOT NULL CHECK(cantidad > 0),
  fecha_entrega TEXT NOT NULL,
  estado TEXT NOT NULL DEFAULT 'pendiente');
CREATE TABLE IF NOT EXISTS lote(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  codigo TEXT NOT NULL UNIQUE,
  fecha_elab TEXT NOT NULL,
  fecha_venc TEXT NOT NULL,
  botellas INTEGER NOT NULL,
  descartadas INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS entrega(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  pedido_id INTEGER NOT NULL REFERENCES pedido(id),
  lote_id INTEGER NOT NULL REFERENCES lote(id),
  cantidad INTEGER NOT NULL);
"""

# stock de un lote = producidas - descartadas - entregadas
SQL_LOTES = """
SELECT l.*, l.botellas - l.descartadas -
       COALESCE((SELECT SUM(cantidad) FROM entrega WHERE lote_id = l.id), 0) AS stock
FROM lote l ORDER BY l.fecha_elab, l.id"""


def db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.executescript(ESQUEMA)
    return g.db


@app.teardown_appcontext
def cerrar(_):
    c = g.pop("db", None)
    if c:
        c.close()


def lotes_con_estado():
    filas = []
    for r in db().execute(SQL_LOTES):
        d = dict(r)
        d["estado"] = calculos.estado_lote(date.fromisoformat(r["fecha_venc"]))
        filas.append(d)
    return filas


def resumen():
    lotes = lotes_con_estado()
    pend = db().execute("SELECT COUNT(*) n, COALESCE(SUM(cantidad),0) b "
                        "FROM pedido WHERE estado='pendiente'").fetchone()
    vigente = sum(l["stock"] for l in lotes if l["estado"] != "vencido")
    merma = sum(l["stock"] for l in lotes if l["estado"] == "vencido") \
        + sum(l["descartadas"] for l in lotes)
    producidas = sum(l["botellas"] for l in lotes)
    return dict(lotes=lotes, pedidos_n=pend["n"], pedidos_b=pend["b"],
                stock=vigente, merma=merma, producidas=producidas,
                faltan=max(0, pend["b"] - vigente))


@app.route("/")
def tablero():
    r = resumen()
    costo = calculos.costo_por_botella()
    r.update(costo=costo, margen=config.PRECIO_VENTA - costo,
             por_vencer=[l for l in r["lotes"]
                         if l["estado"] == "por vencer" and l["stock"] > 0],
             pct_merma=(100 * r["merma"] / r["producidas"]) if r["producidas"] else 0)
    return render_template("tablero.html", **r)


@app.route("/pedidos", methods=["GET", "POST"])
def pedidos():
    if request.method == "POST":
        cliente = request.form["cliente"].strip()
        try:
            cantidad = int(request.form["cantidad"])
        except ValueError:
            cantidad = 0
        if not cliente or cantidad <= 0:
            flash("Escriba el cliente y una cantidad mayor que cero.", "error")
        else:
            db().execute("INSERT INTO pedido(cliente,cantidad,fecha_entrega) VALUES(?,?,?)",
                         (cliente, cantidad, request.form["fecha_entrega"]))
            db().commit()
            flash("Pedido registrado.", "ok")
        return redirect(url_for("pedidos"))
    filas = db().execute("SELECT * FROM pedido ORDER BY estado DESC, fecha_entrega, id").fetchall()
    return render_template("pedidos.html", pedidos=filas, hoy=date.today().isoformat())


@app.route("/pedidos/<int:pid>/entregar", methods=["POST"])
def entregar(pid):
    p = db().execute("SELECT * FROM pedido WHERE id=? AND estado='pendiente'", (pid,)).fetchone()
    if not p:
        flash("El pedido no existe o ya fue entregado.", "error")
        return redirect(url_for("pedidos"))
    disponibles = [(l["id"], l["stock"]) for l in lotes_con_estado()
                   if l["estado"] != "vencido" and l["stock"] > 0]
    asign = calculos.asignar_fifo(disponibles, p["cantidad"])
    if asign is None:
        flash("No hay stock vigente suficiente: planifique y cree lotes primero.", "error")
        return redirect(url_for("pedidos"))
    for lote_id, cant in asign:
        db().execute("INSERT INTO entrega(pedido_id,lote_id,cantidad) VALUES(?,?,?)",
                     (pid, lote_id, cant))
    db().execute("UPDATE pedido SET estado='entregado' WHERE id=?", (pid,))
    db().commit()
    flash("Pedido entregado. Quedó asociado a su(s) lote(s).", "ok")
    return redirect(url_for("pedidos"))


@app.route("/planificar", methods=["GET", "POST"])
def planificar():
    r = resumen()
    tandas = calculos.tandas_necesarias(r["faltan"])
    botellas = tandas * config.BOTELLAS_POR_TANDA
    if request.method == "POST":
        if tandas == 0:
            flash("No hace falta producir: el stock vigente cubre los pedidos.", "ok")
            return redirect(url_for("planificar"))
        hoy = date.today()
        n = db().execute("SELECT COUNT(*) FROM lote WHERE fecha_elab=?", (hoy.isoformat(),)).fetchone()[0]
        for i in range(tandas):
            codigo = f"L-{hoy:%Y%m%d}-{n + i + 1:02d}"
            db().execute("INSERT INTO lote(codigo,fecha_elab,fecha_venc,botellas) VALUES(?,?,?,?)",
                         (codigo, hoy.isoformat(),
                          calculos.fecha_vencimiento(hoy).isoformat(),
                          config.BOTELLAS_POR_TANDA))
        db().commit()
        flash(f"Se crearon {tandas} lote(s).", "ok")
        return redirect(url_for("lotes"))
    compras = calculos.lista_compras(botellas)
    return render_template("planificar.html", r=r, tandas=tandas, botellas=botellas,
                           sobrante=botellas - r["faltan"], compras=compras,
                           costo=sum(c[3] for c in compras),
                           minutos=tandas * calculos.minutos_por_tanda(),
                           etapas=config.ETAPAS)


@app.route("/lotes")
def lotes():
    return render_template("lotes.html", lotes=lotes_con_estado())


@app.route("/lotes/<int:lid>/descartar", methods=["POST"])
def descartar(lid):
    fila = next((l for l in lotes_con_estado() if l["id"] == lid), None)
    if fila and fila["stock"] > 0:
        db().execute("UPDATE lote SET descartadas = descartadas + ? WHERE id=?", (fila["stock"], lid))
        db().commit()
        flash(f"Se descartaron {fila['stock']} botellas del lote {fila['codigo']}.", "ok")
    return redirect(url_for("lotes"))


@app.route("/lotes/<int:lid>/etiqueta")
def etiqueta(lid):
    fila = next((l for l in lotes_con_estado() if l["id"] == lid), None)
    if not fila:
        return redirect(url_for("lotes"))
    entregas = db().execute(
        "SELECT p.cliente, e.cantidad FROM entrega e JOIN pedido p ON p.id=e.pedido_id "
        "WHERE e.lote_id=?", (lid,)).fetchall()
    return render_template("etiqueta.html", l=fila, entregas=entregas)


if __name__ == "__main__":
    app.run(debug=False)
