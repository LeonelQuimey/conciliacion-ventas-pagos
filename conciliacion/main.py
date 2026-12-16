"""Punto de entrada: python -m conciliacion.main"""
from __future__ import annotations

import argparse
import logging
import sqlite3
from pathlib import Path

from conciliacion.extract import leer_pagos, leer_ventas
from conciliacion.load import cargar
from conciliacion.reconcile import conciliar, resumir

RAIZ = Path(__file__).resolve().parent.parent
log = logging.getLogger("conciliacion")


def correr(ventas: Path, pagos: Path, salida: Path, tolerancia: float) -> None:
    salida.mkdir(parents=True, exist_ok=True)
    log.info("Leyendo %s y %s", ventas.name, pagos.name)
    df_ventas, df_pagos = leer_ventas(ventas), leer_pagos(pagos)

    con = sqlite3.connect(salida / "conciliacion.db")
    try:
        cargar(con, df_ventas, df_pagos)
        log.info("Cargadas %d ventas y %d pagos", len(df_ventas), len(df_pagos))
        resultado = conciliar(con, tolerancia)
    finally:
        con.close()

    resumen = resumir(resultado)
    resultado.to_csv(salida / "detalle.csv", index=False)
    resultado[resultado["estado"] != "CONCILIADO"].to_csv(salida / "excepciones.csv", index=False)
    resumen.to_csv(salida / "resumen.csv", index=False)

    conciliadas = int(resumen.loc[resumen["estado"] == "CONCILIADO", "registros"].iloc[0])
    log.info("Conciliadas %d de %d ventas", conciliadas, len(df_ventas))
    print(resumen.to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description="Concilia ventas contra pagos.")
    parser.add_argument("--ventas", type=Path, default=RAIZ / "data" / "ventas.csv")
    parser.add_argument("--pagos", type=Path, default=RAIZ / "data" / "pagos.csv")
    parser.add_argument("--salida", type=Path, default=RAIZ / "salida")
    parser.add_argument("--tolerancia", type=float, default=0.05,
                        help="Diferencia máxima aceptada por redondeo (por defecto 0.05)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    correr(args.ventas, args.pagos, args.salida, args.tolerancia)


if __name__ == "__main__":
    main()
