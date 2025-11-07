"""
Módulo para manejo de archivos CSV.
Lectura, escritura y gestión de datos en formato CSV.
"""
import pandas as pd
import os
from datetime import datetime


def crear_archivo_usuarios_si_no_existe():
    """Crea el archivo usuarios.csv si no existe con las columnas necesarias."""
    archivo = '../data/usuarios.csv'
    
    if not os.path.exists(archivo):
        os.makedirs('../data', exist_ok=True)
        df = pd.DataFrame(columns=[
            'id', 'nombre', 'email', 'edad', 'genero', 'password', 
            'contexto_social', 'fecha_registro'
        ])
        df.to_csv(archivo, index=False)
    return archivo


def crear_archivo_encuestas_si_no_existe():
    """Crea el archivo encuestas.csv si no existe con las columnas necesarias."""
    archivo = '../data/encuestas.csv'
    
    if not os.path.exists(archivo):
        os.makedirs('../data', exist_ok=True)
        df = pd.DataFrame(columns=[
            'usuario_id', 'fecha', 'estado_animo', 'nivel_estres', 'motivacion',
            'autoestima', 'horas_sueno', 'ejercicio_frecuencia', 'socializacion'
        ])
        df.to_csv(archivo, index=False)
    return archivo


def crear_archivo_resultados_si_no_existe():
    """Crea el archivo resultados.csv si no existe con las columnas necesarias."""
    archivo = '../data/resultados.csv'
    
    if not os.path.exists(archivo):
        os.makedirs('../data', exist_ok=True)
        df = pd.DataFrame(columns=[
            'usuario_id', 'fecha', 'tipo_alerta', 'descripcion', 'nivel_riesgo'
        ])
        df.to_csv(archivo, index=False)
    return archivo


def guardar_usuario(datos_usuario):
    """Guarda un nuevo usuario en el archivo CSV."""
    archivo = crear_archivo_usuarios_si_no_existe()
    
    # Generar ID único
    try:
        df_existente = pd.read_csv(archivo)
        nuevo_id = df_existente['id'].max() + 1 if not df_existente.empty else 1
    except (pd.errors.EmptyDataError, KeyError):
        nuevo_id = 1
    
    # Preparar datos
    nuevo_usuario = {
        'id': nuevo_id,
        'nombre': datos_usuario['nombre'],
        'email': datos_usuario['email'],
        'edad': int(datos_usuario['edad']),
        'genero': datos_usuario['genero'],
        'password': datos_usuario['password'],  # En producción, esto debería estar hasheado
        'contexto_social': datos_usuario['contexto_social'],
        'fecha_registro': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }
    
    # Agregar al CSV
    df_nuevo = pd.DataFrame([nuevo_usuario])
    df_nuevo.to_csv(archivo, mode='a', header=False, index=False)
    
    return nuevo_id


def guardar_encuesta(usuario_id, datos_encuesta):
    """Guarda los resultados de una encuesta en el archivo CSV."""
    archivo = crear_archivo_encuestas_si_no_existe()
    
    nueva_encuesta = {
        'usuario_id': usuario_id,
        'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'estado_animo': int(datos_encuesta['estado_animo']),
        'nivel_estres': int(datos_encuesta['nivel_estres']),
        'motivacion': int(datos_encuesta['motivacion']),
        'autoestima': int(datos_encuesta['autoestima']),
        'horas_sueno': float(datos_encuesta['horas_sueno']),
        'ejercicio_frecuencia': datos_encuesta['ejercicio_frecuencia'],
        'socializacion': datos_encuesta['socializacion']
    }
    
    df_nuevo = pd.DataFrame([nueva_encuesta])
    df_nuevo.to_csv(archivo, mode='a', header=False, index=False)


def guardar_alerta(usuario_id, tipo_alerta, descripcion, nivel_riesgo):
    """Guarda una alerta generada en el archivo resultados.csv."""
    archivo = crear_archivo_resultados_si_no_existe()
    
    nueva_alerta = {
        'usuario_id': usuario_id,
        'fecha': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'tipo_alerta': tipo_alerta,
        'descripcion': descripcion,
        'nivel_riesgo': nivel_riesgo
    }
    
    df_nuevo = pd.DataFrame([nueva_alerta])
    df_nuevo.to_csv(archivo, mode='a', header=False, index=False)


def leer_usuarios():
    """Lee todos los usuarios del archivo CSV."""
    archivo = crear_archivo_usuarios_si_no_existe()
    try:
        return pd.read_csv(archivo)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def leer_encuestas():
    """Lee todas las encuestas del archivo CSV."""
    archivo = crear_archivo_encuestas_si_no_existe()
    try:
        return pd.read_csv(archivo)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def obtener_usuario_por_email(email):
    """Obtiene un usuario específico por su email."""
    df_usuarios = leer_usuarios()
    if df_usuarios.empty:
        return None
    
    usuario = df_usuarios[df_usuarios['email'] == email]
    if usuario.empty:
        return None
        
    # Convertir pandas Series a diccionario con tipos Python nativos
    usuario_dict = usuario.iloc[0].to_dict()
    
    # Limpiar tipos numpy para evitar problemas de serialización
    usuario_limpio = {}
    for key, value in usuario_dict.items():
        if pd.isna(value):
            usuario_limpio[key] = None
        elif hasattr(value, 'item'):  # numpy types
            usuario_limpio[key] = value.item()
        else:
            usuario_limpio[key] = value
            
    return usuario_limpio


def obtener_encuestas_usuario(usuario_id):
    """Obtiene todas las encuestas de un usuario específico."""
    df_encuestas = leer_encuestas()
    if df_encuestas.empty:
        return pd.DataFrame()
    
    return df_encuestas[df_encuestas['usuario_id'] == usuario_id]