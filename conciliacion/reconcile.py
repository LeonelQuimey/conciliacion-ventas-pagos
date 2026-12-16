"""Corre la conciliación en SQL y arma el resumen."""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

SQL = Path(__file__).resolve().parent.parent / "sql" / "conciliacion.sql"
ESTADOS = ["CONCILIADO", "MONTO_DISTINTO", "PAGO_DUPLICADO", "SIN_PAGO", "PAGO_SIN_VENTA"]


def conciliar(con: sqlite3.Connection, tolerancia: float = 0.05) -> pd.DataFrame:
    sentencias = [s for s in SQL.read_text(encoding="utf-8").split(";") if s.strip()]
    for sentencia in sentencias:
        con.execute(sentencia, {"tolerancia": tolerancia} if ":tolerancia" in sentencia else {})
    con.commit()
    return pd.read_sql("SELECT * FROM resultado ORDER BY estado, id_venta", con)


def resumir(resultado: pd.DataFrame) -> pd.DataFrame:
    resumen = (
        resultado.groupby("estado")
        .agg(registros=("estado", "size"), diferencia_total=("diferencia", "sum"))
        .reindex(ESTADOS, fill_value=0)
        .reset_index()
    )
    resumen["diferencia_total"] = resumen["diferencia_total"].round(2)
    return resumen
