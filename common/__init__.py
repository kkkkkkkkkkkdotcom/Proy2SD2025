"""
Common Package - Módulos compartidos del sistema
"""

from .protocolo import (
    TipoMensaje, 
    TipoCombustible,
    Mensaje,
    MensajeActualizacionPrecio,
    MensajeTransaccion,
    MensajeACK,
    MensajeSyncRequest,
    MensajeSyncResponse,
    MensajeHeartbeat,
    MensajeError,
    crear_mensaje,
    parsear_mensaje
)

from .utils import (
    configurar_logger,
    formatear_precio,
    formatear_litros,
    formatear_timestamp,
    validar_combustible,
    validar_precio,
    validar_litros,
    enviar_mensaje,
    recibir_mensaje,
    verificar_conexion,
    calcular_total,
    aplicar_margen,
    EstadoConexion,
    EstadoSurtidor,
    generar_id_surtidor,
    generar_id_distribuidor,
    obtener_ruta_db,
    obtener_ruta_config
)

__all__ = [
    'TipoMensaje',
    'TipoCombustible',
    'Mensaje',
    'MensajeActualizacionPrecio',
    'MensajeTransaccion',
    'MensajeACK',
    'MensajeSyncRequest',
    'MensajeSyncResponse',
    'MensajeHeartbeat',
    'MensajeError',
    'crear_mensaje',
    'parsear_mensaje',
    'configurar_logger',
    'formatear_precio',
    'formatear_litros',
    'formatear_timestamp',
    'validar_combustible',
    'validar_precio',
    'validar_litros',
    'enviar_mensaje',
    'recibir_mensaje',
    'verificar_conexion',
    'calcular_total',
    'aplicar_margen',
    'EstadoConexion',
    'EstadoSurtidor',
    'generar_id_surtidor',
    'generar_id_distribuidor',
    'obtener_ruta_db',
    'obtener_ruta_config'
]
