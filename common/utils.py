"""
Utilidades Comunes - Sistema Distribuido de Combustibles
Funciones auxiliares compartidas entre todos los niveles
"""

import logging
import socket
import struct
from datetime import datetime
from typing import Optional

# Configuración de logging
def configurar_logger(nombre: str, nivel=logging.INFO, archivo: Optional[str] = None):
    """Configura un logger con formato estándar"""
    logger = logging.getLogger(nombre)
    logger.setLevel(nivel)
    
    # Formato
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler para consola
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Handler para archivo si se especifica
    if archivo:
        file_handler = logging.FileHandler(archivo, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger

# Formateo de valores
def formatear_precio(precio: float) -> str:
    """Formatea un precio en pesos chilenos"""
    return f"${precio:,.0f}".replace(",", ".")

def formatear_litros(litros: float) -> str:
    """Formatea cantidad de litros"""
    return f"{litros:.2f} L"

def formatear_timestamp(timestamp: str = None) -> str:
    """Formatea timestamp para visualización"""
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime("%d/%m/%Y %H:%M:%S")
    except:
        return timestamp

# Validaciones
def validar_combustible(combustible: str) -> bool:
    """Valida que el tipo de combustible sea válido"""
    combustibles_validos = ["93", "95", "97", "DIESEL", "KEROSENE"]
    return combustible.upper() in combustibles_validos

def validar_precio(precio: float) -> bool:
    """Valida que el precio sea válido"""
    return precio > 0 and precio < 10000  # Rango razonable en pesos chilenos

def validar_litros(litros: float) -> bool:
    """Valida que la cantidad de litros sea válida"""
    return litros > 0 and litros <= 1000  # Máximo 1000 litros por transacción

# Comunicación de red
def enviar_mensaje(sock: socket.socket, mensaje: str) -> bool:
    """
    Envía un mensaje por socket con prefijo de longitud
    Formato: [4 bytes longitud][mensaje]
    """
    try:
        mensaje_bytes = mensaje.encode('utf-8')
        longitud = len(mensaje_bytes)
        
        # Enviar longitud (4 bytes, unsigned int, big-endian)
        sock.sendall(struct.pack('>I', longitud))
        
        # Enviar mensaje
        sock.sendall(mensaje_bytes)
        return True
    except Exception as e:
        logging.error(f"Error al enviar mensaje: {e}")
        return False

def recibir_mensaje(sock: socket.socket, timeout: Optional[float] = None) -> Optional[str]:
    """
    Recibe un mensaje por socket con prefijo de longitud
    Formato: [4 bytes longitud][mensaje]
    """
    try:
        # Configurar timeout si se especifica
        if timeout:
            sock.settimeout(timeout)
        
        # Recibir longitud (4 bytes)
        longitud_bytes = recibir_exacto(sock, 4)
        if not longitud_bytes:
            return None
        
        longitud = struct.unpack('>I', longitud_bytes)[0]
        
        # Recibir mensaje
        mensaje_bytes = recibir_exacto(sock, longitud)
        if not mensaje_bytes:
            return None
        
        return mensaje_bytes.decode('utf-8')
    except socket.timeout:
        logging.warning("Timeout al recibir mensaje")
        return None
    except Exception as e:
        logging.error(f"Error al recibir mensaje: {e}")
        return None
    finally:
        if timeout:
            sock.settimeout(None)

def recibir_exacto(sock: socket.socket, n: int) -> Optional[bytes]:
    """Recibe exactamente n bytes del socket"""
    datos = b''
    while len(datos) < n:
        fragmento = sock.recv(n - len(datos))
        if not fragmento:
            return None
        datos += fragmento
    return datos

def verificar_conexion(host: str, puerto: int, timeout: float = 3.0) -> bool:
    """Verifica si un host:puerto está accesible"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        resultado = sock.connect_ex((host, puerto))
        sock.close()
        return resultado == 0
    except:
        return False

# Cálculos
def calcular_total(litros: float, precio_unitario: float) -> float:
    """Calcula el total de una transacción"""
    return round(litros * precio_unitario, 2)

def aplicar_margen(precio_base: float, margen_porcentaje: float) -> float:
    """Aplica un margen de utilidad a un precio base"""
    return round(precio_base * (1 + margen_porcentaje / 100), 2)

# Conversiones
def timestamp_a_datetime(timestamp: str) -> datetime:
    """Convierte timestamp ISO a objeto datetime"""
    try:
        return datetime.fromisoformat(timestamp)
    except:
        return datetime.now()

def datetime_a_timestamp(dt: datetime) -> str:
    """Convierte datetime a timestamp ISO"""
    return dt.isoformat()

# Estado del sistema
class EstadoConexion:
    """Estados posibles de una conexión"""
    CONECTADO = "CONECTADO"
    DESCONECTADO = "DESCONECTADO"
    CONECTANDO = "CONECTANDO"
    ERROR = "ERROR"

class EstadoSurtidor:
    """Estados posibles de un surtidor"""
    DISPONIBLE = "DISPONIBLE"
    OCUPADO = "OCUPADO"
    FUERA_DE_SERVICIO = "FUERA_DE_SERVICIO"

# Generación de IDs
def generar_id_surtidor(numero: int) -> str:
    """Genera ID de surtidor"""
    return f"SURT-{numero:03d}"

def generar_id_distribuidor(ciudad: str) -> str:
    """Genera ID de distribuidor"""
    return f"DIST-{ciudad.upper()}"

# Archivos y rutas
def obtener_ruta_db(nivel: str, nombre_archivo: str = "database.db") -> str:
    """Obtiene la ruta del archivo de base de datos"""
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, nivel, nombre_archivo)

def obtener_ruta_config(nivel: str) -> str:
    """Obtiene la ruta del archivo de configuración"""
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, nivel, "config.json")
