# Sistema Distribuido de Gestión de Combustibles ⛽

## Descripción del Proyecto

Sistema distribuido de 3 niveles para gestión de venta de combustibles, implementado como parte del curso de Sistemas Distribuidos. El sistema permite la actualización centralizada de precios, registro de transacciones y operación offline con sincronización automática.

## Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────┐
│              NIVEL 3: CASA MATRIZ (CENTRAL)             │
│  - Gestión centralizada de precios base                 │
│  - Consolidación de transacciones                       │
│  - Reportes y estadísticas                              │
│  IP: 192.168.10.100 | Puerto: 5000                      │
└───────────────────┬─────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
┌───────▼────────┐      ┌──────▼─────────┐
│ NIVEL 2:       │      │ NIVEL 2:       │
│ DISTRIBUIDOR   │      │ DISTRIBUIDOR   │
│ CURICÓ         │      │ CHIMBARONGO    │
│ 192.168.20.100 │      │ 192.168.30.100 │
│ Puerto: 9090   │      │ Puerto: 9090   │
└───────┬────────┘      └──────┬─────────┘
        │                      │
    ┌───┴───┬───┬───┐      ┌───┴───┬───┐
    │       │   │   │      │       │   │
┌───▼──┐ ┌──▼─┐ ...     ┌──▼─┐ ┌──▼─┐ ...
│SURT 1│ │S 2 │         │S 1 │ │S 2 │
│  93  │ │ 95 │         │ 97 │ │DIE │
└──────┘ └────┘         └────┘ └────┘
NIVEL 1: SURTIDORES
```

## Características Principales

### ✅ Nivel 1 - Surtidores
- Conexión TCP con distribuidor local
- Recepción de actualizaciones de precio
- Simulación de despacho de combustible
- Validación de estado (no actualiza si está ocupado)
- Interfaz gráfica simple

### ✅ Nivel 2 - Distribuidores
- Servidor TCP para múltiples surtidores
- Cliente TCP para conexión con central
- Aplicación de margen de utilidad configurable
- Base de datos local con SQLite
- Operación offline y sincronización automática
- Cola de transacciones pendientes

### ✅ Nivel 3 - Central (Casa Matriz)
- Servidor TCP para múltiples distribuidores
- Gestión centralizada de precios base
- Consolidación de transacciones
- Sistema de reportes y estadísticas
- Panel de control para múltiples distribuidores

## Protocolo de Comunicación

El sistema utiliza JSON sobre TCP con prefijo de longitud:

```
[4 bytes: longitud del mensaje][mensaje JSON]
```

### Tipos de Mensajes

1. **UPDATE_PRICE**: Actualización de precios
2. **TRANSACTION**: Registro de venta
3. **ACK**: Confirmación de recepción
4. **SYNC_REQUEST**: Solicitud de sincronización
5. **SYNC_RESPONSE**: Respuesta con datos pendientes
6. **HEARTBEAT**: Verificación de conexión

Ver `common/protocolo.py` para detalles completos.

## Requisitos del Sistema

### Software Necesario
- Python 3.8 o superior
- SQLite3
- Tkinter (incluido en Python estándar)

### Dependencias Python
```bash
# No se requieren dependencias externas adicionales
# El proyecto usa solo bibliotecas estándar de Python
```

### Infraestructura
- 3 VMs/Contenedores en Proxmox (o equivalente)
- Conectividad de red entre las VMs
- Sistemas operativos: Ubuntu Server 20.04+ / Debian 11+

## Instalación

### 1. Preparación del Entorno

En cada VM, ejecutar:

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Python y herramientas
sudo apt install python3 python3-pip python3-venv sqlite3 -y

# Verificar instalación
python3 --version
sqlite3 --version
```

### 2. Clonar/Copiar el Proyecto

```bash
# En cada VM, copiar la carpeta correspondiente:
# VM1 (Central): nivel3_central + common
# VM2 (Dist. Curicó): nivel2_distribuidor + common
# VM3 (Surtidor): nivel1_surtidor + common

# Ejemplo para distribuidor:
cd ~
mkdir proyecto_combustibles
cd proyecto_combustibles
# Copiar archivos aquí
```

### 3. Configuración de Red

Editar los archivos `config.json` en cada nivel según las IPs de sus VMs:

**Central** (`nivel3_central/config.json`):
```json
{
  "red": {
    "ip": "0.0.0.0",  // Escucha en todas las interfaces
    "puerto": 5000
  }
}
```

**Distribuidor** (`nivel2_distribuidor/config.json`):
```json
{
  "central": {
    "host": "192.168.10.100",  // IP de la VM Central
    "puerto": 5000
  },
  "red": {
    "puerto_local": 9090
  }
}
```

**Surtidor** (`nivel1_surtidor/config.json`):
```json
{
  "distribuidor": {
    "host": "192.168.20.100",  // IP de la VM Distribuidor
    "puerto": 9090
  }
}
```

### 4. Inicializar Bases de Datos

**En VM Central:**
```bash
cd nivel3_central
sqlite3 central.db < schema.sql
```

**En VM Distribuidor:**
```bash
cd nivel2_distribuidor
sqlite3 distribuidor_curico.db < schema.sql
```

### 5. Verificar Conectividad

Desde cada VM, verificar que pueden alcanzar las demás:

```bash
# Desde Distribuidor a Central
ping 192.168.10.100

# Desde Surtidor a Distribuidor
ping 192.168.20.100
```

## Ejecución del Sistema

### Orden de Inicio

**IMPORTANTE**: Iniciar en este orden:

1. **Primero - Central** (VM1):
```bash
cd nivel3_central
python3 central.py
```

2. **Segundo - Distribuidor(es)** (VM2):
```bash
cd nivel2_distribuidor
python3 distribuidor.py
```

3. **Tercero - Surtidor(es)** (VM3):
```bash
cd nivel1_surtidor
python3 surtidor.py
```

### Con Interfaz Gráfica

Para ejecutar con GUI (requiere display):

```bash
# Central
python3 gui_central.py

# Distribuidor
python3 gui_distribuidor.py

# Surtidor
python3 gui_surtidor.py
```

**Nota**: En entorno sin GUI (servidor headless), usar modo consola o tunelizar X11 con SSH:
```bash
ssh -X usuario@ip_vm
```

## Uso del Sistema

### 1. Actualizar Precios (desde Central)

1. Abrir GUI de Central
2. Ir a panel "Gestión de Precios"
3. Seleccionar combustible
4. Ingresar nuevo precio base
5. Click en "Actualizar Precio"
6. Los distribuidores aplicarán su margen y notificarán a surtidores

### 2. Realizar Transacción (desde Surtidor)

1. Verificar que precio esté actualizado
2. Ingresar cantidad de litros
3. Click en "Iniciar Despacho"
4. El sistema calcula total y registra la venta
5. Transacción se envía al distribuidor y luego a central

### 3. Sincronización Manual (desde Distribuidor)

Si la conexión con central se perdió:

1. Las transacciones se almacenan localmente
2. Click en "Sincronizar Ahora" cuando se restablezca
3. Todas las transacciones pendientes se envían

### 4. Ver Reportes (desde Central)

1. Panel "Reportes"
2. Seleccionar rango de fechas
3. Elegir tipo de reporte:
   - Por distribuidor
   - Por combustible
   - Consolidado general
4. Exportar a CSV si es necesario

## Estructura de Archivos

```
proyecto2_SD/
├── common/                      # Módulos compartidos
│   ├── __init__.py
│   ├── protocolo.py            # Definición de mensajes
│   └── utils.py                # Utilidades comunes
│
├── nivel1_surtidor/            # Nivel 1: Surtidores
│   ├── config.json
│   ├── surtidor.py             # Lógica del surtidor
│   └── gui_surtidor.py         # Interfaz gráfica
│
├── nivel2_distribuidor/        # Nivel 2: Distribuidores
│   ├── config.json
│   ├── schema.sql              # Esquema de BD
│   ├── database.py             # Operaciones de BD
│   ├── distribuidor.py         # Servidor/cliente
│   └── gui_distribuidor.py     # Interfaz gráfica
│
├── nivel3_central/             # Nivel 3: Central
│   ├── config.json
│   ├── schema.sql
│   ├── database.py
│   ├── central.py              # Servidor central
│   └── gui_central.py          # Interfaz gráfica
│
├── docs/                       # Documentación
│   └── informe_tecnico.pdf
│
└── README.md                   # Este archivo
```

## Troubleshooting

### Problema: No se conecta al servidor

**Solución**:
```bash
# Verificar que el servidor está corriendo
netstat -tuln | grep PUERTO

# Verificar firewall
sudo ufw status
sudo ufw allow PUERTO/tcp

# Verificar conectividad
telnet IP_SERVIDOR PUERTO
```

### Problema: Error de base de datos

**Solución**:
```bash
# Recrear base de datos
rm database.db
sqlite3 database.db < schema.sql
```

### Problema: GUI no se muestra

**Solución**:
```bash
# Verificar que Tkinter está instalado
python3 -m tkinter

# En SSH, usar X11 forwarding
ssh -X usuario@ip
export DISPLAY=:0
```

### Problema: Transacciones no se sincronizan

**Solución**:
1. Verificar campo `sincronizado` en BD
2. Ver logs en `log_sincronizacion`
3. Forzar sincronización manual
4. Revisar conectividad con central

## Autores

- [Tu Nombre]
- [Compañero si aplica]

## Licencia

Proyecto académico - 2025