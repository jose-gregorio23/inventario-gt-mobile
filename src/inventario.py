"""Reglas de negocio del inventario y las ventas."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pandas as pd

from .database import conexion
from .seguridad import verificar_clave


class ErrorInventario(Exception):
    """Error de negocio con un mensaje entendible para el usuario."""


def autenticar(usuario: str, clave: str) -> bool:
    with conexion() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT clave_hash FROM usuarios WHERE usuario = %s", (usuario,))
        fila = cursor.fetchone()
        cursor.close()

    return bool(fila) and verificar_clave(clave, fila["clave_hash"])


def listar_inventario() -> list[dict[str, Any]]:
    with conexion() as conn:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT codigo, nombre, precio, stock FROM inventario ORDER BY codigo"
        )
        filas = cursor.fetchall()
        cursor.close()

    return filas


def registrar_venta(codigo: str, cantidad: int) -> dict[str, Any]:
    """Registra una venta descontando stock dentro de una transacción."""
    if cantidad <= 0:
        raise ErrorInventario("La cantidad debe ser mayor a cero.")

    with conexion() as conn:
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT codigo, nombre, precio, stock FROM inventario "
            "WHERE codigo = %s FOR UPDATE",
            (codigo,),
        )
        producto = cursor.fetchone()

        if producto is None:
            cursor.close()
            raise ErrorInventario(f"El producto {codigo} no existe.")

        if producto["stock"] < cantidad:
            cursor.close()
            raise ErrorInventario(
                f"Stock insuficiente. Disponible: {producto['stock']}."
            )

        precio = Decimal(producto["precio"])
        total = precio * cantidad

        cursor.execute(
            "UPDATE inventario SET stock = stock - %s WHERE codigo = %s",
            (cantidad, codigo),
        )
        cursor.execute(
            "INSERT INTO ventas (codigo, nombre, precio, cantidad, total) "
            "VALUES (%s, %s, %s, %s, %s)",
            (codigo, producto["nombre"], precio, cantidad, total),
        )

        id_venta = cursor.lastrowid
        numero = f"V-{id_venta:03d}"
        cursor.execute("UPDATE ventas SET numero = %s WHERE id = %s", (numero, id_venta))

        cursor.close()

        return {
            "numero": numero,
            "producto": producto["nombre"],
            "cantidad": cantidad,
            "total": total,
            "stock_restante": producto["stock"] - cantidad,
        }


def agregar_producto(codigo: str, nombre: str, precio: float, stock: int) -> None:
    if precio < 0 or stock < 0:
        raise ErrorInventario("El precio y el stock no pueden ser negativos.")

    with conexion() as conn:
        cursor = conn.cursor()

        cursor.execute("SELECT codigo FROM inventario WHERE codigo = %s", (codigo,))
        if cursor.fetchone():
            cursor.close()
            raise ErrorInventario(f"El código {codigo} ya existe.")

        cursor.execute(
            "INSERT INTO inventario (codigo, nombre, precio, stock) VALUES (%s, %s, %s, %s)",
            (codigo, nombre, precio, stock),
        )
        cursor.close()


def reponer_stock(codigo: str, cantidad: int) -> int:
    if cantidad <= 0:
        raise ErrorInventario("La cantidad a reponer debe ser mayor a cero.")

    with conexion() as conn:
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE inventario SET stock = stock + %s WHERE codigo = %s",
            (cantidad, codigo),
        )

        if cursor.rowcount == 0:
            cursor.close()
            raise ErrorInventario(f"El producto {codigo} no existe.")

        cursor.execute("SELECT stock FROM inventario WHERE codigo = %s", (codigo,))
        nuevo_stock = cursor.fetchone()[0]
        cursor.close()

    return int(nuevo_stock)


def resumen_ventas() -> pd.DataFrame:
    with conexion() as conn:
        return pd.read_sql(
            "SELECT numero, codigo, nombre, precio, cantidad, total, fecha "
            "FROM ventas ORDER BY id",
            conn,
        )


def exportar_excel(ruta: Path) -> Path:
    """Exporta el inventario y las ventas a un libro de Excel."""
    ruta.parent.mkdir(parents=True, exist_ok=True)

    with conexion() as conn:
        inventario = pd.read_sql(
            "SELECT codigo, nombre, precio, stock FROM inventario ORDER BY codigo", conn
        )
        ventas = pd.read_sql(
            "SELECT numero, codigo, nombre, precio, cantidad, total, fecha "
            "FROM ventas ORDER BY id",
            conn,
        )

    with pd.ExcelWriter(ruta, engine="openpyxl") as writer:
        inventario.to_excel(writer, sheet_name="Inventario", index=False)
        ventas.to_excel(writer, sheet_name="Ventas", index=False)

    return ruta


def importar_excel(ruta: Path) -> int:
    """Carga o actualiza productos desde un Excel con columnas codigo/nombre/precio/stock."""
    if not ruta.is_file():
        raise ErrorInventario(f"No se encontró el archivo {ruta}.")

    datos = pd.read_excel(ruta, sheet_name="Inventario")
    requeridas = {"codigo", "nombre", "precio", "stock"}

    if not requeridas.issubset(datos.columns):
        raise ErrorInventario(
            "El Excel debe tener las columnas: " + ", ".join(sorted(requeridas))
        )

    filas = 0

    with conexion() as conn:
        cursor = conn.cursor()

        for _, fila in datos.iterrows():
            cursor.execute(
                "INSERT INTO inventario (codigo, nombre, precio, stock) "
                "VALUES (%s, %s, %s, %s) "
                "ON DUPLICATE KEY UPDATE nombre = VALUES(nombre), "
                "precio = VALUES(precio), stock = VALUES(stock)",
                (
                    str(fila["codigo"]).strip(),
                    str(fila["nombre"]).strip(),
                    float(fila["precio"]),
                    int(fila["stock"]),
                ),
            )
            filas += 1

        cursor.close()

    return filas
