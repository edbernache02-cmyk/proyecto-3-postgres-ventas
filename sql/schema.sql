DROP TABLE IF EXISTS ventas_rechazadas;
DROP TABLE IF EXISTS ventas;

CREATE TABLE ventas (
    id SERIAL PRIMARY KEY,
    fecha DATE NOT NULL,
    cliente TEXT NOT NULL,
    producto TEXT NOT NULL,
    cantidad INTEGER NOT NULL,
    precio_unitario NUMERIC(12, 2) NOT NULL,
    ciudad TEXT NOT NULL,
    total_venta NUMERIC(12, 2) NOT NULL,
    iva NUMERIC(12, 2) NOT NULL,
    fecha_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ventas_rechazadas (
    id SERIAL PRIMARY KEY,
    numero_fila INTEGER NOT NULL,
    fecha TEXT,
    cliente TEXT,
    producto TEXT,
    cantidad TEXT,
    precio_unitario TEXT,
    ciudad TEXT,
    problemas TEXT NOT NULL,
    fecha_carga TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
