from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import json
import sqlite3
from threading import Thread
import time
import os
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu-clave-secreta'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Rutas a las bases de datos
DB_DISTRIBUIDOR = os.path.join(os.path.dirname(__file__), '..', 'nivel2_distribuidor', 'database.db')
DB_CENTRAL = os.path.join(os.path.dirname(__file__), '..', 'nivel3_central', 'database.db')

# Variable global para controlar el thread
updating = False

# Rutas principales
@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/api/surtidores')
def get_surtidores():
    """Obtiene datos de todos los surtidores"""
    try:
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                t.id,
                t.timestamp,
                t.surtidor_id,
                t.total,
                CASE WHEN t.sincronizado = 1 THEN 'Sincronizado' ELSE 'Pendiente' END as estado
            FROM transacciones t 
            ORDER BY t.timestamp DESC 
            LIMIT 50
        """)
        data = cursor.fetchall()
        conn.close()
        return jsonify(data)
    except Exception as e:
        print(f"Error en get_surtidores: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])

@app.route('/api/central')
def get_central():
    """Obtiene datos consolidados de la central"""
    try:
        conn = sqlite3.connect(DB_CENTRAL)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                id,
                timestamp,
                distribuidor_id,
                total,
                combustible
            FROM transacciones 
            ORDER BY timestamp DESC 
            LIMIT 50
        """)
        data = cursor.fetchall()
        conn.close()
        return jsonify(data)
    except Exception as e:
        print(f"Error en get_central: {e}")
        import traceback
        traceback.print_exc()
        return jsonify([])

@app.route('/api/precios')
def get_precios():
    """Obtiene los precios actuales"""
    try:
        conn = sqlite3.connect(DB_CENTRAL)
        cursor = conn.cursor()
        cursor.execute("SELECT combustible, precio_base, ultima_actualizacion FROM precios_base")
        precios = cursor.fetchall()
        conn.close()
        return jsonify([{
            'combustible': p[0],
            'precio_base': p[1],
            'ultima_actualizacion': p[2]
        } for p in precios])
    except Exception as e:
        print(f"Error obteniendo precios: {e}")
        return jsonify([])

@app.route('/api/precios/actualizar', methods=['POST'])
def actualizar_precios():
    """Actualiza precios base desde la central"""
    try:
        data = request.json
        combustible = data.get('combustible')
        nuevo_precio = float(data.get('precio'))
        
        # Actualizar en central
        conn_central = sqlite3.connect(DB_CENTRAL)
        cursor_central = conn_central.cursor()
        cursor_central.execute("""
            UPDATE precios_base 
            SET precio_base = ?, ultima_actualizacion = ?
            WHERE combustible = ?
        """, (nuevo_precio, datetime.now().isoformat(), combustible))
        
        # Registrar en log
        cursor_central.execute("""
            INSERT INTO log_actualizacion_precios (combustible, precio_anterior, precio_nuevo, timestamp, motivo)
            SELECT combustible, precio_base, ?, datetime('now'), ?
            FROM precios_base WHERE combustible = ?
        """, (nuevo_precio, data.get('motivo', 'Actualización manual'), combustible))
        
        conn_central.commit()
        conn_central.close()
        
        # Propagar a distribuidor
        conn_dist = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor_dist = conn_dist.cursor()
        
        # Obtener margen del distribuidor
        cursor_dist.execute("SELECT valor FROM configuracion WHERE clave = 'margen_utilidad'")
        margen_row = cursor_dist.fetchone()
        margen = float(margen_row[0]) if margen_row else 5.0
        
        precio_final = nuevo_precio * (1 + margen / 100)
        
        cursor_dist.execute("""
            UPDATE precios 
            SET precio_base = ?, 
                precio_final = ?,
                ultima_actualizacion = ?
            WHERE combustible = ?
        """, (nuevo_precio, precio_final, datetime.now().isoformat(), combustible))
        
        conn_dist.commit()
        conn_dist.close()
        
        return jsonify({'success': True, 'mensaje': f'Precio actualizado: {combustible} = ${nuevo_precio}'})
    except Exception as e:
        print(f"Error actualizando precios: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/margen')
def get_margen():
    """Obtiene el margen de utilidad del distribuidor"""
    try:
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        cursor.execute("SELECT valor FROM configuracion WHERE clave = 'margen_utilidad'")
        margen_row = cursor.fetchone()
        margen = float(margen_row[0]) if margen_row else 5.0
        conn.close()
        return jsonify({'margen': margen})
    except Exception as e:
        print(f"Error obteniendo margen: {e}")
        return jsonify({'margen': 5.0})

@app.route('/api/margen/actualizar', methods=['POST'])
def actualizar_margen():
    """Actualiza el margen de utilidad del distribuidor"""
    try:
        data = request.json
        nuevo_margen = float(data.get('margen'))
        
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        
        # Actualizar margen
        cursor.execute("""
            UPDATE configuracion 
            SET valor = ?, ultima_modificacion = ?
            WHERE clave = 'margen_utilidad'
        """, (str(nuevo_margen), datetime.now().isoformat()))
        
        # Recalcular todos los precios finales
        cursor.execute("""
            UPDATE precios 
            SET margen_utilidad = ?,
                precio_final = precio_base * (1 + ? / 100.0),
                ultima_actualizacion = ?
        """, (nuevo_margen, nuevo_margen, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'mensaje': f'Margen actualizado a {nuevo_margen}%'})
    except Exception as e:
        print(f"Error actualizando margen: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/debug/status')
def debug_status():
    """Endpoint de debug para verificar el estado del sistema"""
    return jsonify({
        'surtidores': get_surtidores_status(),
        'distribuidor': get_distribuidor_status(),
        'central': get_central_status(),
        'db_paths': {
            'distribuidor': DB_DISTRIBUIDOR,
            'central': DB_CENTRAL,
            'distribuidor_exists': os.path.exists(DB_DISTRIBUIDOR),
            'central_exists': os.path.exists(DB_CENTRAL)
        }
    })

@app.route('/api/ventas-por-surtidor')
def get_ventas_por_surtidor():
    """Obtiene ventas totales por surtidor"""
    try:
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                surtidor_id,
                COUNT(*) as num_transacciones,
                SUM(total) as total_ventas
            FROM transacciones
            WHERE DATE(timestamp) = DATE('now')
            GROUP BY surtidor_id
            ORDER BY total_ventas DESC
        """)
        data = cursor.fetchall()
        conn.close()
        
        return jsonify([{
            'surtidor': row[0],
            'transacciones': row[1],
            'total': float(row[2] or 0)
        } for row in data])
    except Exception as e:
        print(f"Error obteniendo ventas por surtidor: {e}")
        return jsonify([])

@app.route('/api/ventas-por-combustible')
def get_ventas_por_combustible():
    """Obtiene ventas totales por tipo de combustible"""
    try:
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        cursor.execute("""
            SELECT 
                combustible,
                COUNT(*) as num_transacciones,
                SUM(litros) as total_litros,
                SUM(total) as total_ventas
            FROM transacciones
            WHERE DATE(timestamp) = DATE('now')
            GROUP BY combustible
            ORDER BY total_ventas DESC
        """)
        data = cursor.fetchall()
        conn.close()
        
        return jsonify([{
            'combustible': row[0],
            'transacciones': row[1],
            'litros': float(row[2] or 0),
            'total': float(row[3] or 0)
        } for row in data])
    except Exception as e:
        print(f"Error obteniendo ventas por combustible: {e}")
        return jsonify([])

# WebSocket para actualizaciones en tiempo real
@socketio.on('connect')
def handle_connect():
    global updating
    print('✅ Cliente conectado')
    emit('status', {'data': 'Conectado al servidor'})
    
    # Iniciar actualizaciones si no están corriendo
    if not updating:
        updating = True
        socketio.start_background_task(background_updates)

@socketio.on('disconnect')
def handle_disconnect():
    print('❌ Cliente desconectado')

def background_updates():
    """Envía actualizaciones en tiempo real"""
    global updating
    print("🔄 Thread de actualizaciones iniciado")
    
    while updating:
        try:
            data = {
                'timestamp': time.time(),
                'surtidores': get_surtidores_status(),
                'distribuidor': get_distribuidor_status(),
                'central': get_central_status()
            }
            socketio.emit('update', data)
            print(f"📊 Dashboard actualizado - Surtidores: A={data['surtidores']['activos']}/I={data['surtidores']['inactivos']}, Distribuidor: C={data['distribuidor']['cola']}/P={data['distribuidor']['procesadas']}, Central: T={data['central']['total_transacciones']}/V=${data['central']['ventas_hoy']:,.0f}")
        except Exception as e:
            print(f"❌ Error en background_updates: {e}")
            import traceback
            traceback.print_exc()
        
        socketio.sleep(2)  # Usar socketio.sleep en lugar de time.sleep

def get_surtidores_status():
    """Obtiene estado real de surtidores desde nivel2_distribuidor"""
    try:
        if not os.path.exists(DB_DISTRIBUIDOR):
            return {'activos': 0, 'inactivos': 0}
            
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        
        # Contar surtidores activos (conectados o ocupados)
        cursor.execute("""
            SELECT COUNT(*) FROM surtidores 
            WHERE estado IN ('CONECTADO', 'OCUPADO')
        """)
        activos = cursor.fetchone()[0] or 0
        
        # Contar surtidores inactivos
        cursor.execute("""
            SELECT COUNT(*) FROM surtidores 
            WHERE estado IN ('DESCONECTADO', 'FUERA_DE_SERVICIO')
        """)
        inactivos = cursor.fetchone()[0] or 0
        
        conn.close()
        return {'activos': activos, 'inactivos': inactivos}
    except Exception as e:
        print(f"❌ Error obteniendo estado surtidores: {e}")
        import traceback
        traceback.print_exc()
        return {'activos': 0, 'inactivos': 0}

def get_distribuidor_status():
    """Obtiene estado real del distribuidor desde nivel2_distribuidor"""
    try:
        if not os.path.exists(DB_DISTRIBUIDOR):
            return {'cola': 0, 'procesadas': 0}
            
        conn = sqlite3.connect(DB_DISTRIBUIDOR)
        cursor = conn.cursor()
        
        # Transacciones pendientes de sincronizar
        cursor.execute("""
            SELECT COUNT(*) FROM transacciones 
            WHERE sincronizado = 0
        """)
        cola = cursor.fetchone()[0] or 0
        
        # Transacciones sincronizadas
        cursor.execute("""
            SELECT COUNT(*) FROM transacciones 
            WHERE sincronizado = 1
        """)
        procesadas = cursor.fetchone()[0] or 0
        
        conn.close()
        return {'cola': cola, 'procesadas': procesadas}
    except Exception as e:
        print(f"❌ Error obteniendo estado distribuidor: {e}")
        import traceback
        traceback.print_exc()
        return {'cola': 0, 'procesadas': 0}

def get_central_status():
    """Obtiene estado real de la central desde nivel3_central"""
    try:
        if not os.path.exists(DB_CENTRAL):
            return {'total_transacciones': 0, 'ventas_hoy': 0}
            
        conn = sqlite3.connect(DB_CENTRAL)
        cursor = conn.cursor()
        
        # Total de transacciones y ventas del día actual
        cursor.execute("""
            SELECT 
                COUNT(*) as total,
                COALESCE(SUM(total), 0) as ventas
            FROM transacciones 
            WHERE DATE(timestamp) = DATE('now')
        """)
        row = cursor.fetchone()
        total_trans = row[0] or 0
        ventas = row[1] or 0
        
        conn.close()
        return {'total_transacciones': total_trans, 'ventas_hoy': float(ventas)}
    except Exception as e:
        print(f"❌ Error obteniendo estado central: {e}")
        import traceback
        traceback.print_exc()
        return {'total_transacciones': 0, 'ventas_hoy': 0}

if __name__ == '__main__':
    # Verificar que existan las bases de datos
    print("\n" + "="*60)
    print("🔍 Verificando bases de datos...")
    print("="*60)
    
    if not os.path.exists(DB_DISTRIBUIDOR):
        print(f"⚠️  Advertencia: No existe {DB_DISTRIBUIDOR}")
        print("   Ejecuta: python init_databases.py")
    else:
        print(f"✅ BD Distribuidor encontrada: {DB_DISTRIBUIDOR}")
    
    if not os.path.exists(DB_CENTRAL):
        print(f"⚠️  Advertencia: No existe {DB_CENTRAL}")
        print("   Ejecuta: python init_databases.py")
    else:
        print(f"✅ BD Central encontrada: {DB_CENTRAL}")
    
    print("\n" + "="*60)
    print("🚀 Iniciando servidor Flask-SocketIO...")
    print("="*60)
    print("📊 Dashboard: http://localhost:5000")
    print("🔧 Debug: http://localhost:5000/api/debug/status")
    print("\n")
    
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)