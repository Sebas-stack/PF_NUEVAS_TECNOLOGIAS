# 🔧 DICCIONARIO TÉCNICO - EXPLICACIÓN DE FUNCIONES CLAVE

## 🎯 FUNCIONES PRINCIPALES POR ARCHIVO

---

## 📁 backend/app.py - SERVIDOR PRINCIPAL

### `limpiar_datos_para_json(obj)`
```python
def limpiar_datos_para_json(obj):
    if isinstance(obj, dict):
        return {k: limpiar_datos_para_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [limpiar_datos_para_json(item) for item in obj]
    elif isinstance(obj, (np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.float64, np.float32)):
        return float(obj)
    elif pd.isna(obj):
        return None
    return obj
```
**¿Qué hace?** Convierte tipos de datos numpy/pandas a tipos nativos de Python
**¿Por qué?** Flask no puede serializar automáticamente estos tipos a JSON
**¿Cómo funciona?** Recursivamente recorre objetos complejos y convierte tipos problemáticos
**Ejemplo de uso:** `session['estadisticas'] = limpiar_datos_para_json(stats)`

### `@app.route('/dashboard')`
```python
@app.route('/dashboard')
def dashboard():
    if 'usuario_id' not in session:
        return redirect('/login')
    
    # Generar gráficos actualizados
    graficos = generar_reporte_completo()
    
    # Obtener estadísticas limpias
    estadisticas_raw = obtener_estadisticas_generales()
    estadisticas = limpiar_datos_para_json(estadisticas_raw)
    
    return render_template('dashboard.html', 
                         graficos=graficos, 
                         estadisticas=estadisticas)
```
**¿Qué hace?** Renderiza el panel principal de la aplicación
**¿Por qué?** Centraliza toda la lógica de visualización de datos
**¿Cómo funciona?** Verifica autenticación → genera gráficos → obtiene stats → limpia datos → renderiza template
**Flujo:** Usuario logueado → datos actualizados → visualización

### `@app.route('/encuesta', methods=['GET', 'POST'])`
```python
@app.route('/encuesta', methods=['GET', 'POST'])
def encuesta():
    if request.method == 'POST':
        # Validar todos los campos
        errores = []
        if not validar_puntuacion_1_10(request.form.get('estado_animo')):
            errores.append('Estado de ánimo debe estar entre 1 y 10')
        
        if errores:
            return render_template('encuesta.html', errores=errores)
        
        # Procesar encuesta válida
        resultado = procesar_nueva_encuesta(datos_encuesta)
        return redirect('/dashboard')
```
**¿Qué hace?** Maneja la captura y validación de encuestas emocionales
**¿Por qué?** Garantiza que solo datos válidos ingresen al sistema
**¿Cómo funciona?** GET muestra formulario → POST valida → procesa si es válido → redirige

---

## 📁 backend/analisis_datos.py - ALGORITMOS DE ANÁLISIS

### `calcular_puntuacion_bienestar_fila(fila)`
```python
def calcular_puntuacion_bienestar_fila(fila):
    # Variables base
    estado_animo = fila['estado_animo']
    motivacion = fila['motivacion']
    autoestima = fila['autoestima']
    estres_invertido = 11 - fila['nivel_estres']
    
    # Puntuación base (promedio ponderado)
    puntuacion_base = (estado_animo + motivacion + autoestima + estres_invertido) / 4
    
    # Factores de ajuste por hábitos
    ejercicio_scores = {'nunca': 0.8, 'rara_vez': 0.9, 'algunas_veces': 1.0, 'frecuentemente': 1.1, 'diariamente': 1.2}
    social_scores = {'nunca': 0.7, 'rara_vez': 0.85, 'algunas_veces': 1.0, 'frecuentemente': 1.1, 'diariamente': 1.15}
    
    factor_sueno = 1.0 if 6 <= fila['horas_sueno'] <= 9 else 0.9
    factor_ejercicio = ejercicio_scores.get(fila['ejercicio_frecuencia'], 1.0)
    factor_social = social_scores.get(fila['socializacion'], 1.0)
    
    # Puntuación final ajustada
    puntuacion_final = puntuacion_base * factor_sueno * factor_ejercicio * factor_social
    return puntuacion_final
```
**¿Qué hace?** Calcula una puntuación integral de bienestar (1-10)
**¿Por qué?** Combina múltiples factores emocionales y de hábitos en una métrica única
**¿Cómo funciona?** Base emocional (4 factores) + ajustes por hábitos de vida
**Innovación:** No solo promedio simple, sino pesos diferenciados por comportamientos

### `detectar_niveles_criticos(df)`
```python
def detectar_niveles_criticos(df):
    alertas = []
    usuarios_activos = obtener_usuarios_con_encuestas_recientes(df)
    
    for usuario_id in usuarios_activos:
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) >= 5:
            # Tomar las últimas 5 encuestas
            ultimas = datos_usuario.tail(5)
            encuestas_bajas = sum(ultimas['puntuacion_bienestar'] < 4)
            
            if encuestas_bajas >= 3:
                promedio = ultimas['puntuacion_bienestar'].mean()
                alertas.append({
                    'usuario_id': usuario_id,
                    'tipo': 'nivel_critico_sostenido',
                    'descripcion': f'3 o más encuestas críticas en las últimas 5 (promedio: {promedio:.1f})',
                    'severidad': 'alta',
                    'fecha': datetime.now().strftime('%Y-%m-%d')
                })
    
    return alertas
```
**¿Qué hace?** Detecta usuarios con estados emocionales críticos persistentes
**¿Por qué?** Previene que días aislados malos generen falsas alarmas
**¿Cómo funciona?** Analiza ventana de 5 encuestas → cuenta las críticas (< 4) → alerta si ≥ 3
**Inteligencia:** Pattern recognition en lugar de evaluación puntual

### `detectar_tendencia_decreciente(df)`
```python
def detectar_tendencia_decreciente(df):
    alertas = []
    usuarios_activos = obtener_usuarios_con_encuestas_recientes(df)
    
    for usuario_id in usuarios_activos:
        datos_usuario = df[df['usuario_id'] == usuario_id].sort_values('fecha')
        
        if len(datos_usuario) >= 3:
            puntuaciones = datos_usuario['puntuacion_bienestar'].tolist()
            primera = puntuaciones[0]
            ultima = puntuaciones[-1]
            diferencia = primera - ultima
            
            if diferencia > 2 and ultima < 5:
                alertas.append({
                    'usuario_id': usuario_id,
                    'tipo': 'tendencia_decreciente',
                    'descripcion': f'Caída de {diferencia:.1f} puntos (de {primera:.1f} a {ultima:.1f})',
                    'severidad': 'media',
                    'fecha': datetime.now().strftime('%Y-%m-%d')
                })
    
    return alertas
```
**¿Qué hace?** Identifica caídas significativas en el bienestar emocional
**¿Por qué?** Detecta deterioro temprano antes de que se vuelva crítico
**¿Cómo funciona?** Compara primera vs última encuesta → calcula diferencia → alerta si caída > 2 puntos
**Prevención:** Early warning system para intervención oportuna

### `limpiar_datos()`
```python
def limpiar_datos():
    # Cargar datos
    df_usuarios = pd.read_csv('../data/usuarios.csv')
    df_encuestas = pd.read_csv('../data/encuestas.csv')
    
    # Merge para combinar información
    df_completo = df_encuestas.merge(df_usuarios[['id', 'nombre', 'edad', 'genero', 'contexto_social']], 
                                   left_on='usuario_id', right_on='id', how='left')
    
    # Convertir fecha
    df_completo['fecha'] = pd.to_datetime(df_completo['fecha'])
    
    # Calcular puntuación de bienestar para cada fila
    df_completo['puntuacion_bienestar'] = df_completo.apply(
        lambda row: calcular_puntuacion_bienestar_fila(row), axis=1
    )
    
    return df_completo
```
**¿Qué hace?** Combina y prepara datos de múltiples fuentes para análisis
**¿Por qué?** Centraliza la lógica de transformación de datos
**¿Cómo funciona?** Carga CSVs → merge por ID → convierte tipos → calcula métricas
**Importancia:** Base limpia para todos los análisis posteriores

---

## 📁 backend/visualizaciones.py - GENERACIÓN DE GRÁFICOS

### `crear_grafico_estado_general()`
```python
def crear_grafico_estado_general():
    df = limpiar_datos()
    
    # Crear subplots 2x2
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    
    # 1. Distribución de puntuaciones de bienestar
    ax1.hist(df['puntuacion_bienestar'], bins=20, color='skyblue', alpha=0.7, edgecolor='black')
    ax1.set_title('Distribución de Puntuaciones de Bienestar', fontsize=14, fontweight='bold')
    ax1.set_xlabel('Puntuación de Bienestar')
    ax1.set_ylabel('Frecuencia')
    ax1.grid(True, alpha=0.3)
    
    # 2. Promedio por factor emocional
    factores = ['estado_animo', 'motivacion', 'autoestima']
    nombres_factores = ['Estado de Ánimo', 'Motivación', 'Autoestima']
    promedios = [df[factor].mean() for factor in factores]
    colores = ['#FF6B6B', '#4ECDC4', '#45B7D1']
    
    bars = ax2.bar(nombres_factores, promedios, color=colores, alpha=0.8)
    ax2.set_title('Promedio de Factores Emocionales', fontsize=14, fontweight='bold')
    ax2.set_ylabel('Puntuación Promedio')
    ax2.set_ylim(0, 10)
    
    # Añadir valores en las barras
    for bar, promedio in zip(bars, promedios):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                f'{promedio:.1f}', ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('../frontend/static/img/estado_general.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    return 'estado_general.png'
```
**¿Qué hace?** Genera visualización comprensiva del estado emocional general
**¿Por qué?** Ofrece vista panorámica de la salud emocional poblacional
**¿Cómo funciona?** 4 subgráficos → histograma + barras + distribución + correlación
**Técnica:** matplotlib subplots con configuración profesional

### `crear_grafico_tendencias_temporales()`
```python
def crear_grafico_tendencias_temporales():
    df = limpiar_datos()
    
    # Agrupar por fecha para tendencias
    df_tendencias = df.groupby('fecha').agg({
        'puntuacion_bienestar': 'mean',
        'estado_animo': 'mean',
        'motivacion': 'mean',
        'autoestima': 'mean',
        'nivel_estres': 'mean'
    }).reset_index()
    
    # Crear el gráfico
    plt.figure(figsize=(12, 8))
    
    # Líneas de tendencia
    plt.plot(df_tendencias['fecha'], df_tendencias['puntuacion_bienestar'], 
             marker='o', linewidth=3, markersize=8, label='Bienestar General', color='#2E86AB')
    plt.plot(df_tendencias['fecha'], df_tendencias['estado_animo'], 
             marker='s', linewidth=2, markersize=6, label='Estado de Ánimo', color='#A23B72')
    plt.plot(df_tendencias['fecha'], df_tendencias['motivacion'], 
             marker='^', linewidth=2, markersize=6, label='Motivación', color='#F18F01')
    
    plt.title('Evolución Temporal del Bienestar Emocional', fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Fecha', fontsize=12)
    plt.ylabel('Puntuación Promedio', fontsize=12)
    plt.legend(loc='best', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    
    plt.tight_layout()
    plt.savefig('../frontend/static/img/tendencias_temporales.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    return 'tendencias_temporales.png'
```
**¿Qué hace?** Visualiza la evolución temporal de factores emocionales
**¿Por qué?** Permite identificar patrones y tendencias en el tiempo
**¿Cómo funciona?** Agrupa por fecha → calcula promedios → múltiples líneas de tendencia
**Insight:** Time series analysis para detección de patrones temporales

### `generar_reporte_completo()`
```python
def generar_reporte_completo():
    """Genera todos los gráficos del sistema y retorna sus nombres"""
    graficos = {}
    
    try:
        # Generar cada tipo de gráfico
        graficos['estado_general'] = crear_grafico_estado_general()
        graficos['tendencias'] = crear_grafico_tendencias_temporales()
        graficos['comparativo'] = crear_grafico_comparativo_grupos()
        graficos['alertas'] = crear_grafico_alertas_riesgo()
        
        print(f"✅ Gráficos generados exitosamente: {list(graficos.keys())}")
        return graficos
        
    except Exception as e:
        print(f"❌ Error generando gráficos: {e}")
        return {
            'estado_general': 'error.png',
            'tendencias': 'error.png',
            'comparativo': 'error.png',
            'alertas': 'error.png'
        }
```
**¿Qué hace?** Coordina la generación de todos los gráficos del sistema
**¿Por qué?** Centraliza la creación de visualizaciones con manejo de errores
**¿Cómo funciona?** Ejecuta secuencialmente todas las funciones de gráficos → maneja excepciones
**Robustez:** Error handling para evitar crashes del dashboard

---

## 📁 backend/utils/validadores.py - VALIDACIÓN DE DATOS

### `validar_puntuacion_1_10(valor)`
```python
def validar_puntuacion_1_10(valor):
    """Valida que el valor esté en el rango 1-10"""
    try:
        puntuacion = int(valor)
        return 1 <= puntuacion <= 10
    except (ValueError, TypeError):
        return False
```
**¿Qué hace?** Verifica que las puntuaciones estén en rango válido
**¿Por qué?** Previene datos inconsistentes que podrían sesgar análisis
**¿Cómo funciona?** Convierte a int → verifica rango → maneja excepciones
**Importancia:** Data quality assurance

### `validar_email(email)`
```python
def validar_email(email):
    """Valida el formato de un correo electrónico"""
    if not email:
        return False
    
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(patron, email) is not None
```
**¿Qué hace?** Verifica formato válido de email usando regex
**¿Por qué?** Garantiza identificadores únicos válidos para usuarios
**¿Cómo funciona?** Regex pattern matching para formato estándar de email
**Técnica:** Regular expressions para validación de strings

### `validar_horas_sueno(horas)`
```python
def validar_horas_sueno(horas):
    """Valida que las horas de sueño estén en un rango realista"""
    try:
        horas_float = float(horas)
        return 0 <= horas_float <= 24
    except (ValueError, TypeError):
        return False
```
**¿Qué hace?** Valida que las horas de sueño sean físicamente posibles
**¿Por qué?** Previene errores de captura que invaliden análisis de hábitos
**¿Cómo funciona?** Convierte a float → verifica rango 0-24 → maneja errores
**Lógica:** Validation bounds basados en realidad física

---

## 📁 backend/utils/manejo_archivos.py - GESTIÓN DE DATOS

### `guardar_encuesta_csv(datos_encuesta)`
```python
def guardar_encuesta_csv(datos_encuesta):
    """Guarda una nueva encuesta en el archivo CSV"""
    archivo_csv = '../data/encuestas.csv'
    
    # Verificar si el archivo existe
    if os.path.exists(archivo_csv):
        # Leer archivo existente
        df_existente = pd.read_csv(archivo_csv)
        # Crear DataFrame con nueva encuesta
        df_nueva = pd.DataFrame([datos_encuesta])
        # Concatenar
        df_final = pd.concat([df_existente, df_nueva], ignore_index=True)
    else:
        # Crear nuevo DataFrame
        df_final = pd.DataFrame([datos_encuesta])
    
    # Guardar al archivo
    df_final.to_csv(archivo_csv, index=False)
    print(f"✅ Encuesta guardada en {archivo_csv}")
    
    return True
```
**¿Qué hace?** Persiste nuevas encuestas en almacenamiento CSV
**¿Por qué?** Mantiene estado de la aplicación entre sesiones
**¿Cómo funciona?** Verifica existencia → lee datos existentes → concatena → guarda
**Técnica:** Pandas I/O operations para persistencia de datos

### `verificar_usuario_existe(email)`
```python
def verificar_usuario_existe(email):
    """Verifica si un usuario ya existe por email"""
    archivo_csv = '../data/usuarios.csv'
    
    if not os.path.exists(archivo_csv):
        return False
    
    try:
        df_usuarios = pd.read_csv(archivo_csv)
        return email in df_usuarios['email'].values
    except Exception as e:
        print(f"Error verificando usuario: {e}")
        return False
```
**¿Qué hace?** Previene duplicación de usuarios en el sistema
**¿Por qué?** Mantiene integridad referencial sin base de datos formal
**¿Cómo funciona?** Lee CSV → busca email en columna → retorna boolean
**Importancia:** Data integrity enforcement

---

## 🎯 PATRONES DE DISEÑO UTILIZADOS

### 1. **Separation of Concerns**
- **Frontend:** Solo presentación (HTML/CSS/JS)
- **Backend:** Lógica de negocio (Python/Flask)
- **Data:** Persistencia aislada (CSV files)

### 2. **Modular Architecture**
- Cada funcionalidad en archivo separado
- Imports específicos entre módulos
- Reutilización de código mediante funciones

### 3. **Error Handling**
- Try-catch en operaciones críticas
- Validación antes de procesamiento
- Fallbacks para casos de error

### 4. **Data Pipeline**
- Raw data → Cleaning → Analysis → Visualization
- Transformaciones paso a paso
- Estado intermedio validado

---

## 💡 DECISIONES TÉCNICAS CLAVE

### ¿Por qué Flask y no Django?
- **Simplicidad:** Menos overhead para prototipo
- **Flexibilidad:** Control total sobre data flow
- **Integración:** Mejor con pandas/matplotlib

### ¿Por qué CSV y no SQL?
- **Portabilidad:** Archivos legibles y transferibles
- **Simplicidad:** No requiere configuración de DB
- **Transparencia:** Datos inspeccionables directamente

### ¿Por qué matplotlib y no JavaScript charts?
- **Profesionalidad:** Calidad científica de gráficos
- **Integración:** Nativa con pandas
- **Exportabilidad:** Imágenes de alta calidad

---

*Este diccionario técnico te prepara para cualquier pregunta específica sobre el código! 🚀*