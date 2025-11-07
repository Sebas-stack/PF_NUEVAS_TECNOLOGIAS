"""
Módulo de registro y validación de usuarios.
Maneja el registro de nuevos usuarios con validaciones completas.
"""
from utils.validadores import validar_registro_usuario, email_existe
from utils.manejo_archivos import guardar_usuario, obtener_usuario_por_email


def registrar_usuario(datos_usuario):
    """
    Registra un nuevo usuario después de validar todos los datos.
    
    Args:
        datos_usuario (dict): Datos del usuario a registrar
        
    Returns:
        dict: Resultado con éxito/error y mensaje
    """
    # Validar datos
    errores = validar_registro_usuario(datos_usuario)
    
    if errores:
        return {
            'exito': False,
            'mensaje': 'Datos inválidos',
            'errores': errores
        }
    
    # Verificar si el email ya existe
    if email_existe(datos_usuario['email'], 'data/usuarios.csv'):
        return {
            'exito': False,
            'mensaje': 'El email ya está registrado',
            'errores': ['El email ya está registrado en el sistema']
        }
    
    # Guardar usuario
    try:
        usuario_id = guardar_usuario(datos_usuario)
        return {
            'exito': True,
            'mensaje': 'Usuario registrado exitosamente',
            'usuario_id': usuario_id
        }
    except Exception as e:
        return {
            'exito': False,
            'mensaje': 'Error al guardar usuario',
            'errores': [f'Error interno: {str(e)}']
        }


def autenticar_usuario(email, password):
    """
    Autentica un usuario con email y contraseña.
    
    Args:
        email (str): Email del usuario
        password (str): Contraseña del usuario
        
    Returns:
        dict: Resultado de autenticación con datos del usuario
    """
    usuario = obtener_usuario_por_email(email)
    
    if usuario is None:
        return {
            'exito': False,
            'mensaje': 'Usuario no encontrado'
        }
    
    if usuario['password'] != password:  # En producción usar hash
        return {
            'exito': False,
            'mensaje': 'Contraseña incorrecta'
        }
    
    return {
        'exito': True,
        'mensaje': 'Autenticación exitosa',
        'usuario': {
            'id': usuario['id'],
            'nombre': usuario['nombre'],
            'email': usuario['email'],
            'edad': usuario['edad'],
            'genero': usuario['genero'],
            'contexto_social': usuario['contexto_social']
        }
    }