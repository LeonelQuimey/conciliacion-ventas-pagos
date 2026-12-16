"""Carga los datos en SQLite."""
from __future__ import annotations

import sqlite3

import pandas as pd


def cargar(con: sqlite3.Connection, ventas: pd.DataFrame, pagos: pd.DataFrame) -> None:
    con.executescript(
        """
        DROP TABLE IF EXISTS ventas;
        DROP TABLE IF EXISTS pagos;
        CREATE TABLE ventas (
            id_venta    TEXT PRIMARY KEY,
            fecha_venta TEXT NOT NULL,
            monto       REAL NOT NULL
        );
        CREATE TABLE pagos (
            id_pago    TEXT PRIMARY KEY,
            id_venta   TEXT NOT NULL,
            fecha_pago TEXT NOT NULL,
            monto      REAL NOT NULL
        );
        """
    )
    con.executemany("INSERT INTO ventas VALUES (?, ?, ?)", ventas.itertuples(index=False, name=None))
    con.executemany("INSERT INTO pagos VALUES (?, ?, ?, ?)", pagos.itertuples(index=False, name=None))
    con.commit()
