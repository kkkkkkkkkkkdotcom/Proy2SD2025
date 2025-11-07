"""
Protocolo de Comunicación - Sistema Distribuido de Combustibles
Definición de mensajes y formato de comunicación entre niveles
"""

import json
import uuid
from datetime import datetime
from enum import Enum

class TipoMensaje(Enum):
    """Tipos de mensajes del protocolo"""
    UPDATE_PRICE = "UPDATE_PRICE"
    TRANSACTION = "TRANSACTION"
    ACK = "ACK"
    SYNC_REQUEST = "SYNC_REQUEST"
    SYNC_RESPONSE = "SYNC_RESPONSE"
    HEARTBEAT = "HEARTBEAT"
    ERROR = "ERROR"

class TipoCombustible(Enum):
    """Tipos de combustible disponibles"""
    GASOLINA_93 = "93"
    GASOLINA_95 = "95"
    GASOLINA_97 = "97"
    DIESEL = "DIESEL"
    KEROSENE = "KEROSENE"

class Mensaje:
    """Clase base para mensajes del protocolo"""
    
    def __init__(self, tipo: TipoMensaje):
        self.id = str(uuid.uuid4())
        self.tipo = tipo.value
        self.timestamp = datetime.now().isoformat()
    
    def to_json(self) -> str:
        """Convierte el mensaje a JSON"""
        return json.dumps(self.__dict__)
    
    @staticmethod
    def from_json(json_str: str) -> dict:
        """Parsea un mensaje JSON"""
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Error al parsear mensaje JSON: {e}")

class MensajeActualizacionPrecio(Mensaje):
    """Mensaje para actualizar precios de combustible"""
    
    def __init__(self, combustible: str, precio: float, origen: str = "CENTRAL"):
        super().__init__(TipoMensaje.UPDATE_PRICE)
        self.combustible = combustible
        self.precio = precio
        self.origen = origen
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeActualizacionPrecio(
            combustible=data['combustible'],
            precio=data['precio'],
            origen=data.get('origen', 'CENTRAL')
        )
        msg.id = data.get('id', msg.id)
        msg.timestamp = data.get('timestamp', msg.timestamp)
        return msg

class MensajeTransaccion(Mensaje):
    """Mensaje para registrar transacciones de venta"""
    
    def __init__(self, surtidor_id: str, combustible: str, litros: float, 
                 precio_unitario: float, total: float, distribuidor_id: str = None):
        super().__init__(TipoMensaje.TRANSACTION)
        self.surtidor_id = surtidor_id
        self.combustible = combustible
        self.litros = litros
        self.precio_unitario = precio_unitario
        self.total = total
        self.distribuidor_id = distribuidor_id
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeTransaccion(
            surtidor_id=data['surtidor_id'],
            combustible=data['combustible'],
            litros=data['litros'],
            precio_unitario=data['precio_unitario'],
            total=data['total'],
            distribuidor_id=data.get('distribuidor_id')
        )
        msg.id = data.get('id', msg.id)
        msg.timestamp = data.get('timestamp', msg.timestamp)
        return msg

class MensajeACK(Mensaje):
    """Mensaje de confirmación"""
    
    def __init__(self, mensaje_id: str, status: str = "OK", error_msg: str = None):
        super().__init__(TipoMensaje.ACK)
        self.mensaje_id = mensaje_id
        self.status = status
        self.error_msg = error_msg
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeACK(
            mensaje_id=data['mensaje_id'],
            status=data.get('status', 'OK'),
            error_msg=data.get('error_msg')
        )
        msg.id = data.get('id', msg.id)
        return msg

class MensajeSyncRequest(Mensaje):
    """Mensaje para solicitar sincronización"""
    
    def __init__(self, desde_timestamp: str = None):
        super().__init__(TipoMensaje.SYNC_REQUEST)
        self.desde_timestamp = desde_timestamp
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeSyncRequest(desde_timestamp=data.get('desde_timestamp'))
        msg.id = data.get('id', msg.id)
        return msg

class MensajeSyncResponse(Mensaje):
    """Mensaje con datos de sincronización"""
    
    def __init__(self, transacciones: list, precios: dict):
        super().__init__(TipoMensaje.SYNC_RESPONSE)
        self.transacciones = transacciones
        self.precios = precios
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeSyncResponse(
            transacciones=data.get('transacciones', []),
            precios=data.get('precios', {})
        )
        msg.id = data.get('id', msg.id)
        return msg

class MensajeHeartbeat(Mensaje):
    """Mensaje para verificar conexión"""
    
    def __init__(self, emisor_id: str):
        super().__init__(TipoMensaje.HEARTBEAT)
        self.emisor_id = emisor_id
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeHeartbeat(emisor_id=data['emisor_id'])
        msg.id = data.get('id', msg.id)
        return msg

class MensajeError(Mensaje):
    """Mensaje de error"""
    
    def __init__(self, error_code: str, error_msg: str):
        super().__init__(TipoMensaje.ERROR)
        self.error_code = error_code
        self.error_msg = error_msg
    
    @staticmethod
    def from_dict(data: dict):
        """Crea mensaje desde diccionario"""
        msg = MensajeError(
            error_code=data['error_code'],
            error_msg=data['error_msg']
        )
        msg.id = data.get('id', msg.id)
        return msg

def crear_mensaje(tipo: str, **kwargs):
    """Factory para crear mensajes según el tipo"""
    tipo_msg = TipoMensaje(tipo)
    
    if tipo_msg == TipoMensaje.UPDATE_PRICE:
        return MensajeActualizacionPrecio(**kwargs)
    elif tipo_msg == TipoMensaje.TRANSACTION:
        return MensajeTransaccion(**kwargs)
    elif tipo_msg == TipoMensaje.ACK:
        return MensajeACK(**kwargs)
    elif tipo_msg == TipoMensaje.SYNC_REQUEST:
        return MensajeSyncRequest(**kwargs)
    elif tipo_msg == TipoMensaje.SYNC_RESPONSE:
        return MensajeSyncResponse(**kwargs)
    elif tipo_msg == TipoMensaje.HEARTBEAT:
        return MensajeHeartbeat(**kwargs)
    elif tipo_msg == TipoMensaje.ERROR:
        return MensajeError(**kwargs)
    else:
        raise ValueError(f"Tipo de mensaje desconocido: {tipo}")

def parsear_mensaje(json_str: str):
    """Parsea un mensaje JSON y retorna el objeto correspondiente"""
    data = Mensaje.from_json(json_str)
    tipo = data.get('tipo')
    
    if tipo == TipoMensaje.UPDATE_PRICE.value:
        return MensajeActualizacionPrecio.from_dict(data)
    elif tipo == TipoMensaje.TRANSACTION.value:
        return MensajeTransaccion.from_dict(data)
    elif tipo == TipoMensaje.ACK.value:
        return MensajeACK.from_dict(data)
    elif tipo == TipoMensaje.SYNC_REQUEST.value:
        return MensajeSyncRequest.from_dict(data)
    elif tipo == TipoMensaje.SYNC_RESPONSE.value:
        return MensajeSyncResponse.from_dict(data)
    elif tipo == TipoMensaje.HEARTBEAT.value:
        return MensajeHeartbeat.from_dict(data)
    elif tipo == TipoMensaje.ERROR.value:
        return MensajeError.from_dict(data)
    else:
        raise ValueError(f"Tipo de mensaje desconocido: {tipo}")
