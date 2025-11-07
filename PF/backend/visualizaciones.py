"""
Módulo de visualizaciones y generación de gráficos.
Crea gráficos para el dashboard usando matplotlib y seaborn.
"""
import matplotlib
matplotlib.use('Agg')  # Backend sin cabeza para evitar problemas de GUI
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime
import os
from analisis_datos import limpiar_datos, calcular_estadisticas_generales, obtener_tendencias_temporales


# Configuración global de matplotlib
plt.style.use('default')
sns.set_palette("husl")


def configurar_matplotlib():
    """Configura matplotlib para mejor presentación."""
    plt.rcParams['figure.figsize'] = (10, 6)
    plt.rcParams['font.size'] = 10
    plt.rcParams['axes.titlesize'] = 14
    plt.rcParams['axes.labelsize'] = 12
    plt.rcParams['xtick.labelsize'] = 10
    plt.rcParams['ytick.labelsize'] = 10


def crear_grafico_estado_general():
    """
    Crea un gráfico del estado emocional general.
    
    Returns:
        str: Ruta del archivo generado
    """
    configurar_matplotlib()
    df = limpiar_datos()
    
    if df.empty:
        return crear_grafico_vacio("No hay datos disponibles")
    
    # Crear figura con subplots
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Estado Emocional General', fontsize=16, fontweight='bold')
    
    # 1. Distribución de puntuaciones de bienestar
    ax1.hist(df['puntuacion_bienestar'], bins=20, color='skyblue', alpha=0.7, edgecolor='black')
    ax1.set_title('Distribución de Bienestar')
    ax1.set_xlabel('Puntuación de Bienestar')
    ax1.set_ylabel('Frecuencia')
    ax1.grid(True, alpha=0.3)
    
    # 2. Promedio por categorías emocionales
    categorias = ['Estado Ánimo', 'Motivación', 'Autoestima', 'Estrés (invertido)']
    valores = [
        df['estado_animo'].mean(),
        df['motivacion'].mean(),
        df['autoestima'].mean(),
        11 - df['nivel_estres'].mean()
    ]
    
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    bars = ax2.bar(categorias, valores, color=colors, alpha=0.8)
    ax2.set_title('Promedio por Categoría Emocional')
    ax2.set_ylabel('Puntuación (1-10)')
    ax2.set_ylim(0, 10)
    
    # Agregar valores en las barras
    for bar, valor in zip(bars, valores):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1, 
                f'{valor:.1f}', ha='center', va='bottom', fontweight='bold')
    
    # 3. Horas de sueño vs Bienestar
    ax3.scatter(df['horas_sueno'], df['puntuacion_bienestar'], alpha=0.6, color='purple')
    ax3.set_title('Horas de Sueño vs Bienestar')
    ax3.set_xlabel('Horas de Sueño')
    ax3.set_ylabel('Puntuación de Bienestar')
    ax3.grid(True, alpha=0.3)
    
    # Línea de tendencia
    z = np.polyfit(df['horas_sueno'], df['puntuacion_bienestar'], 1)
    p = np.poly1d(z)
    ax3.plot(df['horas_sueno'], p(df['horas_sueno']), "r--", alpha=0.8)
    
    # 4. Frecuencia de ejercicio
    ejercicio_counts = df['ejercicio_frecuencia'].value_counts()
    ax4.pie(ejercicio_counts.values, labels=ejercicio_counts.index, autopct='%1.1f%%', 
            startangle=90, colors=sns.color_palette("Set3"))
    ax4.set_title('Frecuencia de Ejercicio')
    
    plt.tight_layout()
    
    # Guardar gráfico
    os.makedirs('../frontend/static/graficos', exist_ok=True)
    ruta = f'static/graficos/estado_general.png'
    plt.savefig(f'../frontend/{ruta}', dpi=300, bbox_inches='tight')
    plt.close()
    
    return ruta


def crear_grafico_tendencias_temporales():
    """
    Crea un gráfico de tendencias temporales.
    
    Returns:
        str: Ruta del archivo generado
    """
    configurar_matplotlib()
    df_tendencias = obtener_tendencias_temporales()
    
    if df_tendencias.empty:
        return crear_grafico_vacio("No hay datos suficientes para tendencias")
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    fig.suptitle('Tendencias Temporales', fontsize=16, fontweight='bold')
    
    # 1. Evolución del bienestar
    ax1.plot(df_tendencias['fecha'], df_tendencias['puntuacion_bienestar'], 
             marker='o', linewidth=2, markersize=6, color='#2E86AB')
    ax1.set_title('Evolución del Bienestar Promedio')
    ax1.set_xlabel('Fecha')
    ax1.set_ylabel('Puntuación de Bienestar')
    ax1.grid(True, alpha=0.3)
    ax1.tick_params(axis='x', rotation=45)
    
    # Línea de referencia
    ax1.axhline(y=5, color='orange', linestyle='--', alpha=0.7, label='Nivel Moderado')
    ax1.axhline(y=3, color='red', linestyle='--', alpha=0.7, label='Nivel Crítico')
    ax1.legend()
    
    # 2. Múltiples indicadores
    ax2.plot(df_tendencias['fecha'], df_tendencias['estado_animo'], 
             marker='s', label='Estado de Ánimo', linewidth=2)
    ax2.plot(df_tendencias['fecha'], df_tendencias['motivacion'], 
             marker='^', label='Motivación', linewidth=2)
    ax2.plot(df_tendencias['fecha'], 11 - df_tendencias['nivel_estres'], 
             marker='v', label='Anti-Estrés', linewidth=2)
    
    ax2.set_title('Evolución de Indicadores Emocionales')
    ax2.set_xlabel('Fecha')
    ax2.set_ylabel('Puntuación (1-10)')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    ax2.tick_params(axis='x', rotation=45)
    
    plt.tight_layout()
    
    # Guardar gráfico
    os.makedirs('../frontend/static/graficos', exist_ok=True)
    ruta = f'static/graficos/tendencias.png'
    plt.savefig(f'../frontend/{ruta}', dpi=300, bbox_inches='tight')
    plt.close()
    
    return ruta


def crear_grafico_comparativo_grupos():
    """
    Crea un gráfico comparativo por grupos demográficos.
    
    Returns:
        str: Ruta del archivo generado
    """
    configurar_matplotlib()
    df = limpiar_datos()
    
    if df.empty:
        return crear_grafico_vacio("No hay datos para comparación")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Análisis Comparativo por Grupos', fontsize=16, fontweight='bold')
    
    # 1. Bienestar por género
    if 'genero' in df.columns and df['genero'].nunique() > 1:
        sns.boxplot(data=df, x='genero', y='puntuacion_bienestar', ax=ax1)
        ax1.set_title('Bienestar por Género')
        ax1.set_ylabel('Puntuación de Bienestar')
    else:
        ax1.text(0.5, 0.5, 'Datos insuficientes\npara análisis por género', 
                ha='center', va='center', transform=ax1.transAxes)
        ax1.set_title('Bienestar por Género')
    
    # 2. Bienestar por contexto social
    if 'contexto_social' in df.columns and df['contexto_social'].nunique() > 1:
        sns.boxplot(data=df, x='contexto_social', y='puntuacion_bienestar', ax=ax2)
        ax2.set_title('Bienestar por Contexto Social')
        ax2.set_ylabel('Puntuación de Bienestar')
        ax2.tick_params(axis='x', rotation=45)
    else:
        ax2.text(0.5, 0.5, 'Datos insuficientes\npara análisis por contexto', 
                ha='center', va='center', transform=ax2.transAxes)
        ax2.set_title('Bienestar por Contexto Social')
    
    # 3. Edad vs Bienestar
    if 'edad' in df.columns:
        scatter = ax3.scatter(df['edad'], df['puntuacion_bienestar'], 
                            alpha=0.6, c=df['nivel_estres'], cmap='coolwarm')
        ax3.set_title('Edad vs Bienestar (Color: Nivel de Estrés)')
        ax3.set_xlabel('Edad')
        ax3.set_ylabel('Puntuación de Bienestar')
        plt.colorbar(scatter, ax=ax3, label='Nivel de Estrés')
    else:
        ax3.text(0.5, 0.5, 'Datos de edad\nno disponibles', 
                ha='center', va='center', transform=ax3.transAxes)
        ax3.set_title('Edad vs Bienestar')
    
    # 4. Correlación entre variables
    variables_numericas = ['estado_animo', 'nivel_estres', 'motivacion', 'autoestima', 'horas_sueno']
    variables_disponibles = [var for var in variables_numericas if var in df.columns]
    
    if len(variables_disponibles) >= 2:
        corr_matrix = df[variables_disponibles].corr()
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, ax=ax4)
        ax4.set_title('Correlación entre Variables')
    else:
        ax4.text(0.5, 0.5, 'Datos insuficientes\npara correlación', 
                ha='center', va='center', transform=ax4.transAxes)
        ax4.set_title('Correlación entre Variables')
    
    plt.tight_layout()
    
    # Guardar gráfico
    os.makedirs('../frontend/static/graficos', exist_ok=True)
    ruta = f'static/graficos/comparativo.png'
    plt.savefig(f'../frontend/{ruta}', dpi=300, bbox_inches='tight')
    plt.close()
    
    return ruta


def crear_grafico_alertas_riesgo():
    """
    Crea visualización de alertas y niveles de riesgo.
    
    Returns:
        str: Ruta del archivo generado
    """
    configurar_matplotlib()
    df = limpiar_datos()
    
    if df.empty:
        return crear_grafico_vacio("No hay datos para análisis de riesgo")
    
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 12))
    fig.suptitle('Análisis de Riesgo y Alertas', fontsize=16, fontweight='bold')
    
    # 1. Distribución de niveles de riesgo
    def clasificar_riesgo(puntuacion):
        if puntuacion < 3.5:
            return 'Crítico'
        elif puntuacion < 5:
            return 'Alto'
        elif puntuacion < 6.5:
            return 'Medio'
        else:
            return 'Bajo'
    
    df['nivel_riesgo'] = df['puntuacion_bienestar'].apply(clasificar_riesgo)
    riesgo_counts = df['nivel_riesgo'].value_counts()
    
    colors_riesgo = {'Crítico': '#FF4444', 'Alto': '#FF8800', 'Medio': '#FFBB00', 'Bajo': '#44AA44'}
    colors = [colors_riesgo.get(nivel, '#CCCCCC') for nivel in riesgo_counts.index]
    
    ax1.pie(riesgo_counts.values, labels=riesgo_counts.index, autopct='%1.1f%%', 
            colors=colors, startangle=90)
    ax1.set_title('Distribución de Niveles de Riesgo')
    
    # 2. Evolución de usuarios en riesgo
    df_recent = df.sort_values('fecha').tail(100)  # Últimas 100 encuestas
    df_recent['fecha_agrupada'] = df_recent['fecha'].dt.date
    
    riesgo_por_fecha = df_recent.groupby(['fecha_agrupada', 'nivel_riesgo']).size().unstack(fill_value=0)
    
    if not riesgo_por_fecha.empty:
        bottom = np.zeros(len(riesgo_por_fecha))
        for nivel in ['Bajo', 'Medio', 'Alto', 'Crítico']:
            if nivel in riesgo_por_fecha.columns:
                ax2.bar(riesgo_por_fecha.index, riesgo_por_fecha[nivel], 
                       bottom=bottom, label=nivel, color=colors_riesgo.get(nivel, '#CCCCCC'))
                bottom += riesgo_por_fecha[nivel]
        
        ax2.set_title('Evolución de Usuarios en Riesgo')
        ax2.set_xlabel('Fecha')
        ax2.set_ylabel('Número de Usuarios')
        ax2.legend()
        ax2.tick_params(axis='x', rotation=45)
    else:
        ax2.text(0.5, 0.5, 'Datos insuficientes\npara evolución', 
                ha='center', va='center', transform=ax2.transAxes)
        ax2.set_title('Evolución de Usuarios en Riesgo')
    
    # 3. Factores de riesgo más comunes
    usuarios_riesgo = df[df['puntuacion_bienestar'] < 5]
    
    if not usuarios_riesgo.empty:
        factores = []
        if usuarios_riesgo['horas_sueno'].mean() < 6:
            factores.append('Poco sueño')
        if usuarios_riesgo['nivel_estres'].mean() > 7:
            factores.append('Alto estrés')
        if (usuarios_riesgo['ejercicio_frecuencia'] == 'nunca').sum() > len(usuarios_riesgo) * 0.3:
            factores.append('Sin ejercicio')
        if (usuarios_riesgo['socializacion'] == 'nunca').sum() > len(usuarios_riesgo) * 0.3:
            factores.append('Aislamiento')
        if usuarios_riesgo['estado_animo'].mean() < 4:
            factores.append('Bajo ánimo')
        
        if factores:
            ax3.barh(range(len(factores)), [1]*len(factores), color='coral')
            ax3.set_yticks(range(len(factores)))
            ax3.set_yticklabels(factores)
            ax3.set_title('Factores de Riesgo Identificados')
            ax3.set_xlabel('Prevalencia')
        else:
            ax3.text(0.5, 0.5, 'No se identificaron\nfactores específicos', 
                    ha='center', va='center', transform=ax3.transAxes)
            ax3.set_title('Factores de Riesgo Identificados')
    else:
        ax3.text(0.5, 0.5, 'No hay usuarios\nen riesgo', 
                ha='center', va='center', transform=ax3.transAxes)
        ax3.set_title('Factores de Riesgo Identificados')
    
    # 4. Heatmap de bienestar por usuario (últimos usuarios)
    usuarios_recientes = df.groupby('usuario_id').tail(1).head(10)  # Últimos 10 usuarios
    
    if len(usuarios_recientes) > 1:
        pivot_data = usuarios_recientes.pivot_table(
            index='usuario_id', 
            values=['estado_animo', 'motivacion', 'autoestima', 'puntuacion_bienestar'],
            aggfunc='mean'
        )
        
        sns.heatmap(pivot_data.T, annot=True, cmap='RdYlGn', center=5, ax=ax4)
        ax4.set_title('Perfil de Bienestar por Usuario')
        ax4.set_xlabel('Usuario ID')
    else:
        ax4.text(0.5, 0.5, 'Datos insuficientes\npara heatmap', 
                ha='center', va='center', transform=ax4.transAxes)
        ax4.set_title('Perfil de Bienestar por Usuario')
    
    plt.tight_layout()
    
    # Guardar gráfico
    os.makedirs('../frontend/static/graficos', exist_ok=True)
    ruta = f'static/graficos/alertas.png'
    plt.savefig(f'../frontend/{ruta}', dpi=300, bbox_inches='tight')
    plt.close()
    
    return ruta


def crear_grafico_vacio(mensaje):
    """Crea un gráfico vacío con un mensaje."""
    configurar_matplotlib()
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.text(0.5, 0.5, mensaje, ha='center', va='center', 
            transform=ax.transAxes, fontsize=16, color='gray')
    ax.set_title('Dashboard - Monitoreo Emocional')
    ax.axis('off')
    
    os.makedirs('../frontend/static/graficos', exist_ok=True)
    ruta = f'static/graficos/vacio.png'
    plt.savefig(f'../frontend/{ruta}', dpi=300, bbox_inches='tight')
    plt.close()
    
    return ruta


def generar_reporte_completo():
    """
    Genera un reporte completo con todos los gráficos.
    
    Returns:
        dict: Diccionario con rutas de todos los gráficos generados
    """
    return {
        'estado_general': crear_grafico_estado_general(),
        'tendencias': crear_grafico_tendencias_temporales(),
        'comparativo': crear_grafico_comparativo_grupos(),
        'alertas': crear_grafico_alertas_riesgo()
    }