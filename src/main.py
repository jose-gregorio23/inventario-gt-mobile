"""Menú de consola de GT Mobile."""

from __future__ import annotations

import getpass
import sys

from . import inventario
from .config import EXCEL_PATH


def pedir_texto(mensaje: str) -> str:
    valor = input(mensaje).strip()
    if not valor:
        raise ValueError("El valor no puede estar vacío.")
    return valor


def pedir_entero(mensaje: str, minimo: int = 0) -> int:
    valor = int(input(mensaje).strip())
    if valor < minimo:
        raise ValueError(f"El valor debe ser mayor o igual a {minimo}.")
    return valor


def pedir_decimal(mensaje: str) -> float:
    valor = float(input(mensaje).strip())
    if valor < 0:
        raise ValueError("El precio no puede ser negativo.")
    return valor


def mostrar_inventario() -> None:
    filas = inventario.listar_inventario()
    print("\n=== INVENTARIO ===")

    if not filas:
        print("No hay productos registrados.")
        return

    print(f"{'Código':<10}{'Producto':<38}{'Precio':>10}{'Stock':>8}")
    print("-" * 66)

    for fila in filas:
        print(
            f"{fila['codigo']:<10}{fila['nombre'][:36]:<38}"
            f"{float(fila['precio']):>10.2f}{fila['stock']:>8}"
        )


def registrar_venta() -> None:
    codigo = pedir_texto("Código del producto: ")
    cantidad = pedir_entero("Cantidad a vender: ", minimo=1)

    resultado = inventario.registrar_venta(codigo, cantidad)

    print(f"\nVenta {resultado['numero']} registrada.")
    print(f"Producto : {resultado['producto']}")
    print(f"Cantidad : {resultado['cantidad']}")
    print(f"Total    : S/ {resultado['total']:.2f}")
    print(f"Stock    : {resultado['stock_restante']}")


def agregar_producto() -> None:
    codigo = pedir_texto("Código del nuevo producto: ")
    nombre = pedir_texto("Nombre: ")
    precio = pedir_decimal("Precio unitario: ")
    stock = pedir_entero("Stock inicial: ")

    inventario.agregar_producto(codigo, nombre, precio, stock)
    print("Producto agregado correctamente.")


def reponer_stock() -> None:
    codigo = pedir_texto("Código del producto: ")
    cantidad = pedir_entero("Unidades a sumar: ", minimo=1)

    nuevo_stock = inventario.reponer_stock(codigo, cantidad)
    print(f"Stock actualizado. Nuevo stock: {nuevo_stock}")


def exportar_excel() -> None:
    ruta = inventario.exportar_excel(EXCEL_PATH)
    print(f"Datos exportados a {ruta}")


def iniciar_sesion() -> bool:
    print("=== GT MOBILE ===")
    usuario = input("Usuario: ").strip()
    clave = getpass.getpass("Contraseña: ")

    if inventario.autenticar(usuario, clave):
        print(f"\nBienvenido, {usuario}.\n")
        return True

    print("Usuario o contraseña incorrectos.")
    return False


def menu_principal() -> None:
    opciones = {
        "1": ("Ver inventario", mostrar_inventario),
        "2": ("Registrar venta", registrar_venta),
        "3": ("Agregar producto", agregar_producto),
        "4": ("Reponer stock", reponer_stock),
        "5": ("Exportar a Excel", exportar_excel),
    }

    while True:
        print("\n=== MENÚ PRINCIPAL ===")
        for clave, (texto, _) in opciones.items():
            print(f"{clave}. {texto}")
        print("0. Salir")

        opcion = input("\nOpción: ").strip()

        if opcion == "0":
            print("Hasta luego.")
            return

        accion = opciones.get(opcion)
        if accion is None:
            print("Opción no válida.")
            continue

        try:
            accion[1]()
        except (ValueError, inventario.ErrorInventario) as error:
            print(f"Error: {error}")
        except Exception as error:  # noqa: BLE001 - se muestra al usuario
            print(f"Error inesperado: {error}")


def main() -> int:
    try:
        if not iniciar_sesion():
            return 1
        menu_principal()
        return 0
    except KeyboardInterrupt:
        print("\nOperación cancelada.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
