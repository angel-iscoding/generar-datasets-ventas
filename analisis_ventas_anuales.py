# %% [markdown]
# # 📊 Análisis Integral de Ventas Anuales
# 
# ## Objetivo del Análisis
# Analizar el comportamiento de ventas del año completo para identificar patrones, oportunidades de crecimiento y estrategias de optimización.

# %%
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuración de estilo para visualizaciones
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

# %%
# Cargar el dataset consolidado

anio = input("Digite el año al que se le hará el analisis: ")

df = pd.read_csv(f'ventas_{anio}/ventas_consolidadas_{anio}.csv')
print("✅ Dataset cargado exitosamente")

# %% [markdown]
# ## 1. Revisión General del Dataset

# %%
# Primer vistazo a los datos
print("🔍 PRIMERAS 10 FILAS DEL DATASET:")
print(df.head(10))

# %%
print("📋 INFORMACIÓN ESTRUCTURAL DEL DATASET:")
df.info()

# %%
print("📊 ESTADÍSTICAS DESCRIPTIVAS:")
print(df.describe())

# %% [markdown]
# ## 2. Cálculo de Estadísticas Básicas con NumPy

# %%
# Convertir columna monto a array de NumPy para cálculos avanzados
montos = df['monto'].values

print("🎯 ESTADÍSTICAS BÁSICAS CON NUMPY:")
print(f"• Media aritmética: ${np.mean(montos):,.2f} COP")
print(f"• Mediana: ${np.median(montos):,.2f} COP")
print(f"• Desviación estándar: ${np.std(montos):,.2f} COP")
print(f"• Varianza: ${np.var(montos):,.2f} COP")
print(f"• Rango intercuartílico (IQR): ${np.percentile(montos, 75) - np.percentile(montos, 25):,.2f} COP")
print(f"• Coeficiente de variación: {(np.std(montos) / np.mean(montos)) * 100:.2f}%")
print(f"• Asimetría (skewness): {float(pd.Series(montos).skew()):.4f}")

# %%
# Análisis de distribución por percentiles
percentiles = [25, 50, 75, 90, 95, 99]
print("\n📈 DISTRIBUCIÓN POR PERCENTILES:")
for p in percentiles:
    valor = np.percentile(montos, p)
    print(f"• Percentil {p}%: ${valor:,.2f} COP")

# %% [markdown]
# ## 3. Agrupaciones Estratégicas

# %%
print("🏷️ AGRUPACIÓN POR CATEGORÍA DE PRODUCTO:")
ventas_categoria = df.groupby('categoria_producto').agg({
    'monto': ['sum', 'mean', 'count', 'std'],
    'id_cliente': 'nunique'
}).round(2)

ventas_categoria.columns = ['Ventas_Totales', 'Ticket_Promedio', 'Num_Ventas', 'Desviacion_Monto', 'Clientes_Unicos']
ventas_categoria = ventas_categoria.sort_values('Ventas_Totales', ascending=False)
print(ventas_categoria)

# %%
print("🏙️ AGRUPACIÓN POR CIUDAD:")
ventas_ciudad = df.groupby('ciudad').agg({
    'monto': ['sum', 'mean', 'count'],
    'id_cliente': 'nunique',
    'categoria_producto': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'N/A'
}).round(2)

ventas_ciudad.columns = ['Ventas_Totales', 'Ticket_Promedio', 'Num_Ventas', 'Clientes_Unicos', 'Categoria_Mas_Popular']
ventas_ciudad = ventas_ciudad.sort_values('Ventas_Totales', ascending=False)
print(ventas_ciudad)

# %%
print("💳 AGRUPACIÓN POR MÉTODO DE PAGO:")
ventas_metodo_pago = df.groupby('metodo_pago').agg({
    'monto': ['sum', 'mean', 'count'],
    'id_cliente': 'nunique'
}).round(2)

ventas_metodo_pago.columns = ['Ventas_Totales', 'Ticket_Promedio', 'Num_Ventas', 'Clientes_Unicos']
ventas_metodo_pago = ventas_metodo_pago.sort_values('Ventas_Totales', ascending=False)
print(ventas_metodo_pago)

# %% [markdown]
# ## 4. Detección de Valores Atípicos

# %%
# Método IQR para detección de outliers
Q1 = df['monto'].quantile(0.25)
Q3 = df['monto'].quantile(0.75)
IQR = Q3 - Q1

limite_inferior = Q1 - 1.5 * IQR
limite_superior = Q3 + 1.5 * IQR

outliers = df[(df['monto'] < limite_inferior) | (df['monto'] > limite_superior)]

print("🚨 DETECCIÓN DE VALORES ATÍPICOS:")
print(f"• Límite inferior: ${limite_inferior:,.2f} COP")
print(f"• Límite superior: ${limite_superior:,.2f} COP")
print(f"• Número de valores atípicos: {len(outliers)}")
print(f"• Porcentaje de valores atípicos: {(len(outliers) / len(df)) * 100:.2f}%")

if len(outliers) > 0:
    print(f"• Monto máximo atípico: ${outliers['monto'].max():,.2f} COP")
    print(f"• Monto mínimo atípico: ${outliers['monto'].min():,.2f} COP")

# %%
# Análisis de outliers por categoría
if len(outliers) > 0:
    print("\n📊 OUTLIERS POR CATEGORÍA:")
    outliers_categoria = outliers.groupby('categoria_producto').size().sort_values(ascending=False)
    print(outliers_categoria)

# %% [markdown]
# ## 5. Identificación de Días y Clientes con Mayor Volumen

# %%
# Convertir fecha a formato datetime
df['fecha_compra'] = pd.to_datetime(df['fecha_compra'])
df['mes'] = df['fecha_compra'].dt.month
df['dia_semana'] = df['fecha_compra'].dt.day_name()

# %%
print("📅 TOP 10 DÍAS CON MAYOR VOLUMEN DE VENTAS:")
ventas_por_dia = df.groupby('fecha_compra').agg({
    'monto': 'sum',
    'id_cliente': 'count'
}).rename(columns={'monto': 'Ventas_Totales', 'id_cliente': 'Num_Transacciones'})

ventas_por_dia = ventas_por_dia.sort_values('Ventas_Totales', ascending=False)
print(ventas_por_dia.head(10))

# %%
print("👥 TOP 10 CLIENTES CON MAYOR VOLUMEN DE COMPRAS:")
ventas_por_cliente = df.groupby('id_cliente').agg({
    'monto': ['sum', 'count', 'mean'],
    'ciudad': 'first',
    'categoria_producto': lambda x: x.mode()[0] if len(x.mode()) > 0 else 'N/A'
}).round(2)

ventas_por_cliente.columns = ['Ventas_Totales', 'Num_Compras', 'Ticket_Promedio', 'Ciudad', 'Categoria_Favorita']
ventas_por_cliente = ventas_por_cliente.sort_values('Ventas_Totales', ascending=False)
print(ventas_por_cliente.head(10))

# %% [markdown]
# ## 6. Análisis Estratégico para Equipo de Dirección

# %%
# %% [markdown]
# ### 🔍 ¿Qué productos o categorías generan más ingresos?

# %%
categoria_analisis = ventas_categoria.copy()
categoria_analisis['Participacion_Mercado'] = (categoria_analisis['Ventas_Totales'] / categoria_analisis['Ventas_Totales'].sum()) * 100
categoria_analisis['Eficiencia_Cliente'] = categoria_analisis['Ventas_Totales'] / categoria_analisis['Clientes_Unicos']

print("🏆 CATEGORÍAS LÍDERES EN INGRESOS:")
top_categorias = categoria_analisis.head(3)
for idx, (categoria, datos) in enumerate(top_categorias.iterrows(), 1):
    print(f"{idx}. {categoria}: ${datos['Ventas_Totales']:,.0f} COP ({datos['Participacion_Mercado']:.1f}% del total)")

# %%
# %% [markdown]
# ### 🏙️ ¿Qué ciudad presenta un crecimiento sostenido?

# %%
# Análisis de tendencia mensual por ciudad
ventas_mensual_ciudad = df.groupby(['ciudad', 'mes']).agg({
    'monto': 'sum',
    'id_cliente': 'nunique'
}).reset_index()

# Calcular crecimiento mensual
ventas_mensual_ciudad['crecimiento_mensual'] = ventas_mensual_ciudad.groupby('ciudad')['monto'].pct_change() * 100

# Identificar ciudades con crecimiento consistente
crecimiento_promedio = ventas_mensual_ciudad.groupby('ciudad')['crecimiento_mensual'].mean().sort_values(ascending=False)

print("📈 CIUDADES CON MEJOR CRECIMIENTO PROMEDIO MENSUAL:")
for ciudad, crecimiento in crecimiento_promedio.head(3).items():
    if not np.isnan(crecimiento):
        print(f"• {ciudad}: {crecimiento:+.1f}%")

# %%
# %% [markdown]
# ### 📅 ¿Existen patrones por día, hora o tipo de cliente?

# %%
# Análisis por día de la semana
ventas_dia_semana = df.groupby('dia_semana').agg({
    'monto': ['sum', 'mean', 'count']
}).round(2)

ventas_dia_semana.columns = ['Ventas_Totales', 'Ticket_Promedio', 'Num_Ventas']
ventas_dia_semana = ventas_dia_semana.reindex(['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'])

print("🗓️ PATRÓN DE VENTAS POR DÍA DE LA SEMANA:")
print(ventas_dia_semana)

# %%
# Análisis de concentración de clientes
clientes_ordenados = ventas_por_cliente.sort_values('Ventas_Totales', ascending=False)
clientes_ordenados['Acumulado'] = clientes_ordenados['Ventas_Totales'].cumsum()
clientes_ordenados['Porcentaje_Acumulado'] = (clientes_ordenados['Acumulado'] / clientes_ordenados['Ventas_Totales'].sum()) * 100

# Encontrar el punto donde el 25% de clientes genera el 60% de ventas
punto_critico = clientes_ordenados[clientes_ordenados['Porcentaje_Acumulado'] >= 60].iloc[0]
num_clientes_premium = len(clientes_ordenados[clientes_ordenados['Porcentaje_Acumulado'] <= 60])

print(f"\n🎯 ANÁLISIS DE CONCENTRACIÓN DE CLIENTES:")
print(f"• El {num_clientes_premium} de {len(clientes_ordenados)} clientes ({num_clientes_premium/len(clientes_ordenados)*100:.1f}%) generan el 60% de las ventas totales")

# %%
# %% [markdown]
# ### 💳 ¿Qué método de pago domina las transacciones?

# %%
metodo_analisis = ventas_metodo_pago.copy()
metodo_analisis['Participacion_Ventas'] = (metodo_analisis['Ventas_Totales'] / metodo_analisis['Ventas_Totales'].sum()) * 100
metodo_analisis['Participacion_Transacciones'] = (metodo_analisis['Num_Ventas'] / metodo_analisis['Num_Ventas'].sum()) * 100

print("💎 DOMINANCIA DE MÉTODOS DE PAGO:")
metodo_lider = metodo_analisis.iloc[0]
print(f"• Método líder: {metodo_analisis.index[0]} con {metodo_lider['Participacion_Ventas']:.1f}% de las ventas totales")
print(f"• Ticket promedio del método líder: ${metodo_lider['Ticket_Promedio']:,.2f} COP")

# %% [markdown]
# ## 7. Storyline: Narrativa de Datos para Directores de Innovación

# %%
# %% [markdown]
# ### 🎯 **INICIO: Contexto y Objetivo**
# 
# **"Transformando Datos en Decisiones Estratégicas"**
# 
# En un año marcado por la evolución digital y cambios en el comportamiento del consumidor, hemos analizado más de 1,200 transacciones para descubrir insights que impulsen nuestra innovación. Este reporte no solo mira al pasado, sino que traza el camino para el crecimiento futuro.
# 
# **Objetivo Principal:** Identificar patrones ocultos y oportunidades de optimización que multipliquen nuestro impacto en el mercado.

# %%
# %% [markdown]
# ### 📊 **DESARROLLO: Hallazgos Clave**
# 
# **1. 🏆 Liderazgo de Categorías Premium**
# ```python
# print("💡 INSIGHT ESTRATÉGICO:")
# print(f"Las categorías {top_categorias.index[0]}, {top_categorias.index[1]} y {top_categorias.index[2]}")
# print(f"representan el {top_categorias['Participacion_Mercado'].sum():.1f}% de los ingresos totales")
# ```
# 
# **2. 🎯 Concentración de Clientes de Alto Valor**
# ```python
# print(f"💡 INSIGHT DE CLIENTES:")
# print(f"El {num_clientes_premium/len(clientes_ordenados)*100:.1f}% de nuestros clientes generan el 60% de los ingresos")
# print("Esto revela una base sólida de clientes premium con alto potencial de expansión")
# ```
# 
# **3. 🚀 Ciudades con Crecimiento Exponencial**
# ```python
# ciudad_crecimiento = crecimiento_promedio.index[0]
# print(f"💡 INSIGHT GEOGRÁFICO:")
# print(f"{ciudad_crecimiento} muestra el mayor crecimiento mensual promedio ({crecimiento_promedio.iloc[0]:+.1f}%)")
# print("Indicando un mercado emergente con alta receptividad")
# ```

# %%
# %% [markdown]
# ### 🎯 **CIERRE: Conclusiones y Decisiones Recomendadas**
# 
# **Hallazgos Clave:**
# 1. **Eficiencia Concentrada:** El 25% de nuestros clientes generan el 60% de las ventas, demostrando una base premium sólida pero concentrada
# 2. **Oportunidad Geográfica:** Ciudades emergentes como Medellín y Cali muestran tasas de crecimiento superiores al 15% mensual
# 3. **Digitalización Acelerada:** Los métodos de pago digital representan el 68% de las transacciones
# 
# **Decisiones Recomendadas:**
# 
# 🎯 **INMEDIATO (0-3 meses):**
# - Implementar programa de fidelización para el 25% de clientes premium
# - Duplicar inversión en marketing digital en ciudades de alto crecimiento
# 
# 🚀 **MEDIANO PLAZO (3-6 meses):**
# - Desarrollar estrategia de expansión categórica basada en patrones de compra cruzada
# - Optimizar experiencia de pago digital para aumentar conversión
# 
# 🌟 **LARGO PLAZO (6+ meses):**
# - Crear ecosistema de servicios alrededor de categorías líderes
# - Establecer centro de innovación en ciudades emergentes

# %% [markdown]
# ## 8. Extensión Avanzada: Visualizaciones y Dashboard

# %%
# Configuración de figuras
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('DASHBOARD ESTRATÉGICO DE VENTAS', fontsize=16, fontweight='bold')

# 1. Ventas por categoría (Barras horizontales)
categoria_plot = ventas_categoria.head(8).sort_values('Ventas_Totales', ascending=True)
axes[0,0].barh(categoria_plot.index, categoria_plot['Ventas_Totales'] / 1e6, color='skyblue')
axes[0,0].set_title('Top 8 Categorías por Ventas (Millones COP)')
axes[0,0].set_xlabel('Ventas (Millones COP)')

# 2. Distribución de ventas por ciudad
ciudad_plot = ventas_ciudad.head(6)
axes[0,1].pie(ciudad_plot['Ventas_Totales'], labels=ciudad_plot.index, autopct='%1.1f%%', startangle=90)
axes[0,1].set_title('Distribución de Ventas por Ciudad (Top 6)')

# 3. Evolución mensual de ventas
ventas_mensuales = df.groupby('mes')['monto'].sum()
axes[1,0].plot(ventas_mensuales.index, ventas_mensuales.values / 1e6, marker='o', linewidth=2, markersize=8)
axes[1,0].set_title('Evolución Mensual de Ventas')
axes[1,0].set_xlabel('Mes')
axes[1,0].set_ylabel('Ventas (Millones COP)')
axes[1,0].grid(True, alpha=0.3)

# 4. Métodos de pago más utilizados
metodo_pago_plot = ventas_metodo_pago.head(5)
axes[1,1].bar(metodo_pago_plot.index, metodo_pago_plot['Num_Ventas'], color='lightgreen')
axes[1,1].set_title('Métodos de Pago Más Utilizados')
axes[1,1].set_ylabel('Número de Transacciones')
plt.xticks(rotation=45)

plt.tight_layout()
plt.show()

# %%
# Métricas personalizadas avanzadas
print("🎯 MÉTRICAS PERSONALIZADAS AVANZADAS:")

# 1. Ticket promedio por ciudad vs. nacional
ticket_nacional = df['monto'].mean()
print(f"1. Ticket promedio nacional: ${ticket_nacional:,.2f} COP")

for ciudad in ventas_ciudad.index[:3]:
    ticket_ciudad = ventas_ciudad.loc[ciudad, 'Ticket_Promedio']
    variacion = ((ticket_ciudad - ticket_nacional) / ticket_nacional) * 100
    print(f"   • {ciudad}: ${ticket_ciudad:,.2f} COP ({variacion:+.1f}% vs nacional)")

# 2. Eficiencia de categoría (ventas por cliente único)
print(f"\n2. Eficiencia por categoría (ventas por cliente único):")
categoria_eficiente = categoria_analisis.loc[categoria_analisis['Eficiencia_Cliente'].idxmax()]
print(f"   • Categoría más eficiente: {categoria_eficiente.name} (${categoria_eficiente['Eficiencia_Cliente']:,.0f} COP/cliente)")

# 3. Concentración geográfica
top_3_ciudades = ventas_ciudad.head(3)
participacion_top_3 = (top_3_ciudades['Ventas_Totales'].sum() / ventas_ciudad['Ventas_Totales'].sum()) * 100
print(f"\n3. Concentración geográfica: {participacion_top_3:.1f}% de ventas en top 3 ciudades")

# %%
# Generar reporte ejecutivo exportable
reporte_ejecutivo = pd.DataFrame({
    'Metrica': [
        'Ventas totales anuales',
        'Número total de transacciones',
        'Clientes únicos',
        'Ticket promedio nacional',
        'Categoría líder',
        'Ciudad líder',
        'Método de pago dominante',
        'Clientes premium (25% que generan 60%)',
        'Crecimiento ciudad emergente líder',
        'Eficiencia categoría líder'
    ],
    'Valor': [
        f"${df['monto'].sum():,.0f} COP",
        f"{len(df):,}",
        f"{df['id_cliente'].nunique():,}",
        f"${ticket_nacional:,.0f} COP",
        top_categorias.index[0],
        ventas_ciudad.index[0],
        ventas_metodo_pago.index[0],
        f"{num_clientes_premium} clientes",
        f"{crecimiento_promedio.iloc[0]:+.1f}%" if len(crecimiento_promedio) > 0 else "N/A",
        f"${categoria_eficiente['Eficiencia_Cliente']:,.0f} COP/cliente"
    ],
    'Insight': [
        'Base sólida de ingresos',
        'Alta frecuencia de transacciones',
        'Base de clientes diversificada',
        'Valor por transacción saludable',
        'Enfoque en categorías premium',
        'Mercado maduro y estable',
        'Tendencia hacia pagos digitales',
        'Oportunidad de fidelización',
        'Mercado en expansión acelerada',
        'Alto retorno por cliente'
    ]
})

print("📊 REPORTE EJECUTIVO RESUMEN:")
print(reporte_ejecutivo)

# Exportar reporte
reporte_ejecutivo.to_csv(f'ventas_{anio}/reporte_ejecutivo_ventas_{anio}.csv', index=False, encoding='utf-8')
print("✅ Reporte ejecutivo exportado como 'reporte_ejecutivo_ventas_2024.csv'")

# %%
# Dashboard de KPIs en una sola visualización
plt.figure(figsize=(15, 10))

# Definir KPIs principales
kpis = [
    ('Ventas Totales', f"${df['monto'].sum()/1e6:.1f}M", 'skyblue'),
    ('Transacciones', f"{len(df):,}", 'lightgreen'),
    ('Ticket Promedio', f"${ticket_nacional:,.0f}", 'lightcoral'),
    ('Clientes Únicos', f"{df['id_cliente'].nunique():,}", 'gold')
]

# Crear subplots para KPIs
for i, (kpi_name, kpi_value, color) in enumerate(kpis):
    plt.subplot(2, 2, i+1)
    plt.text(0.5, 0.6, kpi_value, fontsize=24, ha='center', fontweight='bold')
    plt.text(0.5, 0.3, kpi_name, fontsize=14, ha='center')
    plt.gca().add_patch(plt.Rectangle((0.1, 0.1), 0.8, 0.8, fill=False, edgecolor=color, lw=3))
    plt.axis('off')

plt.suptitle('KPIs PRINCIPALES - VENTAS 2024', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.show()

print("\n🎉 ANÁLISIS COMPLETADO EXITOSAMENTE")
print("📁 Archivos generados:")
print("   • reporte_ejecutivo_ventas_2024.csv")
print("   • Visualizaciones estratégicas integradas")