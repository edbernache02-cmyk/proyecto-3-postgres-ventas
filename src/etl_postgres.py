import os
from pathlib import Path

import pandas as pd
import pg8000.dbapi


BASE_DIR = Path(__file__).resolve().parents[1]
RAW_FILE = BASE_DIR / "data" / "raw" / "ventas.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
VALID_FILE = PROCESSED_DIR / "ventas_validas.csv"
REJECTED_FILE = PROCESSED_DIR / "ventas_rechazadas.csv"
SCHEMA_FILE = BASE_DIR / "sql" / "schema.sql"


DB_CONFIG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "database": os.getenv("POSTGRES_DB", "ventas_dw"),
    "user": os.getenv("POSTGRES_USER", "edgar"),
    "password": os.getenv("POSTGRES_PASSWORD", "edgar123"),
}


def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    df_limpio = df.copy()
    for columna in ["cliente", "producto", "ciudad"]:
        df_limpio[columna] = df_limpio[columna].astype(str).str.strip()

    df_limpio["fecha_original"] = df_limpio["fecha"].astype(str)
    df_limpio["fecha"] = pd.to_datetime(df_limpio["fecha"], errors="coerce")
    df_limpio["cantidad"] = pd.to_numeric(df_limpio["cantidad"], errors="coerce")
    df_limpio["precio_unitario"] = pd.to_numeric(
        df_limpio["precio_unitario"], errors="coerce"
    )
    df_limpio["total_venta"] = (
        df_limpio["cantidad"].fillna(0) * df_limpio["precio_unitario"].fillna(0)
    ).round(2)
    df_limpio["iva"] = (df_limpio["total_venta"] * 0.16).round(2)
    return df_limpio


def separar_validos_rechazados(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    validos = []
    rechazados = []

    for indice, fila in df.iterrows():
        problemas = []
        if pd.isna(fila["fecha"]):
            problemas.append("fecha invalida")
        if pd.isna(fila["cantidad"]):
            problemas.append("cantidad faltante")
        elif fila["cantidad"] <= 0:
            problemas.append("cantidad menor o igual a 0")
        if pd.isna(fila["precio_unitario"]):
            problemas.append("precio faltante")
        elif fila["precio_unitario"] <= 0:
            problemas.append("precio menor o igual a 0")

        if problemas:
            rechazados.append(
                {
                    "numero_fila": indice + 2,
                    "fecha": fila["fecha_original"],
                    "cliente": fila["cliente"],
                    "producto": fila["producto"],
                    "cantidad": "" if pd.isna(fila["cantidad"]) else str(fila["cantidad"]),
                    "precio_unitario": ""
                    if pd.isna(fila["precio_unitario"])
                    else str(fila["precio_unitario"]),
                    "ciudad": fila["ciudad"],
                    "problemas": "; ".join(problemas),
                }
            )
        else:
            validos.append(
                {
                    "fecha": fila["fecha"].date(),
                    "cliente": fila["cliente"],
                    "producto": fila["producto"],
                    "cantidad": int(fila["cantidad"]),
                    "precio_unitario": float(fila["precio_unitario"]),
                    "ciudad": fila["ciudad"],
                    "total_venta": float(fila["total_venta"]),
                    "iva": float(fila["iva"]),
                }
            )

    return pd.DataFrame(validos), pd.DataFrame(rechazados)


def guardar_archivos(validos: pd.DataFrame, rechazados: pd.DataFrame) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    validos.to_csv(VALID_FILE, index=False)
    rechazados.to_csv(REJECTED_FILE, index=False)


def conectar():
    return pg8000.dbapi.connect(**DB_CONFIG)


def crear_tablas(conn) -> None:
    cur = conn.cursor()
    try:
        for statement in SCHEMA_FILE.read_text(encoding="utf-8").split(";"):
            statement = statement.strip()
            if statement:
                cur.execute(statement)
    finally:
        cur.close()
    conn.commit()


def cargar_postgres(conn, validos: pd.DataFrame, rechazados: pd.DataFrame) -> None:
    ventas_sql = """
        INSERT INTO ventas (
            fecha, cliente, producto, cantidad, precio_unitario, ciudad, total_venta, iva
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s
        )
    """
    rechazados_sql = """
        INSERT INTO ventas_rechazadas (
            numero_fila, fecha, cliente, producto, cantidad, precio_unitario, ciudad, problemas
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s
        )
    """

    ventas_rows = [
        (
            row["fecha"],
            row["cliente"],
            row["producto"],
            row["cantidad"],
            row["precio_unitario"],
            row["ciudad"],
            row["total_venta"],
            row["iva"],
        )
        for row in validos.to_dict("records")
    ]
    rechazados_rows = [
        (
            row["numero_fila"],
            row["fecha"],
            row["cliente"],
            row["producto"],
            row["cantidad"],
            row["precio_unitario"],
            row["ciudad"],
            row["problemas"],
        )
        for row in rechazados.to_dict("records")
    ]

    cur = conn.cursor()
    try:
        cur.executemany(ventas_sql, ventas_rows)
        if rechazados_rows:
            cur.executemany(rechazados_sql, rechazados_rows)
    finally:
        cur.close()
    conn.commit()


def mostrar_resumen(conn) -> None:
    cur = conn.cursor()
    try:
        cur.execute("SELECT COUNT(*), SUM(total_venta) FROM ventas")
        total_registros, total_ventas = cur.fetchone()
        cur.execute("SELECT COUNT(*) FROM ventas_rechazadas")
        rechazados = cur.fetchone()[0]
    finally:
        cur.close()

    print("Resumen de carga")
    print("----------------")
    print(f"Ventas validas cargadas: {total_registros}")
    print(f"Ventas rechazadas: {rechazados}")
    print(f"Total de ventas: ${total_ventas:.2f}")


def main() -> None:
    ventas = pd.read_csv(RAW_FILE)
    ventas_limpias = limpiar_datos(ventas)
    validos, rechazados = separar_validos_rechazados(ventas_limpias)
    guardar_archivos(validos, rechazados)

    with conectar() as conn:
        crear_tablas(conn)
        cargar_postgres(conn, validos, rechazados)
        mostrar_resumen(conn)


if __name__ == "__main__":
    main()
