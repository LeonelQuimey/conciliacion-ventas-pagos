"""Genera dos archivos de ejemplo con problemas reales de conciliación.

- data/ventas.csv: lo que registra el sistema de ventas.
- data/pagos.csv: lo que informa la pasarela de pagos.

Se usa una semilla fija para que los datos salgan siempre iguales.
"""
from __future__ import annotations

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEMILLA = 42
CANTIDAD_VENTAS = 200
CARPETA = Path(__file__).resolve().parent.parent / "data"


def generar(carpeta: Path = CARPETA) -> None:
    rng = random.Random(SEMILLA)
    carpeta.mkdir(parents=True, exist_ok=True)
    inicio = date(2026, 11, 1)

    ventas = []
    for i in range(1, CANTIDAD_VENTAS + 1):
        fecha = inicio + timedelta(days=rng.randint(0, 29))
        monto = round(rng.uniform(1_500, 95_000), 2)
        ventas.append({"id_venta": f"V{i:05d}", "fecha_venta": fecha.isoformat(), "monto": monto})

    pagos = []
    numero_pago = 1

    def nuevo_pago(id_venta: str, fecha: date, monto: float) -> None:
        nonlocal numero_pago
        pagos.append({
            "id_pago": f"P{numero_pago:05d}",
            "id_venta": id_venta,
            "fecha_pago": fecha.isoformat(),
            "monto": round(monto, 2),
        })
        numero_pago += 1

    for venta in ventas:
        fecha_venta = date.fromisoformat(venta["fecha_venta"])
        sorteo = rng.random()
        if sorteo < 0.06:
            continue  # venta sin pago
        fecha_pago = fecha_venta + timedelta(days=rng.randint(0, 3))
        monto = venta["monto"]
        if sorteo < 0.11:
            monto = monto - rng.choice([150, 980.5, 2_300])  # cobro con monto distinto
        elif sorteo < 0.14:
            monto = monto + rng.choice([0.01, 0.02])  # diferencia de redondeo, dentro de la tolerancia
        nuevo_pago(venta["id_venta"], fecha_pago, monto)
        if 0.14 <= sorteo < 0.18:
            nuevo_pago(venta["id_venta"], fecha_pago, monto)  # pago informado dos veces

    for _ in range(5):  # pagos que no corresponden a ninguna venta
        nuevo_pago(f"V{rng.randint(90_000, 99_999)}", inicio + timedelta(days=rng.randint(0, 29)),
                   rng.uniform(1_500, 50_000))

    with open(carpeta / "ventas.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["id_venta", "fecha_venta", "monto"])
        escritor.writeheader()
        escritor.writerows(ventas)

    rng.shuffle(pagos)
    with open(carpeta / "pagos.csv", "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["id_pago", "id_venta", "fecha_pago", "monto"])
        escritor.writeheader()
        escritor.writerows(pagos)

    print(f"Generadas {len(ventas)} ventas y {len(pagos)} pagos en {carpeta}")


if __name__ == "__main__":
    generar()
