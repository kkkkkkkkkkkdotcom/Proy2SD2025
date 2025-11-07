import sqlite3
import os

def check_database(db_path, name):
    """Verifica el contenido de una base de datos"""
    print(f"\n{'='*60}")
    print(f"📊 Verificando {name}")
    print(f"{'='*60}")
    
    if not os.path.exists(db_path):
        print(f"❌ La base de datos no existe: {db_path}")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Listar tablas
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    print(f"\nTablas encontradas: {len(tables)}")
    for table in tables:
        print(f"  - {table[0]}")
    
    # Verificar contenido de tablas principales
    if name == "Distribuidor":
        # Surtidores
        cursor.execute("SELECT id, estado FROM surtidores")
        surtidores = cursor.fetchall()
        print(f"\n🚰 Surtidores: {len(surtidores)}")
        for s in surtidores:
            print(f"  - {s[0]}: {s[1]}")
        
        # Transacciones
        cursor.execute("SELECT COUNT(*), SUM(CASE WHEN sincronizado=0 THEN 1 ELSE 0 END), SUM(CASE WHEN sincronizado=1 THEN 1 ELSE 0 END) FROM transacciones")
        stats = cursor.fetchone()
        print(f"\n💰 Transacciones:")
        print(f"  - Total: {stats[0]}")
        print(f"  - Pendientes: {stats[1]}")
        print(f"  - Sincronizadas: {stats[2]}")
    
    elif name == "Central":
        # Transacciones
        cursor.execute("SELECT COUNT(*), COALESCE(SUM(total), 0) FROM transacciones WHERE DATE(timestamp) = DATE('now')")
        stats = cursor.fetchone()
        print(f"\n💰 Transacciones de hoy:")
        print(f"  - Total: {stats[0]}")
        print(f"  - Ventas: ${stats[1]:,.2f}")
    
    conn.close()

if __name__ == '__main__':
    check_database('nivel2_distribuidor/database.db', 'Distribuidor')
    check_database('nivel3_central/database.db', 'Central')
    print("\n" + "="*60)