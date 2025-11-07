# 🧠 Sistema de Monitoreo Emocional y Mental

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![Flask Version](https://img.shields.io/badge/flask-2.3.3-green)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## 🎯 Descripción del Proyecto

Sistema web integral diseñado para **monitorear el estado emocional y mental de jóvenes en contextos vulnerables**. Utiliza análisis de datos con Python para identificar patrones de riesgo emocional, generar alertas tempranas y ofrecer recursos de apoyo personalizado.

### ✨ Características Principales

- 📝 **Encuestas Emocionales**: Formularios validados para capturar estado de ánimo y hábitos
- 📊 **Dashboard Interactivo**: Visualizaciones en tiempo real con matplotlib y seaborn
- 🚨 **Detección de Riesgo**: Algoritmos automáticos para identificar patrones preocupantes
- 💡 **Recomendaciones Personalizadas**: Sugerencias basadas en el perfil emocional
- 📈 **Análisis Temporal**: Seguimiento de tendencias y evolución del bienestar
- 🔒 **Almacenamiento Seguro**: Datos guardados en archivos CSV con validaciones completas

## 🏗️ Arquitectura del Sistema

```
proyecto_emocional/
├── backend/                    # Lógica del servidor
│   ├── app.py                 # Aplicación Flask principal
│   ├── registro_usuarios.py   # Gestión de usuarios
│   ├── encuestas.py          # Manejo de encuestas
│   ├── analisis_datos.py     # Análisis y detección de riesgo
│   ├── visualizaciones.py    # Generación de gráficos
│   └── utils/                # Utilidades
│       ├── validadores.py    # Validación de datos
│       └── manejo_archivos.py # Gestión de CSV
├── frontend/                  # Interfaz de usuario
│   ├── templates/            # Plantillas HTML
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── registro.html
│   │   ├── encuesta.html
│   │   ├── dashboard.html
│   │   └── recomendaciones.html
│   └── static/               # Recursos estáticos
│       ├── css/style.css
│       └── js/main.js
├── data/                     # Almacenamiento de datos
│   ├── usuarios.csv
│   ├── encuestas.csv
│   └── resultados.csv
└── docs/                     # Documentación
```

## 🚀 Instalación y Configuración

### Prerrequisitos

- Python 3.10 o superior
- pip (gestor de paquetes de Python)
- Git (opcional, para clonar el repositorio)

### Pasos de Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   git clone <repository-url>
   cd PF
   ```

2. **Crear entorno virtual (recomendado)**
   ```bash
   python -m venv venv
   
   # En Windows
   venv\Scripts\activate
   
   # En macOS/Linux
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación**
   ```bash
   cd backend
   python app.py
   ```

5. **Acceder al sistema**
   - Abrir navegador en: `http://127.0.0.1:5000`
   - El sistema creará automáticamente los archivos CSV necesarios

## 📊 Funcionalidades Detalladas

### 🔐 Sistema de Autenticación
- **Registro**: Validación completa de datos de usuario
- **Login**: Autenticación segura con sesiones
- **Validaciones**: Email único, contraseñas seguras, datos en rangos válidos

### 📝 Encuestas Emocionales
- **7 Indicadores Clave**:
  - Estado de ánimo (1-10)
  - Nivel de estrés (1-10)
  - Motivación (1-10)
  - Autoestima (1-10)
  - Horas de sueño (0-24)
  - Frecuencia de ejercicio
  - Nivel de socialización

### 🔍 Análisis de Datos
- **Limpieza Automática**: Procesamiento de datos con pandas
- **Cálculo de Bienestar**: Algoritmo que combina múltiples factores
- **Tendencias Temporales**: Análisis de evolución en el tiempo
- **Correlaciones**: Identificación de relaciones entre variables

### ⚠️ Detección de Riesgo
- **Tendencias Decrecientes**: Caídas sostenidas en bienestar
- **Niveles Críticos**: Puntuaciones persistentemente bajas
- **Problemas de Sueño**: Patrones de insomnio o hipersomnia
- **Aislamiento Social**: Reducción en interacciones sociales

### 📈 Visualizaciones
- **Estado General**: Distribución y promedios de bienestar
- **Tendencias**: Evolución temporal de indicadores
- **Comparativas**: Análisis por grupos demográficos
- **Alertas**: Visualización de niveles de riesgo

### 💡 Recomendaciones
- **Inmediatas**: Acciones para el día actual
- **Hábitos**: Rutinas saludables a desarrollar
- **Recursos**: Herramientas y enlaces de apoyo
- **Profesional**: Derivación cuando es necesaria

## 🧪 Validaciones Implementadas

### Registro de Usuarios
- ✅ Nombre: mínimo 2 caracteres
- ✅ Email: formato válido y único
- ✅ Edad: entre 10 y 100 años
- ✅ Género: opciones predefinidas
- ✅ Contraseña: mínimo 6 caracteres
- ✅ Contexto social: valores válidos

### Encuestas
- ✅ Escalas 1-10: validación de rango
- ✅ Horas de sueño: entre 0 y 24
- ✅ Frecuencias: valores predefinidos
- ✅ Campos requeridos: no acepta vacíos

## 📁 Estructura de Datos

### usuarios.csv
```csv
id,nombre,email,edad,genero,password,contexto_social,fecha_registro
1,Juan Pérez,juan@email.com,20,masculino,password123,urbano,2024-01-15 10:30:00
```

### encuestas.csv
```csv
usuario_id,fecha,estado_animo,nivel_estres,motivacion,autoestima,horas_sueno,ejercicio_frecuencia,socializacion
1,2024-01-15 14:20:00,7,4,8,6,7.5,frecuentemente,a_veces
```

### resultados.csv
```csv
usuario_id,fecha,tipo_alerta,descripcion,nivel_riesgo
1,2024-01-15 14:25:00,tendencia_decreciente,Caída de 2.5 puntos en bienestar,medio
```

## 🔧 Configuración Avanzada

### Variables de Entorno
```bash
# .env (opcional)
FLASK_ENV=development
SECRET_KEY=tu_clave_secreta_aqui
DATA_PATH=./data
STATIC_PATH=./frontend/static
```

### Personalización de Alertas
En `analisis_datos.py` puedes modificar:
- Umbrales de riesgo
- Ventanas de tiempo para análisis
- Criterios de detección

### Estilos y Tema
En `frontend/static/css/style.css`:
- Colores personalizados
- Responsive design
- Modo oscuro (implementado)

## 🧪 Testing y Validación

### Casos de Prueba Implementados
1. **Registro de usuario válido**
2. **Login exitoso**
3. **Encuesta completa**
4. **Detección de alertas**
5. **Generación de gráficos**
6. **Exportación de datos**

### Comandos de Prueba
```bash
# Ejecutar tests unitarios (futuro)
python -m pytest tests/

# Validar código con flake8
flake8 backend/

# Verificar cobertura
coverage run -m pytest && coverage report
```

## 🔍 Troubleshooting

### Problemas Comunes

1. **Error de importación**
   ```bash
   ModuleNotFoundError: No module named 'flask'
   ```
   **Solución**: Instalar dependencias con `pip install -r requirements.txt`

2. **Puerto ocupado**
   ```bash
   OSError: [Errno 48] Address already in use
   ```
   **Solución**: Cambiar puerto en `app.py` o cerrar proceso existente

3. **Archivos CSV corruptos**
   **Solución**: Eliminar archivos en `/data/` y reiniciar aplicación

4. **Gráficos no se generan**
   **Solución**: Verificar instalación de matplotlib y seaborn

## 📝 Uso del Sistema

### Para Usuarios
1. Registrarse con datos válidos
2. Completar encuesta inicial
3. Revisar dashboard con visualizaciones
4. Seguir recomendaciones personalizadas
5. Completar encuestas periódicamente

### Para Administradores
1. Monitorear archivo `resultados.csv` para alertas críticas
2. Revisar estadísticas generales en dashboard
3. Analizar tendencias temporales
4. Exportar datos para análisis externos

## 🚀 Próximas Funcionalidades

- [ ] Base de datos PostgreSQL/MySQL
- [ ] Notificaciones push
- [ ] Análisis predictivo con ML
- [ ] Chat de apoyo integrado
- [ ] Aplicación móvil
- [ ] API REST completa
- [ ] Tests automatizados
- [ ] Docker containerization

## 🤝 Contribución

1. Fork del proyecto
2. Crear rama para feature (`git checkout -b feature/AmazingFeature`)
3. Commit de cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abrir Pull Request

## 📄 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## 👥 Equipo de Desarrollo

- **Desarrollador Principal**: Sistema de Monitoreo Emocional
- **Tecnologías**: Python, Flask, Pandas, Matplotlib, Seaborn
- **Año**: 2024

## 📞 Soporte y Contacto

- **Documentación**: Ver `/docs/`
- **Issues**: Reportar en GitHub Issues
- **Email**: soporte@monitoreo-emocional.com

---

**⚠️ Nota Importante**: Este sistema es una herramienta de apoyo y no reemplaza la atención médica profesional. En casos de crisis, contactar servicios de emergencia.

---

🧠 **Sistema de Monitoreo Emocional y Mental** - Cuidando el bienestar de los jóvenes