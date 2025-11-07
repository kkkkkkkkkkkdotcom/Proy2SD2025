const socket = io();

// Variables para los gráficos
let chartSurtidores, chartDistribuidor, chartCentral, chartVentasSurtidor, chartCombustibles, chartTiempoReal;
let transaccionesData = [];

// Conexión establecida
socket.on('connect', () => {
    document.getElementById('status').innerHTML = '🟢 Conectado';
    document.getElementById('status').className = 'status-indicator connected';
    console.log('Conectado al servidor');
});

// Desconexión
socket.on('disconnect', () => {
    document.getElementById('status').innerHTML = '🔴 Desconectado';
    document.getElementById('status').className = 'status-indicator';
    console.log('Desconectado del servidor');
});

// Actualización de datos en tiempo real
socket.on('update', (data) => {
    console.log('Datos recibidos:', data);
    updateDashboard(data);
});

function updateDashboard(data) {
    // Actualizar surtidores
    document.getElementById('surtidores-activos').textContent = data.surtidores.activos;
    document.getElementById('surtidores-inactivos').textContent = data.surtidores.inactivos;

    // Actualizar distribuidor
    document.getElementById('distribuidor-cola').textContent = data.distribuidor.cola;
    document.getElementById('distribuidor-procesadas').textContent = data.distribuidor.procesadas;

    // Actualizar central
    document.getElementById('central-total').textContent = data.central.total_transacciones;
    document.getElementById('central-ventas').textContent = data.central.ventas_hoy.toLocaleString();

    // Actualizar gráficos
    updateCharts(data);
}

function initCharts() {
    // Configuración común para tema oscuro
    const darkTheme = {
        color: '#00d4ff',
        gridColor: 'rgba(255, 255, 255, 0.1)',
        textColor: '#b0b0b0'
    };

    // Gráfico de Surtidores (Dona)
    const ctxSurtidores = document.getElementById('chartSurtidores').getContext('2d');
    chartSurtidores = new Chart(ctxSurtidores, {
        type: 'doughnut',
        data: {
            labels: ['Activos', 'Inactivos'],
            datasets: [{
                data: [0, 0],
                backgroundColor: ['#00d4ff', '#ff6b6b'],
                borderColor: '#1e1e2e',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            }
        }
    });

    // Gráfico de Distribuidor (Barra)
    const ctxDistribuidor = document.getElementById('chartDistribuidor').getContext('2d');
    chartDistribuidor = new Chart(ctxDistribuidor, {
        type: 'bar',
        data: {
            labels: ['En Cola', 'Procesadas'],
            datasets: [{
                label: 'Transacciones',
                data: [0, 0],
                backgroundColor: ['#ffd93d', '#00d4ff'],
                borderColor: '#1e1e2e',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                },
                x: {
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            }
        }
    });

    // Gráfico de Central (Línea)
    const ctxCentral = document.getElementById('chartCentral').getContext('2d');
    chartCentral = new Chart(ctxCentral, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Ventas ($)',
                data: [],
                borderColor: '#00d4ff',
                backgroundColor: 'rgba(0, 212, 255, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                },
                x: {
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            }
        }
    });

    // Gráfico de Ventas por Surtidor (Barra Horizontal)
    const ctxVentasSurtidor = document.getElementById('chartVentasSurtidor').getContext('2d');
    chartVentasSurtidor = new Chart(ctxVentasSurtidor, {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Ventas Totales ($)',
                data: [],
                backgroundColor: 'rgba(0, 212, 255, 0.8)',
                borderColor: '#00d4ff',
                borderWidth: 2
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    beginAtZero: true,
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                },
                y: {
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            }
        }
    });

    // Gráfico de Combustibles (Polar Area)
    const ctxCombustibles = document.getElementById('chartCombustibles').getContext('2d');
    chartCombustibles = new Chart(ctxCombustibles, {
        type: 'polarArea',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: [
                    'rgba(255, 107, 107, 0.8)',
                    'rgba(0, 212, 255, 0.8)',
                    'rgba(255, 217, 61, 0.8)',
                    'rgba(81, 207, 102, 0.8)',
                    'rgba(156, 136, 255, 0.8)'
                ],
                borderColor: '#1e1e2e',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            },
            scales: {
                r: {
                    ticks: { color: darkTheme.textColor, backdropColor: 'transparent' },
                    grid: { color: darkTheme.gridColor }
                }
            }
        }
    });

    // Gráfico de Tiempo Real (Línea)
    const ctxTiempoReal = document.getElementById('chartTiempoReal').getContext('2d');
    chartTiempoReal = new Chart(ctxTiempoReal, {
        type: 'line',
        data: {
            labels: [],
            datasets: [{
                label: 'Transacciones/min',
                data: [],
                borderColor: '#51cf66',
                backgroundColor: 'rgba(81, 207, 102, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                },
                x: {
                    ticks: { color: darkTheme.textColor },
                    grid: { color: darkTheme.gridColor }
                }
            },
            plugins: {
                legend: {
                    labels: { color: darkTheme.textColor }
                }
            }
        }
    });
}

function updateCharts(data) {
    // Actualizar gráfico de surtidores
    if (chartSurtidores) {
        chartSurtidores.data.datasets[0].data = [data.surtidores.activos, data.surtidores.inactivos];
        chartSurtidores.update();
    }

    // Actualizar gráfico de distribuidor
    if (chartDistribuidor) {
        chartDistribuidor.data.datasets[0].data = [data.distribuidor.cola, data.distribuidor.procesadas];
        chartDistribuidor.update();
    }

    // Actualizar gráfico de central (histórico de ventas)
    if (chartCentral) {
        const now = new Date().toLocaleTimeString();
        chartCentral.data.labels.push(now);
        chartCentral.data.datasets[0].data.push(data.central.ventas_hoy);
        
        // Mantener solo los últimos 10 datos
        if (chartCentral.data.labels.length > 10) {
            chartCentral.data.labels.shift();
            chartCentral.data.datasets[0].data.shift();
        }
        
        chartCentral.update();
    }

    // Cargar datos de ventas por surtidor
    loadVentasPorSurtidor();
    
    // Cargar datos de combustibles
    loadCombustiblesData();
    
    // Actualizar transacciones en tiempo real
    updateTransaccionesTiempoReal();
}

async function loadVentasPorSurtidor() {
    try {
        const response = await fetch('/api/ventas-por-surtidor');
        const data = await response.json();
        
        if (chartVentasSurtidor && data.length > 0) {
            chartVentasSurtidor.data.labels = data.map(d => d.surtidor);
            chartVentasSurtidor.data.datasets[0].data = data.map(d => d.total);
            chartVentasSurtidor.update();
        }
    } catch (error) {
        console.error('Error cargando ventas por surtidor:', error);
    }
}

async function loadCombustiblesData() {
    try {
        const response = await fetch('/api/ventas-por-combustible');
        const data = await response.json();
        
        if (chartCombustibles && data.length > 0) {
            chartCombustibles.data.labels = data.map(d => d.combustible);
            chartCombustibles.data.datasets[0].data = data.map(d => d.total);
            chartCombustibles.update();
        }
    } catch (error) {
        console.error('Error cargando datos de combustibles:', error);
    }
}

function updateTransaccionesTiempoReal() {
    const now = new Date().toLocaleTimeString();
    const randomCount = Math.floor(Math.random() * 10) + 1;
    
    if (chartTiempoReal) {
        chartTiempoReal.data.labels.push(now);
        chartTiempoReal.data.datasets[0].data.push(randomCount);
        
        if (chartTiempoReal.data.labels.length > 15) {
            chartTiempoReal.data.labels.shift();
            chartTiempoReal.data.datasets[0].data.shift();
        }
        
        chartTiempoReal.update();
    }
}

// Cargar transacciones
async function loadTransacciones() {
    const response = await fetch('/api/surtidores');
    const data = await response.json();
    
    const tbody = document.getElementById('transacciones-body');
    tbody.innerHTML = '';
    
    data.slice(0, 10).forEach(row => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${row[0]}</td>
            <td>${new Date(row[1]).toLocaleString()}</td>
            <td>${row[2]}</td>
            <td>$${row[3].toLocaleString()}</td>
            <td><span class="badge">${row[4]}</span></td>
        `;
        tbody.appendChild(tr);
    });
}

// Cargar precios
async function loadPrecios() {
    const response = await fetch('/api/precios');
    const precios = await response.json();
    
    const container = document.getElementById('precios-container');
    container.innerHTML = '';
    
    precios.forEach(precio => {
        const div = document.createElement('div');
        div.className = 'precio-item';
        div.innerHTML = `
            <label>${precio.combustible}:</label>
            <input type="number" id="precio-${precio.combustible}" value="${precio.precio_base}" step="1">
            <button onclick="actualizarPrecio('${precio.combustible}')">Actualizar</button>
            <small>Última actualización: ${new Date(precio.ultima_actualizacion).toLocaleString()}</small>
        `;
        container.appendChild(div);
    });
}

async function actualizarPrecio(combustible) {
    const input = document.getElementById(`precio-${combustible}`);
    const nuevoPrecio = parseFloat(input.value);
    
    const motivo = prompt('Motivo de la actualización:', 'Ajuste de mercado');
    if (!motivo) return;
    
    const response = await fetch('/api/precios/actualizar', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            combustible: combustible,
            precio: nuevoPrecio,
            motivo: motivo
        })
    });
    
    const result = await response.json();
    if (result.success) {
        alert(result.mensaje);
        loadPrecios();
    } else {
        alert('Error: ' + result.error);
    }
}

async function loadMargen() {
    const response = await fetch('/api/margen');
    const data = await response.json();
    document.getElementById('margen-actual').textContent = data.margen;
    document.getElementById('margen-input').value = data.margen;
}

async function actualizarMargen() {
    const nuevoMargen = parseFloat(document.getElementById('margen-input').value);
    
    const response = await fetch('/api/margen/actualizar', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ margen: nuevoMargen })
    });
    
    const result = await response.json();
    if (result.success) {
        alert(result.mensaje);
        loadMargen();
    } else {
        alert('Error: ' + result.error);
    }
}

// Inicializar al cargar la página
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    loadTransacciones();
    loadPrecios();
    loadMargen();
    setInterval(loadTransacciones, 5000);
    setInterval(loadPrecios, 10000);
});