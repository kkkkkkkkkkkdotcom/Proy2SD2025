import sqlite3
from datetime import datetime

def insert_test_data():
    """Inserta datos de prueba en las bases de datos"""
    
    # Datos para nivel2_distribuidor
    print("Insertando datos en nivel2_distribuidor...")
    conn = sqlite3.connect('nivel2_distribuidor/database.db')
    cursor = conn.cursor()
    
    # Insertar surtidores
    cursor.executemany("""
        INSERT OR IGNORE INTO surtidores (id, tipo_combustible, estado, ultima_conexion, ip, puerto)
        VALUES (?, ?, ?, ?, ?, ?)
    """, [
        ('SURT-001', '93', 'CONECTADO', datetime.now().isoformat(), '192.168.1.101', 8081),
        ('SURT-002', '95', 'CONECTADO', datetime.now().isoformat(), '192.168.1.102', 8082),
        ('SURT-003', 'DIESEL', 'OCUPADO', datetime.now().isoformat(), '192.168.1.103', 8083),
        ('SURT-004', '97', 'DESCONECTADO', datetime.now().isoformat(), '192.168.1.104', 8084),
    ])
    
    # Insertar transacciones
    cursor.executemany("""
        INSERT INTO transacciones (transaccion_id, surtidor_id, combustible, litros, precio_unitario, total, timestamp, sincronizado)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        ('TXN-001', 'SURT-001', '93', 45.5, 1575, 71662.5, datetime.now().isoformat(), 1),
        ('TXN-002', 'SURT-002', '95', 30.0, 1680, 50400, datetime.now().isoformat(), 1),
        ('TXN-003', 'SURT-003', 'DIESEL', 60.0, 1470, 88200, datetime.now().isoformat(), 0),
        ('TXN-004', 'SURT-001', '93', 25.0, 1575, 39375, datetime.now().isoformat(), 0),
    ])
    
    conn.commit()
    conn.close()
    print("✅ Datos insertados en nivel2_distribuidor")
    
    # Datos para nivel3_central
    print("Insertando datos en nivel3_central...")
    conn = sqlite3.connect('nivel3_central/database.db')
    cursor = conn.cursor()
    
    # Insertar transacciones consolidadas
    cursor.executemany("""
        INSERT INTO transacciones (transaccion_id, distribuidor_id, surtidor_id, combustible, litros, precio_unitario, total, timestamp, fecha_recepcion)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, [
        ('TXN-001', 'DIST-CURICO', 'SURT-001', '93', 45.5, 1575, 71662.5, datetime.now().isoformat(), datetime.now().isoformat()),
        ('TXN-002', 'DIST-CURICO', 'SURT-002', '95', 30.0, 1680, 50400, datetime.now().isoformat(), datetime.now().isoformat()),
        ('TXN-005', 'DIST-CHIMBARONGO', 'SURT-101', 'DIESEL', 50.0, 1470, 73500, datetime.now().isoformat(), datetime.now().isoformat()),
    ])
    
    conn.commit()
    conn.close()
    print("✅ Datos insertados en nivel3_central")
    
    print("\n🎉 Datos de prueba insertados correctamente!")

if __name__ == '__main__':
    insert_test_data()