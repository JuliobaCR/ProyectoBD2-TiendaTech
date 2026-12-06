"""Acceso a datos para la base de datos TEC_PELICULAS (SQL Server).

A diferencia del proyecto TiendaTech (que solo ejecuta procedimientos), esta
base no define procedimientos almacenados ni llaves primarias/foráneas, por lo
que aquí se usan consultas parametrizadas directas.

REGLA: los valores SIEMPRE viajan como parámetros (?), nunca concatenados en el
texto SQL. Los nombres de tabla/columna están escritos en el código.
"""
import re
from typing import Any, Sequence

try:                       # pyodbc es el driver habitual
    import pyodbc as odbc
except Exception:          # alternativa 100 % Python si pyodbc no se puede cargar
    import pypyodbc as odbc

try:
    odbc.pooling = False
except Exception:
    pass

import config


class ErrorBD(Exception):
    """Error de SQL Server con un mensaje apto para mostrar al usuario."""


def _traducir(error: Exception) -> str:
    texto = str(error.args[-1]) if getattr(error, "args", None) else str(error)
    if "[SQL Server]" not in texto:
        return "No se pudo conectar con la base de datos. Verifique que SQL Server esté en ejecución."
    mensaje = texto.split("]")[-1].strip()
    mensaje = re.sub(r"\s*\(\d+\)\s*\(SQL\w+\)\s*$", "", mensaje)
    return mensaje or "Error desconocido de la base de datos."


def _conectar():
    try:
        return odbc.connect(config.cadena_conexion(), autocommit=True)
    except odbc.Error as e:
        raise ErrorBD(_traducir(e)) from e


def consultar(sql: str, params: Sequence[Any] = ()) -> list[dict]:
    """Ejecuta un SELECT y devuelve las filas como lista de diccionarios."""
    cn = _conectar()
    try:
        cur = cn.cursor()
        cur.execute(sql, list(params))
        columnas = [c[0] for c in cur.description] if cur.description else []
        filas = [dict(zip(columnas, fila)) for fila in cur.fetchall()]
        cur.close()
        return filas
    except odbc.Error as e:
        raise ErrorBD(_traducir(e)) from e
    finally:
        cn.close()


def consultar_uno(sql: str, params: Sequence[Any] = ()) -> dict | None:
    """Igual que consultar, pero devuelve la primera fila o None."""
    filas = consultar(sql, params)
    return filas[0] if filas else None


def ejecutar(sql: str, params: Sequence[Any] = ()) -> int:
    """Ejecuta INSERT/UPDATE/DELETE y devuelve la cantidad de filas afectadas."""
    cn = _conectar()
    try:
        cur = cn.cursor()
        cur.execute(sql, list(params))
        afectadas = cur.rowcount
        cur.close()
        return afectadas
    except odbc.Error as e:
        raise ErrorBD(_traducir(e)) from e
    finally:
        cn.close()
