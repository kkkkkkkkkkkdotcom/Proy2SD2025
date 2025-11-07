-- Esquema de Base de Datos para DISTRIBUIDOR
-- SQLite 3

-- Tabla de transacciones locales
CREATE TABLE IF NOT EXISTS transacciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaccion_id TEXT UNIQUE NOT NULL,
    surtidor_id TEXT NOT NULL,
    combustible TEXT NOT NULL,
    litros REAL NOT NULL,
    precio_unitario REAL NOT NULL,
    total REAL NOT NULL,
    timestamp TEXT NOT NULL,
    sincronizado BOOLEAN DEFAULT 0,
    fecha_sincronizacion TEXT,
    CONSTRAINT chk_litros CHECK (litros > 0),
    CONSTRAINT chk_precio CHECK (precio_unitario > 0),
    CONSTRAINT chk_total CHECK (total > 0)
);

-- Tabla de precios actuales
CREATE TABLE IF NOT EXISTS precios (
    combustible TEXT PRIMARY KEY,
    precio_base REAL NOT NULL,
    margen_utilidad REAL DEFAULT 5.0,
    precio_final REAL NOT NULL,
    ultima_actualizacion TEXT NOT NULL,
    CONSTRAINT chk_precio_base CHECK (precio_base > 0),
    CONSTRAINT chk_margen CHECK (margen_utilidad >= 0),
    CONSTRAINT chk_precio_final CHECK (precio_final > 0)
);

-- Tabla de surtidores registrados
CREATE TABLE IF NOT EXISTS surtidores (
    id TEXT PRIMARY KEY,
    tipo_combustible TEXT NOT NULL,
    ip TEXT,
    puerto INTEGER,
    estado TEXT DEFAULT 'DESCONECTADO',
    ultima_conexion TEXT,
    ultima_transaccion TEXT,
    total_transacciones INTEGER DEFAULT 0,
    total_litros REAL DEFAULT 0,
    CONSTRAINT chk_estado CHECK (estado IN ('CONECTADO', 'DESCONECTADO', 'OCUPADO', 'FUERA_DE_SERVICIO'))
);

-- Tabla de configuración del distribuidor
CREATE TABLE IF NOT EXISTS configuracion (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL,
    descripcion TEXT,
    ultima_modificacion TEXT NOT NULL
);

-- Tabla de log de sincronizaciones
CREATE TABLE IF NOT EXISTS log_sincronizacion (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    tipo TEXT NOT NULL,
    estado TEXT NOT NULL,
    registros_enviados INTEGER DEFAULT 0,
    registros_recibidos INTEGER DEFAULT 0,
    mensaje_error TEXT,
    CONSTRAINT chk_tipo_sync CHECK (tipo IN ('MANUAL', 'AUTOMATICA', 'RECONEXION')),
    CONSTRAINT chk_estado_sync CHECK (estado IN ('EXITOSA', 'FALLIDA', 'PARCIAL'))
);

-- Índices para mejorar rendimiento
CREATE INDEX IF NOT EXISTS idx_transacciones_timestamp ON transacciones(timestamp);
CREATE INDEX IF NOT EXISTS idx_transacciones_sincronizado ON transacciones(sincronizado);
CREATE INDEX IF NOT EXISTS idx_transacciones_surtidor ON transacciones(surtidor_id);
CREATE INDEX IF NOT EXISTS idx_surtidores_estado ON surtidores(estado);

-- Insertar precios iniciales
INSERT OR IGNORE INTO precios (combustible, precio_base, precio_final, ultima_actualizacion) VALUES
('93', 1500, 1575, datetime('now')),
('95', 1600, 1680, datetime('now')),
('97', 1700, 1785, datetime('now')),
('DIESEL', 1400, 1470, datetime('now')),
('KEROSENE', 1300, 1365, datetime('now'));

-- Insertar configuración inicial
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion, ultima_modificacion) VALUES
('distribuidor_id', 'DIST-DEFAULT', 'Identificador único del distribuidor', datetime('now')),
('central_host', '192.168.10.100', 'IP del servidor central', datetime('now')),
('central_puerto', '5000', 'Puerto del servidor central', datetime('now')),
('puerto_local', '9090', 'Puerto para conexiones de surtidores', datetime('now')),
('margen_utilidad', '5.0', 'Margen de utilidad por defecto (%)', datetime('now')),
('intervalo_sync', '300', 'Intervalo de sincronización automática (segundos)', datetime('now')),
('intervalo_heartbeat', '30', 'Intervalo de heartbeat (segundos)', datetime('now'));
