# Conciliación de ventas contra pagos

Proyecto en Python y SQL que compara lo que registra un **sistema de ventas** con lo que informa una **pasarela de pagos**, y clasifica cada diferencia: ventas sin cobrar, cobros duplicados, montos que no coinciden y pagos que no corresponden a ninguna venta.

Es el tipo de control que se hace todos los días en equipos de datos y finanzas antes de cerrar un período.

> **English summary:** A data reconciliation project in Python and SQL. It loads sales and payment records into SQLite, matches them with a SQL query and classifies every record as reconciled, amount mismatch, duplicate payment, unpaid sale or orphan payment. It writes a summary and an exceptions file, and includes tests.

## Qué hace

```
ventas.csv ─┐
            ├─► Validar (pandas) ─► Cargar (SQLite) ─► Conciliar (SQL) ─► resumen.csv
pagos.csv ──┘                                                          ─► excepciones.csv
                                                                       ─► detalle.csv
```

| Paso | Archivo | Qué hace |
|---|---|---|
| Validar | `conciliacion/extract.py` | Lee los CSV, controla que estén todas las columnas y frena si hay montos o fechas inválidos. |
| Cargar | `conciliacion/load.py` | Crea las tablas `ventas` y `pagos` en SQLite, con clave primaria para evitar registros repetidos. |
| Conciliar | `sql/conciliacion.sql` | Cruza ventas y pagos y asigna un estado a cada registro. |
| Informar | `conciliacion/reconcile.py` | Arma el resumen por estado con la diferencia total en pesos. |
| Orquestar | `conciliacion/main.py` | Corre todo en orden, registra cada paso y guarda los resultados en `salida/`. |

## Estados de la conciliación

| Estado | Significa |
|---|---|
| `CONCILIADO` | La venta tiene un único pago por el mismo monto (se acepta una diferencia de redondeo configurable). |
| `MONTO_DISTINTO` | Hay pago, pero el monto cobrado no coincide con el de la venta. |
| `PAGO_DUPLICADO` | La venta se cobró más de una vez. |
| `SIN_PAGO` | La venta no tiene ningún pago. |
| `PAGO_SIN_VENTA` | El pago apunta a una venta que no existe en el sistema. |

## Resultado con los datos de ejemplo

Los datos de `data/` son ficticios, generados con `scripts/generar_datos.py` con una semilla fija. Incluyen a propósito los cinco tipos de problema.

| Estado | Registros | Diferencia total ($) |
|---|---:|---:|
| CONCILIADO | 174 | 0,07 |
| MONTO_DISTINTO | 11 | -12.252,50 |
| PAGO_DUPLICADO | 9 | 348.671,95 |
| SIN_PAGO | 6 | -319.374,40 |
| PAGO_SIN_VENTA | 5 | 102.277,50 |

De 200 ventas, 174 quedan conciliadas y 31 registros pasan al archivo de excepciones para revisar.

## Cómo correrlo

Requisitos: Python 3.10 o superior.

```bash
# 1. Crear un entorno virtual e instalar dependencias
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. (Opcional) Volver a generar los datos de ejemplo
python scripts/generar_datos.py

# 3. Correr la conciliación
python -m conciliacion.main

# 4. Correr las pruebas
python -m pytest
```

Para usar tus propios archivos y otra tolerancia:

```bash
python -m conciliacion.main --ventas mis_ventas.csv --pagos mis_pagos.csv --tolerancia 0.10
```

Los resultados quedan en `salida/`: `resumen.csv`, `excepciones.csv`, `detalle.csv` y la base `conciliacion.db` para consultar con SQL.

## Decisiones de diseño

- **La lógica de cruce está en SQL**, no en Python, para que se pueda leer y auditar como una consulta.
- **Validación antes de cargar:** si un archivo trae columnas faltantes o montos inválidos, el proceso se detiene en lugar de conciliar datos rotos.
- **Tolerancia configurable** para no marcar como error una diferencia de centavos por redondeo.
- **Un archivo de excepciones** separado, porque es lo que un analista revisa a diario.
- **Pruebas automáticas** que cubren cada estado de la conciliación.

## Próximos pasos posibles

- Conciliar por fecha además de por identificador, con una ventana de días de acreditación.
- Programar la ejecución diaria con **Apache Airflow**.
- Cargar los resultados en **Snowflake** o PostgreSQL y armar un tablero en Looker Studio.
