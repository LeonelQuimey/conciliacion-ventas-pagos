"""Lee y valida los archivos de origen."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

COLUMNAS_VENTAS = ["id_venta", "fecha_venta", "monto"]
COLUMNAS_PAGOS = ["id_pago", "id_venta", "fecha_pago", "monto"]


def _leer(ruta: Path, columnas: list[str], columna_fecha: str) -> pd.DataFrame:
    df = pd.read_csv(ruta, dtype=str)
    faltantes = set(columnas) - set(df.columns)
    if faltantes:
        raise ValueError(f"{ruta.name}: faltan las columnas {sorted(faltantes)}")
    df = df[columnas].copy()
    for columna in columnas:
        df[columna] = df[columna].str.strip()
    df["monto"] = pd.to_numeric(df["monto"], errors="coerce")
    df[columna_fecha] = pd.to_datetime(df[columna_fecha], errors="coerce").dt.date.astype("string")
    invalidas = df[df[columnas].isna().any(axis=1)]
    if not invalidas.empty:
        raise ValueError(f"{ruta.name}: {len(invalidas)} filas con datos vacíos o inválidos")
    return df


def leer_ventas(ruta: Path) -> pd.DataFrame:
    return _leer(ruta, COLUMNAS_VENTAS, "fecha_venta")


def leer_pagos(ruta: Path) -> pd.DataFrame:
    return _leer(ruta, COLUMNAS_PAGOS, "fecha_pago")
