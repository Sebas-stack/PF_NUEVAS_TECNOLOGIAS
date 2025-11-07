"""
Módulo de validación de datos de entrada.
Valida formatos, rangos y tipos de datos para usuarios y encuestas.
"""
import re
import os
import pandas as pd


def validar_email(email):
    """Valida formato de correo electrónico."""
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(patron, email) is not None


def validar_edad(edad):
    """Valida que la edad sea numérica y esté en rango válido."""
    try:
        edad_int = int(edad)
        return 10 <= edad_int <= 100
    except (ValueError, TypeError):
        return False


def validar_genero(genero):
    """Valida que el género esté en las opciones permitidas."""
    generos_validos = ['masculino', 'femenino', 'otro', 'prefiero_no_decir']
    return genero.lower() in generos_validos


def validar_contexto_social(contexto):
    """Valida que el contexto social esté en las opciones permitidas."""
    contextos_validos = ['urbano', 'rural', 'suburbano', 'vulnerable', 'estable']
    return contexto.lower() in contextos_validos


def validar_puntuacion_1_10(valor):
    """Valida que el valor esté en rango 1-10."""
    try:
        valor_int = int(valor)
        return 1 <= valor_int <= 10
    except (ValueError, TypeError):
        return False


def validar_frecuencia(frecuencia):
    """Valida frecuencias de hábitos."""
    frecuencias_validas = ['nunca', 'rara_vez', 'a_veces', 'frecuentemente', 'siempre']
    return frecuencia.lower() in frecuencias_validas


def validar_horas_sueno(horas):
    """Valida horas de sueño."""
    try:
        horas_float = float(horas)
        return 0 <= horas_float <= 24
    except (ValueError, TypeError):
        return False


def email_existe(email, archivo_csv):
    """Verifica si el email ya existe en el archivo CSV."""
    if not os.path.exists(archivo_csv):
        return False
    
    try:
        df = pd.read_csv(archivo_csv)
        return email in df['email'].values
    except (pd.errors.EmptyDataError, KeyError):
        return False


def validar_registro_usuario(datos):
    """Valida todos los datos de registro de usuario."""
    errores = []
    
    if not datos.get('nombre') or len(datos['nombre'].strip()) < 2:
        errores.append("El nombre debe tener al menos 2 caracteres")
    
    if not validar_email(datos.get('email', '')):
        errores.append("Formato de email inválido")
    
    if not validar_edad(datos.get('edad')):
        errores.append("La edad debe ser un número entre 10 y 100")
    
    if not validar_genero(datos.get('genero', '')):
        errores.append("Género no válido. Opciones: masculino, femenino, otro, prefiero_no_decir")
    
    if not datos.get('password') or len(datos['password']) < 6:
        errores.append("La contraseña debe tener al menos 6 caracteres")
    
    if not validar_contexto_social(datos.get('contexto_social', '')):
        errores.append("Contexto social no válido. Opciones: urbano, rural, suburbano, vulnerable, estable")
    
    return errores


def validar_respuestas_encuesta(datos):
    """Valida las respuestas de la encuesta emocional."""
    errores = []
    
    campos_1_10 = ['estado_animo', 'nivel_estres', 'motivacion', 'autoestima']
    for campo in campos_1_10:
        if not validar_puntuacion_1_10(datos.get(campo)):
            errores.append(f"{campo.replace('_', ' ').title()} debe ser un número entre 1 y 10")
    
    if not validar_horas_sueno(datos.get('horas_sueno')):
        errores.append("Las horas de sueño deben ser un número entre 0 y 24")
    
    campos_frecuencia = ['ejercicio_frecuencia', 'socializacion']
    for campo in campos_frecuencia:
        if not validar_frecuencia(datos.get(campo, '')):
            errores.append(f"{campo.replace('_', ' ').title()} debe ser: nunca, rara_vez, a_veces, frecuentemente, siempre")
    
    return errores