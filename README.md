# GT Mobile — Inventario y ventas

Sistema de consola para gestionar el inventario de una tienda de tecnología y registrar sus ventas. Guarda los datos en **MySQL** y permite exportar el inventario y el historial de ventas a **Excel**.

Proyecto desarrollado en el curso **Algoritmos y Programación para Desarrollo de Software** de SENATI y refactorizado para publicarlo como portafolio: se eliminó la duplicación de funciones, se separó la lógica del menú, se movieron las credenciales a variables de entorno y se agregó autenticación con contraseñas cifradas.

## Funcionalidades

- Inicio de sesión con contraseña cifrada (PBKDF2-HMAC-SHA256).
- Ver inventario con stock y precio.
- Registrar ventas con validación de stock y transacción en base de datos.
- Agregar productos nuevos y reponer stock.
- Exportar inventario y ventas a un libro de Excel.
- Importar el inventario inicial desde un Excel.

## Tecnologías

- Python 3.10+
- MySQL 8 / MariaDB
- `mysql-connector-python`
- `pandas` y `openpyxl` para Excel

## Estructura

```text
inventario-gt-mobile/
├── data/                 Archivos Excel (no versionados)
├── db/schema.sql         Esquema y datos de ejemplo
├── scripts/              Importación y creación de usuarios
├── src/
│   ├── config.py         Lectura de variables de entorno
│   ├── database.py       Conexión a MySQL
│   ├── inventario.py     Reglas de negocio
│   ├── seguridad.py      Hash y verificación de contraseñas
│   └── main.py           Menú de consola
└── requirements.txt
```

## Puesta en marcha

1. **Crear la base de datos**

   ```bash
   mysql -u root -p < db/schema.sql
   ```

2. **Instalar dependencias**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate      # Windows
   pip install -r requirements.txt
   ```

3. **Configurar credenciales**

   ```bash
   copy .env.example .env
   ```

   Edita `.env` con tus datos. Ese archivo está en `.gitignore`.

4. **Crear el usuario del sistema**

   ```bash
   python scripts/crear_usuario.py
   ```

5. **Ejecutar**

   ```bash
   python -m src.main
   ```

## Modelo de datos

| Tabla | Descripción |
| --- | --- |
| `usuarios` | Usuarios del sistema con contraseña cifrada |
| `inventario` | Productos, precio y stock actual |
| `ventas` | Historial de ventas con el nombre del producto al momento de la venta |

La tabla `ventas` guarda el nombre y el precio del producto para conservar el historial aunque el producto cambie después.

## Decisiones de diseño

- El stock se descuenta dentro de una transacción con `SELECT ... FOR UPDATE` para evitar ventas simultáneas con stock insuficiente.
- La lógica de negocio vive en `inventario.py`; el menú solo se encarga de la interacción.
- Las contraseñas se guardan con `pbkdf2_hmac` y salt aleatorio, nunca en texto plano.
- La configuración se lee de `.env` o de variables de entorno.

## Autor

**José Gregorio Rodríguez Rincón** — Estudiante de Ingeniería de Software con IA, SENATI.
