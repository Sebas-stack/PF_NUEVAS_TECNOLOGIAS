"""
Aplicación principal Flask para el sistema de monitoreo emocional.
Servidor web que maneja rutas, autenticación y dashboard.
"""
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import os
import sys
import pandas as pd

# Agregar el directorio backend al path para importar módulos
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from registro_usuarios import registrar_usuario, autenticar_usuario
from encuestas import procesar_encuesta, obtener_historial_usuario, calcular_puntuacion_bienestar, generar_preguntas_encuesta
from analisis_datos import detectar_patrones_riesgo, calcular_estadisticas_generales
from visualizaciones import generar_reporte_completo
import json


def limpiar_datos_para_json(obj):
    """Convierte objetos complejos a tipos serializables por JSON."""
    import numpy as np
    
    if obj is None:
        return None
    elif isinstance(obj, dict):
        return {key: limpiar_datos_para_json(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [limpiar_datos_para_json(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    elif hasattr(obj, 'isoformat'):  # datetime objects
        return obj.isoformat()
    elif hasattr(obj, 'item'):  # otros numpy types
        try:
            return obj.item()
        except (AttributeError, ValueError):
            return str(obj)
    elif hasattr(obj, 'tolist'):  # numpy arrays
        try:
            return obj.tolist()
        except (AttributeError, ValueError):
            return str(obj)
    elif pd.isna(obj):  # pandas NaN
        return None
    else:
        try:
            # Verificar si ya es serializable
            json.dumps(obj)
            return obj
        except (TypeError, ValueError):
            # Si no es serializable, convertir a string
            return str(obj)

app = Flask(__name__, 
            template_folder='../frontend/templates',
            static_folder='../frontend/static')
app.secret_key = 'clave_secreta_para_sesiones_2024'


@app.route('/')
def index():
    """Página principal."""
    if 'usuario_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Maneja el inicio de sesión."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        resultado = autenticar_usuario(email, password)
        
        if resultado['exito']:
            # Limpiar datos antes de guardar en sesión
            usuario_data = limpiar_datos_para_json(resultado['usuario'])
            session['usuario_id'] = usuario_data['id']
            session['usuario_nombre'] = usuario_data['nombre']
            session['usuario_email'] = usuario_data['email']
            flash('Inicio de sesión exitoso', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(resultado['mensaje'], 'error')
    
    return render_template('login.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    """Maneja el registro de nuevos usuarios."""
    if request.method == 'POST':
        datos_usuario = {
            'nombre': request.form.get('nombre', '').strip(),
            'email': request.form.get('email', '').strip(),
            'edad': request.form.get('edad', ''),
            'genero': request.form.get('genero', ''),
            'password': request.form.get('password', ''),
            'contexto_social': request.form.get('contexto_social', '')
        }
        
        resultado = registrar_usuario(datos_usuario)
        
        if resultado['exito']:
            flash('Registro exitoso. Puedes iniciar sesión ahora.', 'success')
            return redirect(url_for('login'))
        else:
            for error in resultado.get('errores', []):
                flash(error, 'error')
    
    return render_template('registro.html')


@app.route('/encuesta', methods=['GET', 'POST'])
def encuesta():
    """Maneja las encuestas emocionales."""
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        datos_encuesta = {
            'estado_animo': request.form.get('estado_animo'),
            'nivel_estres': request.form.get('nivel_estres'),
            'motivacion': request.form.get('motivacion'),
            'autoestima': request.form.get('autoestima'),
            'horas_sueno': request.form.get('horas_sueno'),
            'ejercicio_frecuencia': request.form.get('ejercicio_frecuencia'),
            'socializacion': request.form.get('socializacion')
        }
        
        resultado = procesar_encuesta(session['usuario_id'], datos_encuesta)
        
        if resultado['exito']:
            # Calcular puntuación de bienestar
            puntuacion = calcular_puntuacion_bienestar(datos_encuesta)
            
            # Detectar patrones de riesgo para este usuario
            alertas = detectar_patrones_riesgo(session['usuario_id'])
            
            flash('Encuesta completada exitosamente', 'success')
            # Limpiar datos antes de guardar en sesión
            session['ultima_puntuacion'] = limpiar_datos_para_json(puntuacion)
            session['alertas_nuevas'] = limpiar_datos_para_json(len(alertas))
            
            return redirect(url_for('dashboard'))
        else:
            for error in resultado.get('errores', []):
                flash(error, 'error')
    
    preguntas = generar_preguntas_encuesta()
    return render_template('encuesta.html', preguntas=preguntas)


@app.route('/dashboard')
def dashboard():
    """Dashboard principal con visualizaciones."""
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    try:
        # Obtener estadísticas generales
        stats = calcular_estadisticas_generales()
        
        # Obtener historial del usuario
        historial = obtener_historial_usuario(session['usuario_id'])
        
        # Calcular puntuación promedio del usuario si no hay última puntuación
        puntuacion_actual = session.get('ultima_puntuacion')
        if puntuacion_actual is None and len(historial) > 0:
            # Obtener datos limpios para calcular puntuación correcta
            from analisis_datos import limpiar_datos
            df_limpio = limpiar_datos()
            user_data = df_limpio[df_limpio['usuario_id'] == session['usuario_id']]
            if len(user_data) > 0:
                puntuacion_actual = user_data['puntuacion_bienestar'].iloc[-1]
        
        # Detectar alertas recientes
        alertas = detectar_patrones_riesgo(session['usuario_id'])
        
        # Generar gráficos
        graficos = generar_reporte_completo()
        
        # Preparar datos para el template (limpiar TODOS los datos para JSON)
        datos_dashboard = {
            'usuario_nombre': session.get('usuario_nombre', 'Usuario'),
            'estadisticas': stats if stats else {},
            'num_encuestas_usuario': len(historial),
            'alertas_usuario': alertas if alertas else [],
            'graficos': graficos,
            'ultima_puntuacion': puntuacion_actual,
            'alertas_nuevas': session.get('alertas_nuevas', 0)
        }
        
        # Limpiar TODOS los datos para que sean JSON serializables
        datos_dashboard = limpiar_datos_para_json(datos_dashboard)
        
        # Limpiar alertas de sesión
        session.pop('alertas_nuevas', None)
        
        return render_template('dashboard.html', **datos_dashboard)
        
    except Exception as e:
        flash(f'Error al cargar dashboard: {str(e)}', 'error')
        return render_template('dashboard.html', 
                            usuario_nombre=session.get('usuario_nombre', 'Usuario'),
                            error=True)


@app.route('/api/estadisticas')
def api_estadisticas():
    """API endpoint para obtener estadísticas en formato JSON."""
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    
    try:
        stats = calcular_estadisticas_generales()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/alertas')
def api_alertas():
    """API endpoint para obtener alertas del usuario."""
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    
    try:
        alertas = detectar_patrones_riesgo(session['usuario_id'])
        return jsonify(alertas)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/historial')
def api_historial():
    """API endpoint para obtener historial del usuario."""
    if 'usuario_id' not in session:
        return jsonify({'error': 'No autorizado'}), 401
    
    try:
        historial = obtener_historial_usuario(session['usuario_id'])
        return jsonify(historial.to_dict('records'))
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/recomendaciones')
def recomendaciones():
    """Página de recomendaciones personalizadas."""
    if 'usuario_id' not in session:
        return redirect(url_for('login'))
    
    # Obtener alertas para generar recomendaciones
    alertas = detectar_patrones_riesgo(session['usuario_id'])
    
    # Generar recomendaciones basadas en alertas
    recomendaciones_personalizadas = generar_recomendaciones(alertas)
    
    # Limpiar todos los datos para JSON
    datos_limpios = limpiar_datos_para_json({
        'recomendaciones': recomendaciones_personalizadas,
        'alertas': alertas
    })
    
    return render_template('recomendaciones.html', **datos_limpios)


@app.route('/logout')
def logout():
    """Cierra la sesión del usuario."""
    session.clear()
    flash('Sesión cerrada exitosamente', 'info')
    return redirect(url_for('login'))


def generar_recomendaciones(alertas):
    """
    Genera recomendaciones personalizadas basadas en alertas.
    
    Args:
        alertas (list): Lista de alertas del usuario
        
    Returns:
        dict: Recomendaciones categorizadas
    """
    recomendaciones = {
        'inmediatas': [],
        'habitos': [],
        'recursos': [],
        'profesional': []
    }
    
    # Recomendaciones basadas en tipo de alerta
    for alerta in alertas:
        tipo = alerta.get('tipo', '')
        nivel = alerta.get('nivel_riesgo', '')
        
        if tipo == 'tendencia_decreciente':
            recomendaciones['inmediatas'].append(
                'Considera hablar con alguien de confianza sobre cómo te sientes'
            )
            recomendaciones['habitos'].append(
                'Establece una rutina diaria con actividades que disfrutes'
            )
        
        elif tipo == 'nivel_critico':
            recomendaciones['profesional'].append(
                'Considera contactar a un profesional de salud mental'
            )
            recomendaciones['inmediatas'].append(
                'Busca apoyo inmediato: líneas de ayuda disponibles 24/7'
            )
        
        elif tipo == 'insomnio':
            recomendaciones['habitos'].append(
                'Establece una rutina de sueño: acuéstate y levántate a la misma hora'
            )
            recomendaciones['habitos'].append(
                'Evita pantallas 1 hora antes de dormir'
            )
        
        elif tipo == 'aislamiento_social':
            recomendaciones['inmediatas'].append(
                'Contacta a un amigo o familiar hoy'
            )
            recomendaciones['habitos'].append(
                'Únete a grupos o actividades comunitarias'
            )
    
    # Recomendaciones generales si no hay alertas específicas
    if not alertas:
        recomendaciones['habitos'] = [
            'Mantén una rutina de ejercicio regular',
            'Practica técnicas de relajación como meditación',
            'Cultiva relaciones sociales positivas',
            'Establece metas pequeñas y alcanzables'
        ]
    
    # Recursos siempre disponibles
    recomendaciones['recursos'] = [
        'Aplicaciones de meditación: Headspace, Calm',
        'Ejercicios de respiración profunda',
        'Línea Nacional de Prevención del Suicidio: 988',
        'Grupos de apoyo en línea y presenciales'
    ]
    
    return recomendaciones


@app.errorhandler(404)
def page_not_found(e):
    """Maneja errores 404."""
    return render_template('404.html'), 404


@app.errorhandler(500)
def internal_server_error(e):
    """Maneja errores 500."""
    return render_template('500.html'), 500


if __name__ == '__main__':
    # Crear directorios necesarios
    os.makedirs('data', exist_ok=True)
    os.makedirs('frontend/static/graficos', exist_ok=True)
    
    # Inicializar archivos CSV
    from utils.manejo_archivos import (crear_archivo_usuarios_si_no_existe, 
                                      crear_archivo_encuestas_si_no_existe,
                                      crear_archivo_resultados_si_no_existe)
    
    crear_archivo_usuarios_si_no_existe()
    crear_archivo_encuestas_si_no_existe()
    crear_archivo_resultados_si_no_existe()
    
    # Ejecutar aplicación
    print("🚀 Iniciando sistema de monitoreo emocional...")
    print("📊 Dashboard disponible en: http://127.0.0.1:5000")
    
    app.run(debug=True, host='127.0.0.1', port=5000)