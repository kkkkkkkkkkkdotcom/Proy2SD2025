import sqlite3
import random
import time
from datetime import datetime
import threading
import uuid

class SistemaSimulador:
    """Simula el funcionamiento completo del sistema distribuido"""
    
    def __init__(self):
        self.db_distribuidor = 'nivel2_distribuidor/database.db'
        self.db_central = 'nivel3_central/database.db'
        self.running = False
        
        # Configuración de surtidores
        self.surtidores = [
            {'id': 'SURT-001', 'tipo': '93', 'estado': 'CONECTADO'},
            {'id': 'SURT-002', 'tipo': '95', 'estado': 'CONECTADO'},
            {'id': 'SURT-003', 'tipo': 'DIESEL', 'estado': 'CONECTADO'},
            {'id': 'SURT-004', 'tipo': '97', 'estado': 'DESCONECTADO'},
        ]
        
        # Precios por tipo de combustible
        self.precios = {
            '93': 1575,
            '95': 1680,
            '97': 1785,
            'DIESEL': 1470,
            'KEROSENE': 1365
        }
        
        # Obtener el último contador de transacciones de la BD
        self.contador_transacciones = self._obtener_ultimo_contador()
    
    def inicializar_surtidores(self):
        """Inicializa los surtidores en la BD del distribuidor"""
        conn = sqlite3.connect(self.db_distribuidor)
        cursor = conn.cursor()
        
        # Primero eliminar surtidores existentes para evitar conflictos
        cursor.execute("DELETE FROM surtidores")
        
        for surtidor in self.surtidores:
            try:
                cursor.execute("""
                    INSERT INTO surtidores 
                    (id, tipo_combustible, estado, ultima_conexion, ip, puerto, total_transacciones, total_litros, ultima_transaccion)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    surtidor['id'],
                    surtidor['tipo'],
                    surtidor['estado'],
                    datetime.now().isoformat(),
                    f'192.168.1.{random.randint(100, 200)}',
                    8080 + random.randint(1, 10),
                    0,
                    0.0,
                    None
                ))
                print(f"✅ Surtidor inicializado: {surtidor['id']} - Estado: {surtidor['estado']}")
            except Exception as e:
                print(f"❌ Error inicializando surtidor {surtidor['id']}: {e}")
        
        conn.commit()
        
        # Verificar que se insertaron correctamente
        cursor.execute("SELECT id, estado FROM surtidores")
        surtidores_db = cursor.fetchall()
        print(f"\n📊 Surtidores en BD: {len(surtidores_db)}")
        for s in surtidores_db:
            print(f"   - {s[0]}: {s[1]}")
        
        conn.close()
        print("✅ Surtidores inicializados correctamente\n")
    
    def _obtener_ultimo_contador(self):
        """Obtiene el último número de transacción de la BD"""
        try:
            conn = sqlite3.connect(self.db_distribuidor)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT MAX(CAST(SUBSTR(transaccion_id, 5) AS INTEGER))
                FROM transacciones
                WHERE transaccion_id LIKE 'TXN-%'
            """)
            resultado = cursor.fetchone()[0]
            conn.close()
            return resultado if resultado else 0
        except:
            return 0
    
    def generar_transaccion_surtidor(self):
        """Genera una transacción aleatoria en un surtidor"""
        # Seleccionar surtidor activo aleatorio
        surtidores_activos = [s for s in self.surtidores if s['estado'] == 'CONECTADO']
        if not surtidores_activos:
            return
        
        surtidor = random.choice(surtidores_activos)
        combustible = surtidor['tipo']
        
        # Generar datos aleatorios realistas
        litros = round(random.uniform(10, 80), 2)
        precio_unitario = self.precios[combustible]
        total = round(litros * precio_unitario, 2)
        
        # Generar ID único usando timestamp + UUID corto
        self.contador_transacciones += 1
        transaccion_id = f"TXN-{datetime.now().strftime('%Y%m%d')}-{self.contador_transacciones:04d}-{uuid.uuid4().hex[:6].upper()}"
        timestamp = datetime.now().isoformat()
        
        # Insertar en BD del distribuidor
        conn = sqlite3.connect(self.db_distribuidor)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO transacciones 
                (transaccion_id, surtidor_id, combustible, litros, precio_unitario, total, timestamp, sincronizado)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            """, (transaccion_id, surtidor['id'], combustible, litros, precio_unitario, total, timestamp))
            
            # Actualizar estadísticas del surtidor
            cursor.execute("""
                UPDATE surtidores 
                SET ultima_transaccion = ?,
                    total_transacciones = total_transacciones + 1,
                    total_litros = total_litros + ?
                WHERE id = ?
            """, (timestamp, litros, surtidor['id']))
            
            conn.commit()
            print(f"💰 Nueva transacción: {transaccion_id} | Surtidor: {surtidor['id']} | {litros}L {combustible} = ${total:,.0f}")
        except Exception as e:
            print(f"Error generando transacción: {e}")
        finally:
            conn.close()
    
    def sincronizar_a_central(self):
        """Sincroniza transacciones pendientes del distribuidor a la central"""
        conn_dist = sqlite3.connect(self.db_distribuidor)
        cursor_dist = conn_dist.cursor()
        
        # Obtener transacciones no sincronizadas
        cursor_dist.execute("""
            SELECT transaccion_id, surtidor_id, combustible, litros, precio_unitario, total, timestamp
            FROM transacciones
            WHERE sincronizado = 0
            LIMIT 10
        """)
        
        transacciones = cursor_dist.fetchall()
        
        if not transacciones:
            conn_dist.close()
            return
        
        # Insertar en central
        conn_central = sqlite3.connect(self.db_central)
        cursor_central = conn_central.cursor()
        
        sincronizadas = 0
        for txn in transacciones:
            try:
                cursor_central.execute("""
                    INSERT INTO transacciones 
                    (transaccion_id, distribuidor_id, surtidor_id, combustible, litros, precio_unitario, total, timestamp, fecha_recepcion)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    txn[0],  # transaccion_id
                    'DIST-CURICO',  # distribuidor_id
                    txn[1],  # surtidor_id
                    txn[2],  # combustible
                    txn[3],  # litros
                    txn[4],  # precio_unitario
                    txn[5],  # total
                    txn[6],  # timestamp
                    datetime.now().isoformat()  # fecha_recepcion
                ))
                
                # Marcar como sincronizada
                cursor_dist.execute("""
                    UPDATE transacciones 
                    SET sincronizado = 1, fecha_sincronizacion = ?
                    WHERE transaccion_id = ?
                """, (datetime.now().isoformat(), txn[0]))
                
                sincronizadas += 1
            except Exception as e:
                print(f"Error sincronizando {txn[0]}: {e}")
        
        conn_central.commit()
        conn_dist.commit()
        
        conn_central.close()
        conn_dist.close()
        
        if sincronizadas > 0:
            print(f"📤 Sincronizadas {sincronizadas} transacciones a la central")
    
    def cambiar_estado_surtidor_aleatorio(self):
        """Cambia aleatoriamente el estado de un surtidor"""
        surtidor = random.choice(self.surtidores)
        estados = ['CONECTADO', 'OCUPADO', 'DESCONECTADO']
        nuevo_estado = random.choice(estados)
        
        surtidor['estado'] = nuevo_estado
        
        conn = sqlite3.connect(self.db_distribuidor)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE surtidores 
            SET estado = ?, ultima_conexion = ?
            WHERE id = ?
        """, (nuevo_estado, datetime.now().isoformat(), surtidor['id']))
        conn.commit()
        conn.close()
        
        print(f"🔄 Estado cambiado: {surtidor['id']} -> {nuevo_estado}")
    
    def simular_nivel1(self):
        """Simula actividad del nivel 1 (surtidores)"""
        while self.running:
            # Generar transacciones con frecuencia variable
            if random.random() < 0.7:  # 70% de probabilidad
                self.generar_transaccion_surtidor()
            
            # Ocasionalmente cambiar estado de surtidor
            if random.random() < 0.1:  # 10% de probabilidad
                self.cambiar_estado_surtidor_aleatorio()
            
            time.sleep(random.uniform(2, 5))
    
    def simular_nivel2(self):
        """Simula actividad del nivel 2 (distribuidor)"""
        while self.running:
            # Sincronizar transacciones periódicamente
            self.sincronizar_a_central()
            time.sleep(random.uniform(8, 15))
    
    def limpiar_bases_datos(self):
        """Limpia las transacciones de las bases de datos (opcional)"""
        respuesta = input("¿Deseas limpiar las transacciones existentes? (s/N): ").strip().lower()
        if respuesta == 's':
            try:
                # Limpiar distribuidor
                conn = sqlite3.connect(self.db_distribuidor)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM transacciones")
                conn.commit()
                conn.close()
                
                # Limpiar central
                conn = sqlite3.connect(self.db_central)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM transacciones")
                conn.commit()
                conn.close()
                
                print("✅ Transacciones eliminadas")
                self.contador_transacciones = 0
            except Exception as e:
                print(f"❌ Error limpiando bases de datos: {e}")
        else:
            print("ℹ️  Continuando con datos existentes...")
    
    def iniciar(self):
        """Inicia la simulación"""
        print("🚀 Iniciando simulador del sistema distribuido...")
        self.limpiar_bases_datos()
        self.inicializar_surtidores()
        self.running = True
        
        # Crear threads para cada nivel
        thread_nivel1 = threading.Thread(target=self.simular_nivel1, daemon=True)
        thread_nivel2 = threading.Thread(target=self.simular_nivel2, daemon=True)
        
        thread_nivel1.start()
        thread_nivel2.start()
        
        print("✅ Simulador en ejecución")
        print("Presiona Ctrl+C para detener...\n")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹️  Deteniendo simulador...")
            self.running = False
            time.sleep(2)
            print("✅ Simulador detenido")

if __name__ == '__main__':
    simulador = SistemaSimulador()
    simulador.iniciar()