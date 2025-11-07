"""
Módulo de gestión de encuestas.
Maneja la creación, validación y almacenamiento de encuestas emocionales.
"""
from utils.validadores import validar_respuestas_encuesta
from utils.manejo_archivos import guardar_encuesta, obtener_encuestas_usuario
from datetime import datetime


def procesar_encuesta(usuario_id, datos_encuesta):
    """
    Procesa y guarda una nueva encuesta después de validar los datos.
    
    Args:
        usuario_id (int): ID del usuario que completa la encuesta
        datos_encuesta (dict): Respuestas de la encuesta
        
    Returns:
        dict: Resultado con éxito/error y mensaje
    """
    # Validar respuestas
    errores = validar_respuestas_encuesta(datos_encuesta)
    
    if errores:
        return {
            'exito': False,
            'mensaje': 'Respuestas inválidas',
            'errores': errores
        }
    
    # Guardar encuesta
    try:
        guardar_encuesta(usuario_id, datos_encuesta)
        return {
            'exito': True,
            'mensaje': 'Encuesta guardada exitosamente'
        }
    except Exception as e:
        return {
            'exito': False,
            'mensaje': 'Error al guardar encuesta',
            'errores': [f'Error interno: {str(e)}']
        }


def obtener_historial_usuario(usuario_id):
    """
    Obtiene el historial completo de encuestas de un usuario.
    
    Args:
        usuario_id (int): ID del usuario
        
    Returns:
        pandas.DataFrame: DataFrame con todas las encuestas del usuario
    """
    return obtener_encuestas_usuario(usuario_id)


def calcular_puntuacion_bienestar(datos_encuesta):
    """
    Calcula una puntuación general de bienestar basada en las respuestas.
    
    Args:
        datos_encuesta (dict): Respuestas de la encuesta
        
    Returns:
        dict: Puntuación y clasificación del bienestar
    """
    # Calcular puntuación promedio de aspectos positivos
    estado_animo = int(datos_encuesta['estado_animo'])
    motivacion = int(datos_encuesta['motivacion'])
    autoestima = int(datos_encuesta['autoestima'])
    
    # Invertir estrés (a menor estrés, mejor puntuación)
    estres_invertido = 11 - int(datos_encuesta['nivel_estres'])
    
    # Puntuación base (promedio de factores emocionales)
    puntuacion_base = (estado_animo + motivacion + autoestima + estres_invertido) / 4
    
    # Ajustar por hábitos de vida
    horas_sueno = float(datos_encuesta['horas_sueno'])
    
    # Penalizar horas de sueño muy bajas o muy altas
    factor_sueno = 1.0
    if horas_sueno < 6 or horas_sueno > 9:
        factor_sueno = 0.9
    elif horas_sueno < 5 or horas_sueno > 10:
        factor_sueno = 0.8
    
    # Ajustar por frecuencia de ejercicio
    ejercicio_scores = {
        'nunca': 0.8,
        'rara_vez': 0.85,
        'a_veces': 0.95,
        'frecuentemente': 1.05,
        'siempre': 1.1
    }
    factor_ejercicio = ejercicio_scores.get(datos_encuesta['ejercicio_frecuencia'], 1.0)
    
    # Ajustar por socialización
    social_scores = {
        'nunca': 0.85,
        'rara_vez': 0.9,
        'a_veces': 0.95,
        'frecuentemente': 1.05,
        'siempre': 1.1
    }
    factor_social = social_scores.get(datos_encuesta['socializacion'], 1.0)
    
    # Puntuación final
    puntuacion_final = puntuacion_base * factor_sueno * factor_ejercicio * factor_social
    puntuacion_final = min(10, max(1, puntuacion_final))  # Mantener en rango 1-10
    
    # Clasificar nivel de bienestar
    if puntuacion_final >= 8:
        nivel = 'Excelente'
        color = '#4CAF50'
    elif puntuacion_final >= 6.5:
        nivel = 'Bueno'
        color = '#8BC34A'
    elif puntuacion_final >= 5:
        nivel = 'Regular'
        color = '#FFC107'
    elif puntuacion_final >= 3.5:
        nivel = 'Bajo'
        color = '#FF9800'
    else:
        nivel = 'Crítico'
        color = '#F44336'
    
    return {
        'puntuacion': round(puntuacion_final, 2),
        'nivel': nivel,
        'color': color,
        'factores': {
            'emocional': round(puntuacion_base, 2),
            'sueno': factor_sueno,
            'ejercicio': factor_ejercicio,
            'social': factor_social
        }
    }


def generar_preguntas_encuesta():
    """
    Genera las preguntas estándar de la encuesta emocional.
    
    Returns:
        list: Lista de preguntas con sus opciones
    """
    return [
        {
            'id': 'estado_animo',
            'pregunta': '¿Cómo describirías tu estado de ánimo general hoy?',
            'tipo': 'escala',
            'rango': [1, 10],
            'etiquetas': {'1': 'Muy bajo', '10': 'Excelente'}
        },
        {
            'id': 'nivel_estres',
            'pregunta': '¿Cuál es tu nivel de estrés actual?',
            'tipo': 'escala',
            'rango': [1, 10],
            'etiquetas': {'1': 'Sin estrés', '10': 'Muy estresado'}
        },
        {
            'id': 'motivacion',
            'pregunta': '¿Cómo evalúas tu nivel de motivación?',
            'tipo': 'escala',
            'rango': [1, 10],
            'etiquetas': {'1': 'Sin motivación', '10': 'Muy motivado'}
        },
        {
            'id': 'autoestima',
            'pregunta': '¿Cómo te sientes sobre ti mismo/a hoy?',
            'tipo': 'escala',
            'rango': [1, 10],
            'etiquetas': {'1': 'Muy mal', '10': 'Muy bien'}
        },
        {
            'id': 'horas_sueno',
            'pregunta': '¿Cuántas horas dormiste anoche?',
            'tipo': 'numero',
            'rango': [0, 24]
        },
        {
            'id': 'ejercicio_frecuencia',
            'pregunta': '¿Con qué frecuencia haces ejercicio?',
            'tipo': 'seleccion',
            'opciones': ['nunca', 'rara_vez', 'a_veces', 'frecuentemente', 'siempre']
        },
        {
            'id': 'socializacion',
            'pregunta': '¿Con qué frecuencia interactúas socialmente?',
            'tipo': 'seleccion',
            'opciones': ['nunca', 'rara_vez', 'a_veces', 'frecuentemente', 'siempre']
        }
    ]