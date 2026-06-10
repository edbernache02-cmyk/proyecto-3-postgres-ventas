# Proyecto 3: ETL de ventas con PostgreSQL y Docker

Este proyecto simula un flujo de ingenieria de datos donde un archivo CSV de ventas se limpia con Python y se carga a una base de datos PostgreSQL. El objetivo es practicar un flujo mas cercano a un entorno real: datos crudos, transformacion, modelo relacional, carga a base de datos y consultas SQL.

## Objetivo

Construir un pipeline ETL reproducible para cargar datos de ventas en PostgreSQL y responder preguntas de negocio con SQL.

## Herramientas

- Python
- pandas
- pg8000
- PostgreSQL
- Docker Compose
- SQL

## Flujo del pipeline

1. Leer `data/raw/ventas.csv`.
2. Limpiar nombres de clientes, productos y ciudades.
3. Convertir fechas y valores numericos.
4. Calcular `total_venta` e `iva`.
5. Separar registros validos y registros con errores.
6. Crear tablas en PostgreSQL.
7. Cargar ventas limpias a la tabla `ventas`.
8. Ejecutar consultas de analisis.

## Estructura

```text
proyecto_3_postgres_ventas/
  data/
    raw/ventas.csv
    processed/.gitkeep
  sql/
    schema.sql
    consultas.sql
  src/
    etl_postgres.py
  docker-compose.yml
  requirements.txt
  README.md
```

## Como ejecutarlo

1. Levantar PostgreSQL:

```powershell
docker compose up -d
```

2. Instalar dependencias:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. Ejecutar el pipeline:

```powershell
python src\etl_postgres.py
```

## Variables de conexion

El script usa estos valores por defecto:

```text
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=ventas_dw
POSTGRES_USER=edgar
POSTGRES_PASSWORD=edgar123
```

## Preguntas que responde

- Cuales son los productos con mayor venta.
- Que ciudad genera mas ingresos.
- Que clientes compran mas.
- Que registros fueron rechazados por problemas de calidad.

## Aprendizaje principal

Este proyecto demuestra fundamentos de ETL, calidad de datos, carga a base de datos relacional y consultas SQL, habilidades clave para un perfil de Ingeniero de Datos Junior.
