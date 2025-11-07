"""
Módulo de análisis de datos y detección de riesgo emocional.
Procesa datos de encuestas para identificar patrones y generar alertas.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from utils.manejo_archivos import leer_encuestas, leer_usuarios, guardar_alerta


def limpiar_datos():
    """
    Limpia y prepara los datos para análisis.
    
    Returns:
        pandas.DataFrame: DataFrame limpio con datos combinados
    """
    df_encuestas = leer_encuestas()
    df_usuarios = leer_usuarios()
    
    if df_encuestas.empty or df_usuarios.empty:
        return pd.DataFrame()
    
    # Convertir fechas
    df_encuestas['fecha'] = pd.to_datetime(df_encuestas['fecha'])
    
    # Combinar con datos de usuarios
    df_completo = df_encuestas.merge(
        df_usuarios[['id', 'nombre', 'edad', 'genero', 'contexto_social']], 
        left_on='usuario_id', 
        right_on='id',
        how='left'
    )
    
    # Calcular puntuación de bienestar
    df_completo['puntuacion_bienestar'] = df_completo.apply(
        lambda row: calcular_puntuacion_bienestar_fila(row), axis=1
    )
    
    return df_completo


def calcular_puntuacion_bienestar_fila(fila):
    """Calcula puntuación de bienestar para una fila del DataFrame."""
    estado_animo = fila['estado_animo']
    motivacion = fila['motivacion']
    autoestima = fila['autoestima']
    estres_invertido = 11 - fila['nivel_estres']
    
    puntuacion_base = (estado_animo + motivacion + autoestima + estres_invertido) / 4
    
    # Ajustes por hábitos
    factor_sueno = 1.0
    if fila['horas_sueno'] < 6 or fila['horas_sueno'] > 9:
        factor_sueno = 0.9
    
    ejercicio_scores = {'nunca': 0.8, 'rara_vez': 0.85, 'a_veces': 0.95, 'frecuentemente': 1.05, 'siempre': 1.1}
    factor_ejercicio = ejercicio_scores.get(fila['ejercicio_frecuencia'], 1.0)
    
    social_scores = {'nunca': 0.85, 'rara_vez': 0.9, 'a_veces': 0.95, 'frecuentemente': 1.05, 'siempre': 1.1}
    factor_social = social_scores.get(fila['socializacion'], 1.0)
    
    puntuacion_final = puntuacion_base * factor_sueno * factor_ejercicio * factor_social
    return min(10, max(1, puntuacion_final))


def detectar_patrones_riesgo(usuario_id=None):
    """
    Detecta patrones de riesgo emocional en los datos.
    
    Args:
        usuario_id (int, optional): ID específico de usuario, None para todos
        
    Returns:
        list: Lista de alertas generadas
    """
    df = limpiar_datos()
    if df.empty:
        return []
    
    alertas = []
    
    # Filtrar por usuario si se especifica
    if usuario_id:
        df = df[df['usuario_id'] == usuario_id]
        if df.empty:
            return []
    
    # Detectar tendencias decrecientes
    alertas.extend(detectar_tendencia_decreciente(df))
    
    # Detectar niveles críticos sostenidos
    alertas.extend(detectar_niveles_criticos(df))
    
    # Detectar problemas de sueño
    alertas.extend(detectar_problemas_sueno(df))
    
    # Detectar aislamiento social
    alertas.extend(detectar_aislamiento_social(df))
    
    # Guardar alertas en CSV
    for alerta in alertas:
        guardar_alerta(
            alerta['usuario_id'],
            alerta['tipo'],
            alerta['descripcion'],
            alerta['nivel_riesgo']
        )
    
    return alertas


def detectar_tendencia_decreciente(df):
    """Detecta tendencias decrecientes en el bienestar."""
    alertas = []
    
    for usuario_id in df['usuario_id'].unique():
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) < 3:
            continue
        
        # Analizar últimas 3 encuestas
        ultimas_3 = datos_usuario.tail(3)
        puntuaciones = ultimas_3['puntuacion_bienestar'].values
        
        # Verificar tendencia decreciente
        if len(puntuaciones) >= 3:
            if puntuaciones[0] > puntuaciones[1] > puntuaciones[2]:
                diferencia = puntuaciones[0] - puntuaciones[2]
                if diferencia > 2:  # Caída significativa
                    alertas.append({
                        'usuario_id': usuario_id,
                        'tipo': 'tendencia_decreciente',
                        'descripcion': f'Tendencia decreciente detectada: caída de {diferencia:.1f} puntos',
                        'nivel_riesgo': 'alto' if diferencia > 3 else 'medio'
                    })
    
    return alertas


def detectar_niveles_criticos(df):
    """Detecta niveles críticos sostenidos de bienestar."""
    alertas = []
    
    for usuario_id in df['usuario_id'].unique():
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) < 2:
            continue
        
        # Verificar puntuaciones recientes
        ultimas = datos_usuario.tail(5)  # Últimas 5 encuestas
        
        # Contar encuestas con puntuación baja
        encuestas_bajas = sum(ultimas['puntuacion_bienestar'] < 4)
        
        if encuestas_bajas >= 3:
            promedio = ultimas['puntuacion_bienestar'].mean()
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'nivel_critico',
                'descripcion': f'Nivel crítico sostenido: {encuestas_bajas} de 5 encuestas con puntuación baja (promedio: {promedio:.1f})',
                'nivel_riesgo': 'critico'
            })
        elif encuestas_bajas >= 2:
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'nivel_bajo',
                'descripcion': f'Múltiples encuestas con puntuación baja: {encuestas_bajas} de 5',
                'nivel_riesgo': 'medio'
            })
    
    return alertas


def detectar_problemas_sueno(df):
    """Detecta patrones problemáticos de sueño."""
    alertas = []
    
    for usuario_id in df['usuario_id'].unique():
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) < 3:
            continue
        
        ultimas = datos_usuario.tail(7)  # Última semana
        horas_sueno = ultimas['horas_sueno']
        
        # Detectar patrones problemáticos
        muy_poco_sueno = sum(horas_sueno < 5)
        mucho_sueno = sum(horas_sueno > 10)
        
        if muy_poco_sueno >= 3:
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'insomnio',
                'descripcion': f'Patrón de poco sueño: {muy_poco_sueno} días con menos de 5 horas',
                'nivel_riesgo': 'alto'
            })
        
        if mucho_sueno >= 4:
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'hipersomnia',
                'descripcion': f'Patrón de mucho sueño: {mucho_sueno} días con más de 10 horas',
                'nivel_riesgo': 'medio'
            })
    
    return alertas


def detectar_aislamiento_social(df):
    """Detecta patrones de aislamiento social."""
    alertas = []
    
    for usuario_id in df['usuario_id'].unique():
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) < 3:
            continue
        
        ultimas = datos_usuario.tail(5)
        socializacion_baja = sum(ultimas['socializacion'].isin(['nunca', 'rara_vez']))
        
        if socializacion_baja >= 4:
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'aislamiento_social',
                'descripcion': f'Patrón de aislamiento: {socializacion_baja} de 5 encuestas con baja socialización',
                'nivel_riesgo': 'alto'
            })
        elif socializacion_baja >= 3:
            alertas.append({
                'usuario_id': usuario_id,
                'tipo': 'reduccion_social',
                'descripcion': f'Reducción en actividad social: {socializacion_baja} de 5 encuestas',
                'nivel_riesgo': 'medio'
            })
    
    return alertas


def calcular_estadisticas_generales():
    """
    Calcula estadísticas generales del sistema.
    
    Returns:
        dict: Diccionario con estadísticas generales
    """
    df = limpiar_datos()
    if df.empty:
        return {}
    
    return {
        'total_usuarios': df['usuario_id'].nunique(),
        'total_encuestas': len(df),
        'promedio_bienestar': df['puntuacion_bienestar'].mean(),
        'usuarios_riesgo_alto': len(df[df['puntuacion_bienestar'] < 4]['usuario_id'].unique()),
        'usuarios_riesgo_medio': len(df[(df['puntuacion_bienestar'] >= 4) & (df['puntuacion_bienestar'] < 6)]['usuario_id'].unique()),
        'usuarios_bienestar_bueno': len(df[df['puntuacion_bienestar'] >= 6]['usuario_id'].unique()),
        'promedio_estado_animo': df['estado_animo'].mean(),
        'promedio_estres': df['nivel_estres'].mean(),
        'promedio_horas_sueno': df['horas_sueno'].mean()
    }


def obtener_tendencias_temporales():
    """
    Obtiene tendencias temporales de los indicadores.
    
    Returns:
        pandas.DataFrame: DataFrame con tendencias por fecha
    """
    df = limpiar_datos()
    if df.empty:
        return pd.DataFrame()
    
    # Agrupar por fecha
    tendencias = df.groupby(df['fecha'].dt.date).agg({
        'puntuacion_bienestar': 'mean',
        'estado_animo': 'mean',
        'nivel_estres': 'mean',
        'motivacion': 'mean',
        'autoestima': 'mean',
        'horas_sueno': 'mean',
        'usuario_id': 'count'
    }).rename(columns={'usuario_id': 'num_encuestas'})
    
    return tendencias.reset_index()