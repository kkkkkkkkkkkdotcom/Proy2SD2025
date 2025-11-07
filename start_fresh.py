"""
Script para iniciar el sistema desde cero (limpiando datos anteriores)
"""
import sqlite3
import subprocess
import sys
import time

def limpiar_bases_datos():
    """Limpia completamente las bases de datos"""
    print("🧹 Limpiando bases de datos...")
    
    try:
        # Limpiar distribuidor
        conn = sqlite3.connect('nivel2_distribuidor/database.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transacciones")
        cursor.execute("DELETE FROM surtidores")
        cursor.execute("DELETE FROM log_sincronizacion")
        conn.commit()
        conn.close()
        print("✅ Base de datos del distribuidor limpiada")
        
        # Limpiar central
        conn = sqlite3.connect('nivel3_central/database.db')
        cursor = conn.cursor()
        cursor.execute("DELETE FROM transacciones")
        cursor.execute("DELETE FROM surtidores")
        cursor.execute("DELETE FROM log_actualizacion_precios")
        conn.commit()
        conn.close()
        print("✅ Base de datos de la central limpiada")
        
        return True
    except Exception as e:
        print(f"❌ Error limpiando bases de datos: {e}")
        return False

def main():
    print("="*60)
    print("🚀 INICIO LIMPIO DEL SISTEMA DISTRIBUIDO")
    print("="*60)
    print("\nEsto eliminará todas las transacciones existentes.\n")
    
    respuesta = input("¿Continuar? (s/N): ").strip().lower()
    if respuesta != 's':
        print("❌ Operación cancelada")
        return
    
    # Limpiar bases de datos
    if not limpiar_bases_datos():
        return
    
    print("\n" + "="*60)
    print("Iniciando componentes del sistema...")
    print("="*60 + "\n")
    
    procesos = []
    
    try:
        # Iniciar simulador
        print("🎮 Iniciando simulador...")
        proc_sim = subprocess.Popen(
            [sys.executable, "simulator.py"],
            stdin=subprocess.PIPE
        )
        # Enviar 'n' automáticamente para no limpiar de nuevo
        time.sleep(0.5)
        try:
            proc_sim.stdin.write(b'n\n')
            proc_sim.stdin.flush()
        except:
            pass
        procesos.append(proc_sim)
        time.sleep(2)
        
        # Iniciar webapp
        print("🌐 Iniciando servidor web...")
        proc_web = subprocess.Popen(
            [sys.executable, "webapp/app.py"]
        )
        procesos.append(proc_web)
        time.sleep(3)
        
        print("\n" + "="*60)
        print("✅ SISTEMA INICIADO CORRECTAMENTE")
        print("="*60)
        print("\n📊 Dashboard: http://localhost:5000")
        print("\nPresiona Ctrl+C para detener todos los servicios...\n")
        
        # Mantener vivo
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Deteniendo todos los servicios...")
        for proc in procesos:
            proc.terminate()
        time.sleep(2)
        print("✅ Sistema detenido")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        for proc in procesos:
            proc.terminate()

if __name__ == '__main__':
    main()
