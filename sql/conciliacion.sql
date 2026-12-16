-- Conciliación de ventas contra pagos.
-- Cada fila de "resultado" es una venta o un pago con su estado:
--   CONCILIADO       la venta tiene un único pago por el mismo monto (con tolerancia)
--   MONTO_DISTINTO   hay pago, pero el monto no coincide
--   PAGO_DUPLICADO   la venta recibió más de un pago
--   SIN_PAGO         la venta no tiene ningún pago
--   PAGO_SIN_VENTA   el pago apunta a una venta que no existe
-- :tolerancia es la diferencia máxima aceptada por redondeo.

DROP TABLE IF EXISTS resultado;

CREATE TABLE resultado AS
WITH pagos_por_venta AS (
    SELECT
        id_venta,
        COUNT(*)              AS cantidad_pagos,
        SUM(monto)            AS monto_pagado,
        MIN(monto)            AS monto_primer_pago,
        GROUP_CONCAT(id_pago) AS ids_pago
    FROM pagos
    GROUP BY id_venta
)
SELECT
    v.id_venta,
    p.ids_pago,
    v.fecha_venta,
    v.monto                        AS monto_venta,
    COALESCE(p.monto_pagado, 0)    AS monto_pagado,
    ROUND(COALESCE(p.monto_pagado, 0) - v.monto, 2) AS diferencia,
    CASE
        WHEN p.id_venta IS NULL                         THEN 'SIN_PAGO'
        WHEN p.cantidad_pagos > 1                       THEN 'PAGO_DUPLICADO'
        WHEN ABS(p.monto_pagado - v.monto) > :tolerancia THEN 'MONTO_DISTINTO'
        ELSE 'CONCILIADO'
    END AS estado
FROM ventas v
LEFT JOIN pagos_por_venta p ON p.id_venta = v.id_venta

UNION ALL

SELECT
    p.id_venta,
    p.id_pago,
    NULL,
    NULL,
    p.monto,
    p.monto,
    'PAGO_SIN_VENTA'
FROM pagos p
LEFT JOIN ventas v ON v.id_venta = p.id_venta
WHERE v.id_venta IS NULL;
