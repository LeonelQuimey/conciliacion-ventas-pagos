import sqlite3

import pandas as pd
import pytest

from conciliacion.extract import leer_ventas
from conciliacion.load import cargar
from conciliacion.reconcile import conciliar, resumir


@pytest.fixture
def resultado():
    ventas = pd.DataFrame({
        "id_venta": ["V1", "V2", "V3", "V4", "V5"],
        "fecha_venta": ["2026-11-01"] * 5,
        "monto": [100.0, 200.0, 300.0, 400.0, 500.0],
    })
    pagos = pd.DataFrame({
        "id_pago": ["P1", "P2", "P3", "P4", "P5", "P6"],
        "id_venta": ["V1", "V2", "V3", "V3", "V5", "V99"],
        "fecha_pago": ["2026-11-02"] * 6,
        "monto": [100.0, 150.0, 300.0, 300.0, 500.02, 80.0],
    })
    con = sqlite3.connect(":memory:")
    cargar(con, ventas, pagos)
    df = conciliar(con, tolerancia=0.05)
    con.close()
    return df.set_index("id_venta")["estado"].to_dict()


def test_venta_conciliada(resultado):
    assert resultado["V1"] == "CONCILIADO"


def test_diferencia_de_redondeo_dentro_de_la_tolerancia(resultado):
    assert resultado["V5"] == "CONCILIADO"


def test_monto_distinto(resultado):
    assert resultado["V2"] == "MONTO_DISTINTO"


def test_pago_duplicado(resultado):
    assert resultado["V3"] == "PAGO_DUPLICADO"


def test_venta_sin_pago(resultado):
    assert resultado["V4"] == "SIN_PAGO"


def test_pago_sin_venta(resultado):
    assert resultado["V99"] == "PAGO_SIN_VENTA"


def test_resumen_incluye_todos_los_estados():
    df = pd.DataFrame({"estado": ["CONCILIADO", "SIN_PAGO"], "diferencia": [0.0, -100.0]})
    resumen = resumir(df)
    assert list(resumen["estado"]) == [
        "CONCILIADO", "MONTO_DISTINTO", "PAGO_DUPLICADO", "SIN_PAGO", "PAGO_SIN_VENTA"
    ]
    assert resumen.set_index("estado").loc["SIN_PAGO", "diferencia_total"] == -100.0


def test_archivo_con_filas_invalidas_falla(tmp_path):
    ruta = tmp_path / "ventas.csv"
    ruta.write_text("id_venta,fecha_venta,monto\nV1,2026-11-01,abc\n", encoding="utf-8")
    with pytest.raises(ValueError):
        leer_ventas(ruta)
