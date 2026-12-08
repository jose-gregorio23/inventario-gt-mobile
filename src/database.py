"""Conexión a MySQL."""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

import mysql.connector
from mysql.connector import MySQLConnection

from .config import DB_CONFIG


def conectar() -> MySQLConnection:
    """Devuelve una conexión nueva a la base de datos."""
    return mysql.connector.connect(**DB_CONFIG)


@contextmanager
def conexion() -> Iterator[MySQLConnection]:
    """Context manager que confirma al salir y cierra siempre."""
    conn = conectar()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
