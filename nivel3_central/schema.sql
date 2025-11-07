-- Esquema de Base de Datos para CENTRAL (Casa Matriz)
-- SQLite 3

-- Tabla de transacciones consolidadas de todos los distribuidores
CREATE TABLE IF NOT EXISTS transacciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaccion_id TEXT UNIQUE NOT NULL,
    distribuidor_id TEXT NOT NULL,
    surtidor_id TEXT NOT NULL,
    combustible TEXT NOT NULL,
    litros REAL NOT NULL,
    precio_unitario REAL NOT NULL,
    total REAL NOT NULL,
    timestamp TEXT NOT NULL,
    fecha_recepcion TEXT NOT NULL,
    CONSTRAINT chk_litros CHECK (litros > 0),
    CONSTRAINT chk_precio CHECK (precio_unitario > 0),
    CONSTRAINT chk_total CHECK (total > 0)
);

-- Tabla de precios base (establecidos por la central)
CREATE TABLE IF NOT EXISTS precios_base (
    combustible TEXT PRIMARY KEY,
    precio_base REAL NOT NULL,
    ultima_actualizacion TEXT NOT NULL,
    actualizado_por TEXT DEFAULT 'SISTEMA',
    CONSTRAINT chk_precio_base CHECK (precio_base > 0)
);

-- Tabla de distribuidores registrados
CREATE TABLE IF NOT EXISTS distribuidores (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    ciudad TEXT NOT NULL,
    ip TEXT,
    puerto INTEGER,
    estado TEXT DEFAULT 'DESCONECTADO',
    margen_utilidad REAL DEFAULT 5.0,
    ultima_conexion TEXT,
    ultima_sincronizacion TEXT,
    total_transacciones INTEGER DEFAULT 0,
    total_ventas REAL DEFAULT 0,
    CONSTRAINT chk_estado CHECK (estado IN ('CONECTADO', 'DESCONECTADO', 'ERROR')),
    CONSTRAINT chk_margen CHECK (margen_utilidad >= 0)
);

-- Tabla de surtidores (vista consolidada)
CREATE TABLE IF NOT EXISTS surtidores (
    id TEXT PRIMARY KEY,
    distribuidor_id TEXT NOT NULL,
    tipo_combustible TEXT NOT NULL,
    estado TEXT,
    ultima_conexion TEXT,
    total_transacciones INTEGER DEFAULT 0,
    total_litros REAL DEFAULT 0,
    FOREIGN KEY (distribuidor_id) REFERENCES distribuidores(id)
);

-- Tabla de configuración de la central
CREATE TABLE IF NOT EXISTS configuracion (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL,
    descripcion TEXT,
    ultima_modificacion TEXT NOT NULL
);

-- Tabla de log de actualizaciones de precios
CREATE TABLE IF NOT EXISTS log_actualizacion_precios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    combustible TEXT NOT NULL,
    precio_anterior REAL,
    precio_nuevo REAL NOT NULL,
    timestamp TEXT NOT NULL,
    usuario TEXT DEFAULT 'SISTEMA',
    motivo TEXT
);

-- Tabla de estadísticas diarias (para reportes)
CREATE TABLE IF NOT EXISTS estadisticas_diarias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha TEXT NOT NULL,
    distribuidor_id TEXT,
    combustible TEXT,
    total_transacciones INTEGER DEFAULT 0,
    total_litros REAL DEFAULT 0,
    total_ventas REAL DEFAULT 0,
    UNIQUE(fecha, distribuidor_id, combustible)
);

-- Índices para mejorar rendimiento de consultas
CREATE INDEX IF NOT EXISTS idx_transacciones_timestamp ON transacciones(timestamp);
CREATE INDEX IF NOT EXISTS idx_transacciones_distribuidor ON transacciones(distribuidor_id);
CREATE INDEX IF NOT EXISTS idx_transacciones_combustible ON transacciones(combustible);
CREATE INDEX IF NOT EXISTS idx_transacciones_fecha ON transacciones(date(timestamp));
CREATE INDEX IF NOT EXISTS idx_surtidores_distribuidor ON surtidores(distribuidor_id);
CREATE INDEX IF NOT EXISTS idx_estadisticas_fecha ON estadisticas_diarias(fecha);

-- Vista para reportes de ventas por distribuidor
CREATE VIEW IF NOT EXISTS vista_ventas_distribuidor AS
SELECT 
    d.id as distribuidor_id,
    d.nombre as distribuidor_nombre,
    d.ciudad,
    COUNT(t.id) as total_transacciones,
    SUM(t.litros) as total_litros,
    SUM(t.total) as total_ventas,
    MAX(t.timestamp) as ultima_venta
FROM distribuidores d
LEFT JOIN transacciones t ON d.id = t.distribuidor_id
GROUP BY d.id, d.nombre, d.ciudad;

-- Vista para reportes de ventas por combustible
CREATE VIEW IF NOT EXISTS vista_ventas_combustible AS
SELECT 
    combustible,
    COUNT(*) as total_transacciones,
    SUM(litros) as total_litros,
    SUM(total) as total_ventas,
    AVG(precio_unitario) as precio_promedio,
    MIN(timestamp) as primera_venta,
    MAX(timestamp) as ultima_venta
FROM transacciones
GROUP BY combustible;

-- Insertar precios base iniciales
INSERT OR IGNORE INTO precios_base (combustible, precio_base, ultima_actualizacion) VALUES
('93', 1500, datetime('now')),
('95', 1600, datetime('now')),
('97', 1700, datetime('now')),
('DIESEL', 1400, datetime('now')),
('KEROSENE', 1300, datetime('now'));

-- Insertar configuración inicial
INSERT OR IGNORE INTO configuracion (clave, valor, descripcion, ultima_modificacion) VALUES
('puerto_servidor', '5000', 'Puerto del servidor central', datetime('now')),
('intervalo_heartbeat', '30', 'Intervalo de heartbeat (segundos)', datetime('now')),
('max_intentos_reconexion', '5', 'Máximo intentos de reconexión', datetime('now')),
('timeout_conexion', '10', 'Timeout de conexión (segundos)', datetime('now'));

-- Insertar distribuidores de ejemplo
INSERT OR IGNORE INTO distribuidores (id, nombre, ciudad, ip, puerto) VALUES
('DIST-CURICO', 'Distribuidor Curicó', 'Curicó', '192.168.20.100', 9090),
('DIST-CHIMBARONGO', 'Distribuidor Chimbarongo', 'Chimbarongo', '192.168.30.100', 9090);
