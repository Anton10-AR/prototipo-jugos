"""Cálculos puros (sin base de datos), fáciles de probar."""
import math
from datetime import date, timedelta

import config


def tandas_necesarias(botellas_faltantes):
    """Tandas completas para cubrir las botellas que faltan."""
    if botellas_faltantes <= 0:
        return 0
    return math.ceil(botellas_faltantes / config.BOTELLAS_POR_TANDA)


def lista_compras(botellas):
    """[(insumo, unidad, cantidad, costo)] para producir 'botellas' botellas."""
    return [(n, u, round(c * botellas, 3), round(c * botellas * p, 2))
            for n, u, c, p in config.RECETA]


def costo_por_botella():
    return sum(c * p for _, _, c, p in config.RECETA)


def minutos_por_tanda():
    return sum(m for _, m in config.ETAPAS)


def fecha_vencimiento(fecha_elab, dias=None):
    return fecha_elab + timedelta(days=dias or config.VIDA_UTIL_DIAS)


def estado_lote(fecha_venc, hoy=None):
    hoy = hoy or date.today()
    if fecha_venc < hoy:
        return "vencido"
    if (fecha_venc - hoy).days <= config.ALERTA_DIAS:
        return "por vencer"
    return "vigente"


def asignar_fifo(lotes, cantidad):
    """lotes: [(lote_id, stock)] ordenados del más antiguo al más nuevo.
    Devuelve [(lote_id, cantidad)] o None si no alcanza el stock."""
    asignacion, falta = [], cantidad
    for lote_id, stock in lotes:
        if falta == 0:
            break
        usar = min(stock, falta)
        if usar > 0:
            asignacion.append((lote_id, usar))
            falta -= usar
    return asignacion if falta == 0 else None
