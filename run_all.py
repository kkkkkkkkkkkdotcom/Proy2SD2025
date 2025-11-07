import subprocess
import time
import sys
import os

def ejecutar_comando(comando, nombre):
    """Ejecuta un comando en un proceso separado"""
    print(f"🚀 Iniciando {nombre}...")
    return subprocess.Popen(
        comando,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )

def main():
    procesos = []
    
    try:
        # 1. Inicializar bases de datos
        print("📦 Inicializando bases de datos...")
        subprocess.run([sys.executable, "init_databases.py"], check=True)
        time.sleep(1)
        
        # 2. Iniciar simulador
        print("\n🎮 Iniciando simulador...")
        proc_sim = ejecutar_comando(f"{sys.executable} simulator.py", "Simulador")
        procesos.append(proc_sim)
        time.sleep(2)
        
        # 3. Iniciar webapp
        print("\n🌐 Iniciando servidor web...")
        proc_web = ejecutar_comando(f"{sys.executable} webapp/app.py", "WebApp")
        procesos.append(proc_web)
        time.sleep(3)
        
        print("\n" + "="*60)
        print("✅ Sistema completamente iniciado!")
        print("="*60)
        print("\n📊 Dashboard disponible en: http://localhost:5000")
        print("\nPresiona Ctrl+C para detener todos los servicios...\n")
        
        # Mantener vivo
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n⏹️  Deteniendo todos los servicios...")
        for proc in procesos:
            proc.terminate()
        time.sleep(2)
        print("✅ Sistema detenido completamente")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        for proc in procesos:
            proc.terminate()

if __name__ == '__main__':
    main()