/**
 * Archivo JavaScript principal para el sistema de monitoreo emocional
 * Funciones globales y utilidades
 */

// Configuración global
const APP_CONFIG = {
    apiUrl: '/api',
    refreshInterval: 300000, // 5 minutos
    notificationTimeout: 5000,
    version: '1.0.0'
};

// Inicialización cuando el DOM está listo
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Inicializa la aplicación
 */
function initializeApp() {
    console.log('🚀 Inicializando sistema de monitoreo emocional v' + APP_CONFIG.version);
    
    // Configurar service worker para notificaciones (futuro)
    if ('serviceWorker' in navigator) {
        console.log('Service Worker disponible');
    }
    
    // Verificar soporte de notificaciones
    if ('Notification' in window) {
        console.log('Notificaciones del navegador disponibles');
    }
    
    // Aplicar tema personalizado si existe
    applyUserTheme();
    
    // Configurar auto-guardado para formularios
    setupAutoSave();
    
    // Configurar interceptors para AJAX
    setupAjaxInterceptors();
    
    console.log('✅ Aplicación inicializada correctamente');
}

/**
 * Aplica tema personalizado del usuario
 */
function applyUserTheme() {
    const savedTheme = localStorage.getItem('userTheme');
    if (savedTheme) {
        document.body.className = savedTheme;
    }
}

/**
 * Configura auto-guardado para formularios
 */
function setupAutoSave() {
    const forms = document.querySelectorAll('form[data-autosave]');
    forms.forEach(form => {
        form.addEventListener('input', debounce(function() {
            saveFormData(form);
        }, 1000));
    });
}

/**
 * Guarda datos del formulario en localStorage
 */
function saveFormData(form) {
    const formData = new FormData(form);
    const data = {};
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    
    const formId = form.id || form.getAttribute('data-form-id');
    if (formId) {
        localStorage.setItem(`form_${formId}`, JSON.stringify(data));
        showNotification('Progreso guardado automáticamente', 'info', 2000);
    }
}

/**
 * Restaura datos del formulario desde localStorage
 */
function restoreFormData(formId) {
    const savedData = localStorage.getItem(`form_${formId}`);
    if (savedData) {
        const data = JSON.parse(savedData);
        for (let [key, value] of Object.entries(data)) {
            const input = document.querySelector(`[name="${key}"]`);
            if (input) {
                if (input.type === 'radio' || input.type === 'checkbox') {
                    const specificInput = document.querySelector(`[name="${key}"][value="${value}"]`);
                    if (specificInput) specificInput.checked = true;
                } else {
                    input.value = value;
                }
            }
        }
        showNotification('Datos restaurados', 'success', 2000);
    }
}

/**
 * Limpia datos guardados del formulario
 */
function clearFormData(formId) {
    localStorage.removeItem(`form_${formId}`);
}

/**
 * Configura interceptors para llamadas AJAX
 */
function setupAjaxInterceptors() {
    // Interceptor para fetch API
    const originalFetch = window.fetch;
    window.fetch = function(...args) {
        return originalFetch.apply(this, args)
            .then(response => {
                if (!response.ok) {
                    handleApiError(response);
                }
                return response;
            })
            .catch(error => {
                handleNetworkError(error);
                throw error;
            });
    };
}

/**
 * Maneja errores de API
 */
function handleApiError(response) {
    console.error('Error de API:', response.status, response.statusText);
    
    switch (response.status) {
        case 401:
            showNotification('Sesión expirada. Redirigiendo al login...', 'error');
            setTimeout(() => {
                window.location.href = '/login';
            }, 2000);
            break;
        case 403:
            showNotification('No tienes permisos para esta acción', 'error');
            break;
        case 500:
            showNotification('Error interno del servidor. Intenta más tarde.', 'error');
            break;
        default:
            showNotification('Error inesperado. Código: ' + response.status, 'error');
    }
}

/**
 * Maneja errores de red
 */
function handleNetworkError(error) {
    console.error('Error de red:', error);
    showNotification('Error de conexión. Verifica tu internet.', 'error');
}

/**
 * Muestra notificación toast
 */
function showNotification(message, type = 'info', duration = APP_CONFIG.notificationTimeout) {
    const notification = document.createElement('div');
    notification.className = `flash-message flash-${type}`;
    notification.textContent = message;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 10000;
        min-width: 250px;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
        cursor: pointer;
    `;
    
    // Cerrar al hacer clic
    notification.addEventListener('click', () => {
        removeNotification(notification);
    });
    
    document.body.appendChild(notification);
    
    // Auto-remover después del tiempo especificado
    setTimeout(() => {
        removeNotification(notification);
    }, duration);
    
    return notification;
}

/**
 * Remueve notificación con animación
 */
function removeNotification(notification) {
    if (notification && notification.parentNode) {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 300);
    }
}

/**
 * Función debounce para limitar ejecución
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Función throttle para limitar ejecución
 */
function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Valida formulario completo
 */
function validateForm(form) {
    const errors = [];
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            errors.push(`El campo ${field.name || field.id} es requerido`);
        }
        
        // Validaciones específicas por tipo
        if (field.type === 'email' && field.value) {
            if (!isValidEmail(field.value)) {
                errors.push('Formato de email inválido');
            }
        }
        
        if (field.type === 'number' && field.value) {
            const value = parseFloat(field.value);
            const min = parseFloat(field.min);
            const max = parseFloat(field.max);
            
            if (!isNaN(min) && value < min) {
                errors.push(`${field.name || field.id} debe ser mayor o igual a ${min}`);
            }
            
            if (!isNaN(max) && value > max) {
                errors.push(`${field.name || field.id} debe ser menor o igual a ${max}`);
            }
        }
    });
    
    return errors;
}

/**
 * Valida formato de email
 */
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Formatea fecha para mostrar
 */
function formatDate(date, options = {}) {
    const defaultOptions = {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    };
    
    const formatOptions = { ...defaultOptions, ...options };
    return new Date(date).toLocaleDateString('es-ES', formatOptions);
}

/**
 * Convierte texto a formato amigable
 */
function humanizeText(text) {
    return text
        .replace(/_/g, ' ')
        .replace(/\b\w/g, l => l.toUpperCase());
}

/**
 * Genera ID único
 */
function generateUniqueId(prefix = 'id') {
    return `${prefix}_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
}

/**
 * Copia texto al portapapeles
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showNotification('Copiado al portapapeles', 'success', 2000);
        return true;
    } catch (err) {
        console.error('Error al copiar:', err);
        showNotification('Error al copiar al portapapeles', 'error');
        return false;
    }
}

/**
 * Detecta modo oscuro del sistema
 */
function detectDarkMode() {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
}

/**
 * Aplica modo oscuro
 */
function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDark = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDark);
    showNotification(`Modo ${isDark ? 'oscuro' : 'claro'} activado`, 'info', 2000);
}

/**
 * Inicializa modo oscuro si está guardado
 */
function initializeDarkMode() {
    const savedDarkMode = localStorage.getItem('darkMode');
    if (savedDarkMode === 'true' || (savedDarkMode === null && detectDarkMode())) {
        document.body.classList.add('dark-mode');
    }
}

/**
 * Obtiene estadísticas del usuario
 */
async function getUserStats() {
    try {
        const response = await fetch(`${APP_CONFIG.apiUrl}/estadisticas`);
        if (response.ok) {
            return await response.json();
        }
        throw new Error('Error al obtener estadísticas');
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

/**
 * Obtiene alertas del usuario
 */
async function getUserAlerts() {
    try {
        const response = await fetch(`${APP_CONFIG.apiUrl}/alertas`);
        if (response.ok) {
            return await response.json();
        }
        throw new Error('Error al obtener alertas');
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

/**
 * Obtiene historial del usuario
 */
async function getUserHistory() {
    try {
        const response = await fetch(`${APP_CONFIG.apiUrl}/historial`);
        if (response.ok) {
            return await response.json();
        }
        throw new Error('Error al obtener historial');
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

/**
 * Manejo de errores global
 */
window.addEventListener('error', function(event) {
    console.error('Error global:', event.error);
    showNotification('Ocurrió un error inesperado', 'error');
});

/**
 * Manejo de promesas rechazadas
 */
window.addEventListener('unhandledrejection', function(event) {
    console.error('Promesa rechazada:', event.reason);
    showNotification('Error en operación asíncrona', 'error');
});

// Animaciones CSS adicionales
const animationStyles = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOutRight {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
    
    .pulse {
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% {
            transform: scale(1);
        }
        50% {
            transform: scale(1.05);
        }
        100% {
            transform: scale(1);
        }
    }
`;

// Agregar estilos de animación al documento
const styleSheet = document.createElement('style');
styleSheet.textContent = animationStyles;
document.head.appendChild(styleSheet);

// Inicializar modo oscuro
initializeDarkMode();

// Exportar funciones globales
window.EmotionalMonitoring = {
    showNotification,
    validateForm,
    formatDate,
    humanizeText,
    copyToClipboard,
    toggleDarkMode,
    getUserStats,
    getUserAlerts,
    getUserHistory,
    saveFormData,
    restoreFormData,
    clearFormData
};

console.log('📱 JavaScript principal cargado correctamente');