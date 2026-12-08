-- ============================================================
-- GT Mobile — Inventario y ventas
-- Esquema para MySQL 8 / MariaDB 10.4+
-- ============================================================

CREATE DATABASE IF NOT EXISTS inventario
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE inventario;

-- Usuarios del sistema
CREATE TABLE IF NOT EXISTS usuarios (
    id          INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
    usuario     VARCHAR(50)  NOT NULL UNIQUE,
    clave_hash  VARCHAR(255) NOT NULL,
    creado_en   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE = InnoDB;

-- Productos en stock
CREATE TABLE IF NOT EXISTS inventario (
    codigo  VARCHAR(10)   NOT NULL PRIMARY KEY,
    nombre  VARCHAR(100)  NOT NULL,
    precio  DECIMAL(10,2) NOT NULL,
    stock   INT           NOT NULL DEFAULT 0,
    CONSTRAINT chk_precio_positivo CHECK (precio >= 0),
    CONSTRAINT chk_stock_positivo  CHECK (stock >= 0)
) ENGINE = InnoDB;

-- Historial de ventas
CREATE TABLE IF NOT EXISTS ventas (
    id       INT           NOT NULL AUTO_INCREMENT PRIMARY KEY,
    numero   VARCHAR(10)   NULL UNIQUE,
    codigo   VARCHAR(10)   NOT NULL,
    nombre   VARCHAR(100)  NOT NULL,
    precio   DECIMAL(10,2) NOT NULL,
    cantidad INT           NOT NULL,
    total    DECIMAL(10,2) NOT NULL,
    fecha    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_venta_producto
        FOREIGN KEY (codigo) REFERENCES inventario (codigo)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT chk_cantidad_positiva CHECK (cantidad > 0)
) ENGINE = InnoDB;

-- Datos de ejemplo
INSERT INTO inventario (codigo, nombre, precio, stock) VALUES
    ('A001', 'Audífonos Bluetooth', 85.00, 27),
    ('A002', 'Audífonos Gamer con Micrófono', 145.00, 15),
    ('C001', 'Cable USB Tipo C de Carga Rápida', 25.00, 53),
    ('C002', 'Cable Lightning para iPhone', 35.00, 40),
    ('C003', 'Cable HDMI 2.0 de 2 metros', 45.00, 30),
    ('C004', 'Cargador de Pared USB-C 20W', 55.00, 35),
    ('L001', 'Altavoz Bluetooth Portátil', 110.00, 20),
    ('L002', 'Barra de Sonido Compacta', 260.00, 8),
    ('M001', 'Mouse Inalámbrico Ergonómico', 48.00, 25),
    ('R001', 'Smartwatch Deportivo Pro', 199.90, 12),
    ('R002', 'Reloj Inteligente Casual', 120.00, 18),
    ('T001', 'Teclado Mecánico RGB', 180.00, 5),
    ('V002', 'Router WiFi', 320.00, 35)
ON DUPLICATE KEY UPDATE
    nombre = VALUES(nombre),
    precio = VALUES(precio),
    stock  = VALUES(stock);
