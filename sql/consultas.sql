-- Total general de ventas e IVA.
SELECT
    SUM(total_venta) AS total_ventas,
    SUM(iva) AS total_iva
FROM ventas;

-- Ventas por producto.
SELECT
    producto,
    SUM(cantidad) AS unidades_vendidas,
    SUM(total_venta) AS ventas_totales
FROM ventas
GROUP BY producto
ORDER BY ventas_totales DESC;

-- Ventas por ciudad.
SELECT
    ciudad,
    SUM(total_venta) AS ventas_totales
FROM ventas
GROUP BY ciudad
ORDER BY ventas_totales DESC;

-- Clientes con mas compras.
SELECT
    cliente,
    COUNT(*) AS numero_compras,
    SUM(total_venta) AS ventas_totales
FROM ventas
GROUP BY cliente
ORDER BY ventas_totales DESC;

-- Registros rechazados por calidad de datos.
SELECT
    numero_fila,
    cliente,
    producto,
    problemas
FROM ventas_rechazadas
ORDER BY numero_fila;
