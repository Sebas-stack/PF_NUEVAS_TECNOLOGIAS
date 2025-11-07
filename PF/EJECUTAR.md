# 🚀 Guía de Ejecución - Sistema de Monitoreo Emocional

## ⚡ Inicio Rápido

### 1. Preparar el Entorno
```bash
# Navegar al directorio del proyecto
cd PF

# Instalar dependencias
pip install -r requirements.txt
```

### 2. Inicializar el Sistema
```bash
# Ejecutar script de inicialización (crea datos de ejemplo)
python inicializar.py
```

### 3. Ejecutar la Aplicación
```bash
# Iniciar servidor Flask
cd backend
python app.py
```

### 4. Acceder al Sistema
- **URL**: http://127.0.0.1:5000
- **Credenciales de prueba**:
  - Email: `maria.gonzalez@email.com`
  - Contraseña: `demo123`

## 📋 Funcionalidades para Demostrar

### 1. Sistema de Registro y Login ✅
- Registrar nuevo usuario con validaciones
- Iniciar sesión con credenciales válidas
- Verificar validaciones de datos

### 2. Encuestas Emocionales ✅
- Completar encuesta con 7 indicadores
- Validaciones en tiempo real
- Cálculo automático de bienestar

### 3. Dashboard y Visualizaciones ✅
- Estado emocional general del sistema
- Tendencias temporales de indicadores
- Análisis comparativo por grupos
- Estadísticas en tiempo real

### 4. Detección de Riesgo y Alertas ✅
- Alertas automáticas generadas
- Niveles de riesgo clasificados
- Diferentes tipos de patrones detectados

### 5. Recomendaciones Personalizadas ✅
- Sugerencias basadas en alertas
- Recursos de apoyo categorizados
- Plan de acción personal

## 🧪 Usuarios de Prueba Incluidos

| Usuario | Email | Perfil | Características |
|---------|-------|---------|-----------------|
| María González | maria.gonzalez@email.com | Bienestar Bueno | Sin alertas, tendencias positivas |
| Carlos Ruiz | carlos.ruiz@email.com | Tendencia Decreciente | Alerta por caída en bienestar |
| Ana Patricia | ana.patricia@email.com | Problemas de Sueño | Alerta por insomnio |
| Luis Fernando | luis.fernando@email.com | Aislamiento Social | Alerta por baja socialización |

**Contraseña para todos**: `demo123`

## 🎯 Flujo de Demostración Sugerido

### 1. Mostrar Registro (2 minutos)
- Crear nuevo usuario con validaciones
- Mostrar errores de validación
- Registro exitoso

### 2. Dashboard y Estadísticas (3 minutos)
- Login con usuario de prueba
- Mostrar estadísticas generales
- Explicar gráficos y visualizaciones

### 3. Completar Nueva Encuesta (3 minutos)
- Formulario interactivo
- Validaciones en tiempo real
- Cálculo de bienestar automático

### 4. Alertas y Detección de Riesgo (2 minutos)
- Mostrar alertas automáticas
- Explicar algoritmos de detección
- Niveles de riesgo

### 5. Recomendaciones Personalizadas (2 minutos)
- Sugerencias basadas en perfil
- Recursos de apoyo
- Plan de acción

## 📊 Datos Técnicos para Presentar

### Arquitectura
- **Backend**: Python + Flask
- **Frontend**: HTML5 + CSS3 + JavaScript
- **Datos**: pandas + CSV
- **Visualizaciones**: matplotlib + seaborn

### Características Técnicas
- ✅ 8 módulos modulares y documentados
- ✅ 15+ validaciones de entrada implementadas
- ✅ 7 tipos de alertas de riesgo diferentes
- ✅ 4 categorías de gráficos profesionales
- ✅ Sistema responsive (móvil, tablet, desktop)
- ✅ Código siguiendo PEP 8 y buenas prácticas

### Algoritmos Implementados
- **Cálculo de Bienestar**: Combina 4 factores emocionales + 3 ajustes por hábitos
- **Detección de Tendencias**: Análisis de últimas 3-5 encuestas
- **Clasificación de Riesgo**: 3 niveles (crítico, alto, medio)
- **Recomendaciones**: Basadas en tipo y nivel de alertas

## 🔧 Resolución de Problemas

### Error: "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### Error: "Port already in use"
- Cambiar puerto en `backend/app.py` línea final
- O cerrar proceso existente

### Error: Gráficos no se generan
```bash
# Verificar matplotlib
pip install matplotlib seaborn
```

### Error: Archivos CSV no se crean
```bash
# Ejecutar inicializador
python inicializar.py
```

## 📁 Estructura de Archivos Generados

Después de ejecutar el sistema:
```
data/
├── usuarios.csv        # Usuarios registrados
├── encuestas.csv      # Respuestas de encuestas
└── resultados.csv     # Alertas generadas

frontend/static/graficos/
├── estado_general_*.png
├── tendencias_*.png
├── comparativo_*.png
└── alertas_*.png
```

## 🎤 Puntos Clave para Presentación

### 1. Problema que Resuelve
- Monitoreo emocional de jóvenes vulnerables
- Detección temprana de riesgo
- Recomendaciones automáticas

### 2. Innovación Técnica
- Algoritmos de análisis emocional
- Detección automática de patrones
- Visualizaciones interactivas
- Sistema integral web

### 3. Impacto Social
- Herramienta de apoyo psicológico
- Prevención de crisis emocionales
- Recursos personalizados

### 4. Calidad Técnica
- Código modular y documentado
- Validaciones robustas
- Interfaz profesional
- Listo para producción

## 📞 Soporte Durante Demo

Si algo falla durante la demostración:

1. **Reiniciar aplicación**:
   ```bash
   Ctrl+C (detener)
   python app.py (reiniciar)
   ```

2. **Regenerar datos**:
   ```bash
   python inicializar.py
   ```

3. **Mostrar código fuente**: Explicar implementación técnica

4. **Backup plan**: Mostrar documentación y screenshots

---

## ✅ Lista de Verificación Pre-Demo

- [ ] Dependencias instaladas
- [ ] Datos de ejemplo creados
- [ ] Servidor Flask funcionando
- [ ] Navegador web abierto
- [ ] Credenciales de prueba listas
- [ ] Documentación disponible

**🎯 Tiempo estimado de demo**: 12-15 minutos  
**👥 Audiencia**: Técnica y no técnica  
**🏆 Objetivo**: Mostrar funcionalidad completa y calidad técnica