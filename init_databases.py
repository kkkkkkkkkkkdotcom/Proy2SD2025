import sqlite3
import os

def init_database(db_path, schema_path):
    """Inicializa una base de datos con su schema"""
    print(f"Inicializando {db_path}...")
    
    # Leer el schema
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema_sql = f.read()
    
    # Conectar y ejecutar
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()
    
    print(f"✅ {db_path} inicializada correctamente")

if __name__ == '__main__':
    # Inicializar nivel2_distribuidor
    init_database(
        'nivel2_distribuidor/database.db',
        'nivel2_distribuidor/schema.sql'
    )
    
    # Inicializar nivel3_central
    init_database(
        'nivel3_central/database.db',
        'nivel3_central/schema.sql'
    )
    
    print("\n🎉 Todas las bases de datos inicializadas correctamente!")