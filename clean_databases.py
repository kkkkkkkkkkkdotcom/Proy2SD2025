"""
Script para limpiar solo las bases de datos
"""
import sqlite3

def limpiar_bd(db_path, nombre):
    """Limpia una base de datos específica"""
    print(f"🧹 Limpiando {nombre}...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transacciones")
        cursor.execute("DELETE FROM surtidores")
        conn.commit()
        count = cursor.execute("SELECT COUNT(*) FROM transacciones").fetchone()[0]
        conn.close()
        print(f"✅ {nombre} limpiada (transacciones: {count})")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    print("="*60)
    print("🧹 LIMPIEZA DE BASES DE DATOS")
    print("="*60)
    
    respuesta = input("\n¿Eliminar todas las transacciones? (s/N): ").strip().lower()
    if respuesta == 's':
        limpiar_bd('nivel2_distribuidor/database.db', 'Distribuidor')
        limpiar_bd('nivel3_central/database.db', 'Central')
        print("\n✅ Limpieza completada")
    else:
        print("❌ Operación cancelada")
