"""Importa productos desde un Excel al inventario.

Uso:
    python scripts/importar_excel.py [ruta_del_excel]

Si no se indica ruta, usa EXCEL_PATH del archivo .env.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src import inventario  # noqa: E402
from src.config import EXCEL_PATH  # noqa: E402


def main() -> int:
    ruta = Path(sys.argv[1]) if len(sys.argv) > 1 else EXCEL_PATH

    try:
        filas = inventario.importar_excel(ruta)
    except inventario.ErrorInventario as error:
        print(f"Error: {error}")
        return 1

    print(f"{filas} productos importados desde {ruta}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
