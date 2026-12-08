"""Hash y verificación de contraseñas sin dependencias externas."""

from __future__ import annotations

import hashlib
import hmac
import secrets

_ALGORITMO = "pbkdf2_sha256"
_ITERACIONES = 200_000


def generar_hash(clave: str) -> str:
    """Devuelve un hash con formato pbkdf2_sha256$iteraciones$salt$hash."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", clave.encode("utf-8"), salt.encode("utf-8"), _ITERACIONES
    )
    return f"{_ALGORITMO}${_ITERACIONES}${salt}${digest.hex()}"


def verificar_clave(clave: str, hash_guardado: str) -> bool:
    """Compara una contraseña con el hash almacenado."""
    try:
        algoritmo, iteraciones, salt, esperado = hash_guardado.split("$")
    except ValueError:
        return False

    if algoritmo != _ALGORITMO:
        return False

    digest = hashlib.pbkdf2_hmac(
        "sha256", clave.encode("utf-8"), salt.encode("utf-8"), int(iteraciones)
    )
    return hmac.compare_digest(digest.hex(), esperado)
