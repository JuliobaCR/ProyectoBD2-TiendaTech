"""Configuración de la API TEC_PELICULAS.

Los valores salen de variables de entorno o del archivo app/.env (que NO se sube
a Git). Ver .env.example. Aquí no hay contraseñas ni secretos escritos.

Proyecto independiente: no comparte puerto, carpeta ni base de datos con el
proyecto Flask TiendaTech (puerto 5000, base TiendaTechDB).
"""
import os
from pathlib import Path

_RAIZ = Path(__file__).resolve().parent


def _cargar_env(ruta: Path) -> None:
    """Lee un archivo CLAVE=valor sencillo y lo pasa a variables de entorno."""
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if not linea or linea.startswith("#") or "=" not in linea:
            continue
        clave, valor = linea.split("=", 1)
        os.environ.setdefault(clave.strip(), valor.strip())


_cargar_env(_RAIZ / ".env")

DB_SERVIDOR = os.environ.get("DB_SERVIDOR", r"localhost\SQLEXPRESS")
DB_NOMBRE = os.environ.get("DB_NOMBRE", "TEC_PELICULAS")
DB_DRIVER = os.environ.get("DB_DRIVER", "ODBC Driver 18 for SQL Server")
# Autenticación: "windows" (por defecto) o "sql".
DB_AUTENTICACION = os.environ.get("DB_AUTENTICACION", "windows").lower()
DB_USUARIO = os.environ.get("DB_USUARIO", "")
DB_CONTRASENA = os.environ.get("DB_CONTRASENA", "")

HOST = os.environ.get("HOST", "127.0.0.1")
PUERTO = int(os.environ.get("PUERTO", "8000"))


def cadena_conexion() -> str:
    partes = [
        f"DRIVER={{{DB_DRIVER}}}",
        f"SERVER={DB_SERVIDOR}",
        f"DATABASE={DB_NOMBRE}",
        "TrustServerCertificate=yes",
        "APP=API_TecPeliculas",
    ]
    if DB_AUTENTICACION == "sql":
        partes += [f"UID={DB_USUARIO}", f"PWD={DB_CONTRASENA}"]
    else:
        partes.append("Trusted_Connection=yes")
    return ";".join(partes) + ";"
