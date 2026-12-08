"""Crea o actualiza un usuario del sistema.

Uso:
    python scripts/crear_usuario.py
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.database import conexion  # noqa: E402
from src.seguridad import generar_hash  # noqa: E402


def main() -> int:
    usuario = input("Usuario: ").strip()
    clave = getpass.getpass("Contraseña (mínimo 8 caracteres): ")
    clave2 = getpass.getpass("Repetir contraseña: ")

    if not usuario:
        print("El usuario no puede estar vacío.")
        return 1

    if len(clave) < 8:
        print("La contraseña debe tener al menos 8 caracteres.")
        return 1

    if clave != clave2:
        print("Las contraseñas no coinciden.")
        return 1

    with conexion() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (usuario, clave_hash) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE clave_hash = VALUES(clave_hash)",
            (usuario, generar_hash(clave)),
        )
        cursor.close()

    print(f"Usuario guardado: {usuario}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
