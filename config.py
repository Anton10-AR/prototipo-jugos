"""Parámetros del negocio. Todos los valores salen del Excel del proyecto
(hojas 'Costos Directos e Indirectos' e 'Ingresos Efectivos') y de la
descripción del proceso (sección 2.4). Cambiar aquí si el Excel cambia."""

BOTELLAS_POR_TANDA = 20          # 20 botellas de 475 ml = 9,5 L
PRECIO_VENTA = 25.0              # Bs por botella (Excel, Ingresos Efectivos)
VIDA_UTIL_DIAS = 3               # el jugo dura 3 a 5 días; se usa el valor prudente
ALERTA_DIAS = 1                  # se avisa cuando falta 1 día o menos para vencer

# (insumo, unidad, cantidad por botella, precio por unidad en Bs)
# El precio por kg sale de: precio del montón / peso del montón (ver Excel).
RECETA = [
    ("Espinaca",              "kg", 0.130, 5 / 0.3),
    ("Apio",                  "kg", 0.083, 2 / 0.22),
    ("Perejil",               "kg", 0.030, 2 / 0.07),
    ("Hinojo",                "kg", 0.020, 2 / 0.09),
    ("Rúcula",                "kg", 0.010, 2 / 0.06),
    ("Jengibre",              "kg", 0.002, 5 / 0.085),
    ("Manzana",               "kg", 0.150, 5 / 0.15),
    ("Kiwi",                  "kg", 0.050, (20 / 3) / 0.06),
    ("Limón",                 "u",  0.500, 10 / 12),
    ("Menta (infusión)",      "L",  0.150, 2 / 0.6),
    ("Botella plástica 475 ml", "u", 1.0,  1.25),
    ("Tapa",                  "u",  1.0,  0.50),
    ("Etiqueta",              "u",  1.0,  0.12),
]

# Etapas de una tanda y su tiempo en minutos (sección 2.4.1, DAP)
ETAPAS = [
    ("Recepción y selección", 10),
    ("Lavado y desinfección", 15),
    ("Corte y preparación", 20),
    ("Prensado en frío", 75),
    ("Envasado, tapado y etiquetado", 30),
    ("Limpieza del equipo", 20),
]
