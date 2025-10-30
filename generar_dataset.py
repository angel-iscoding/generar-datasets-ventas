import pandas as pd
import numpy as np
import uuid
from datetime import datetime, timedelta

# Lista de categorías de productos disponibles
CATEGORIAS = ['Electrónicos', 'Ropa', 'Hogar', 'Deportes', 'Juguetes', 
              'Libros', 'Belleza', 'Alimentos', 'Muebles', 'Automotriz']

# Lista de ciudades disponibles
CIUDADES = ['Bogotá', 'Medellín', 'Cali', 'Barranquilla', 'Cartagena',
           'Bucaramanga', 'Pereira', 'Manizales', 'Cúcuta', 'Ibagué']

# Lista de métodos de pago disponibles
METODOS_PAGO = ['Tarjeta Crédito', 'Tarjeta Débito', 'Efectivo', 
               'Transferencia', 'PSE', 'Nequi', 'Daviplata']

PARAMETROS_TENDENCIA = {
    'muy_alta': {
        'media': 850000, 
        'desviacion': 300000, 
        'minimo': 400000, 
        'maximo': 2000000,
        'descripcion': 'Ventas con montos muy elevados (temporada alta)'
    },
    'alta': {
        'media': 650000, 
        'desviacion': 220000, 
        'minimo': 250000, 
        'maximo': 1500000,
        'descripcion': 'Ventas con montos elevados'
    },
    'estandar': {
        'media': 450000, 
        'desviacion': 180000, 
        'minimo': 80000, 
        'maximo': 1000000,
        'descripcion': 'Ventas con montos normales'
    },
    'baja': {
        'media': 300000, 
        'desviacion': 120000, 
        'minimo': 30000, 
        'maximo': 600000,
        'descripcion': 'Ventas con montos reducidos'
    },
    'muy_baja': {
        'media': 180000, 
        'desviacion': 80000, 
        'minimo': 10000, 
        'maximo': 350000,
        'descripcion': 'Ventas con montos muy reducidos (temporada baja)'
    },
    'estacional_alta': {
        'media': 720000, 
        'desviacion': 280000, 
        'minimo': 200000, 
        'maximo': 1800000,
        'descripcion': 'Patrón estacional con picos altos'
    },
    'promocional': {
        'media': 380000, 
        'desviacion': 150000, 
        'minimo': 50000, 
        'maximo': 800000,
        'descripcion': 'Ventas con descuentos y promociones'
    },
    'crecimiento': {
        'media': 520000, 
        'desviacion': 200000, 
        'minimo': 100000, 
        'maximo': 1200000,
        'descripcion': 'Crecimiento progresivo con variabilidad'
    }
}

def generar_datos_ventas(mes, año, tendencia='estandar', num_ventas=100, varianza='media'):
    """
    Genera un dataset de ventas simuladas con distribuciones realistas y aleatorias
    
    Parámetros:
    -----------
    mes : int
        Mes para el cual generar las ventas (1-12)
    año : int
        Año para el cual generar las ventas
    tendencia : str
        Tendencia de ventas (ver PARAMETROS_TENDENCIA)
    num_ventas : int
        Número de ventas a generar (por defecto 100)
    varianza : str
        'baja', 'media', 'alta' - controla la variabilidad de los datos
    """
    
    # Validar parámetros de entrada
    if mes < 1 or mes > 12:
        raise ValueError("El mes debe estar entre 1 y 12")
    
    if tendencia not in PARAMETROS_TENDENCIA:
        raise ValueError(f"La tendencia debe ser una de: {list(PARAMETROS_TENDENCIA.keys())}")
    
    # Calcular el número de días en el mes especificado
    if mes == 12:
        dias_en_mes = (datetime(año + 1, 1, 1) - datetime(año, 12, 1)).days
    else:
        dias_en_mes = (datetime(año, mes + 1, 1) - datetime(año, mes, 1)).days
    
    # Obtener parámetros según la tendencia
    params = PARAMETROS_TENDENCIA[tendencia]
    
    # Ajustar varianza según parámetro
    factor_varianza = {
        'baja': 0.7,
        'media': 1.0,
        'alta': 1.5
    }.get(varianza, 1.0)
    
    # Generar las distribuciones
    distribucion_ciudades = generar_distribucion_ciudades()
    distribucion_metodos_pago = generar_distribucion_metodos_pago()
    categorias_por_ciudad = generar_categorias_por_ciudad(list(distribucion_ciudades.keys()))
    
    # Preparar listas y probabilidades para numpy random choice
    ciudades = list(distribucion_ciudades.keys())
    probabilidades_ciudades = list(distribucion_ciudades.values())
    
    metodos_pago = list(distribucion_metodos_pago.keys())
    probabilidades_metodos = list(distribucion_metodos_pago.values())
    
    datos = []
    
    for i in range(num_ventas):
        # Generar ID único para el cliente
        id_cliente = str(uuid.uuid4())
        
        # Generar fecha aleatoria dentro del mes especificado
        dia_aleatorio = np.random.randint(1, dias_en_mes + 1)
        fecha_compra = datetime(año, mes, dia_aleatorio).strftime('%Y-%m-%d')
        
        # Aplicar factor de varianza a la desviación
        desviacion_ajustada = params['desviacion'] * factor_varianza
        
        # Elegir método de distribución aleatorio para mayor variabilidad
        metodo_distribucion = np.random.choice(['normal', 'lognormal', 'gamma'], 
                                             p=[0.6, 0.3, 0.1])
        
        # Generar monto según el método de distribución seleccionado
        if metodo_distribucion == 'normal':
            monto = np.random.normal(params['media'], desviacion_ajustada)
        elif metodo_distribucion == 'lognormal':
            # Distribución log-normal para sesgar hacia valores más altos
            sigma = np.sqrt(np.log(1 + (desviacion_ajustada/params['media'])**2))
            mu = np.log(params['media']) - sigma**2/2
            monto = np.random.lognormal(mu, sigma)
        else:  # gamma
            # Distribución gamma para valores positivos sesgados
            shape = (params['media']/desviacion_ajustada)**2
            scale = desviacion_ajustada**2 / params['media']
            monto = np.random.gamma(shape, scale)
        
        # Seleccionar ciudad con distribución realista
        ciudad = np.random.choice(ciudades, p=probabilidades_ciudades)
        
        # Seleccionar categoría basada en la distribución de la ciudad
        distribucion_categorias_ciudad = categorias_por_ciudad[ciudad]
        categorias_ciudad = list(distribucion_categorias_ciudad.keys())
        probabilidades_categorias = list(distribucion_categorias_ciudad.values())
        
        categoria_producto = np.random.choice(categorias_ciudad, p=probabilidades_categorias)
        
        # Asegurar que el monto esté en el rango específico de la tendencia
        monto = max(params['minimo'], min(params['maximo'], monto))
        monto = round(monto, 2)
        
        # Seleccionar método de pago con distribución realista
        metodo_pago = np.random.choice(metodos_pago, p=probabilidades_metodos)
        
        datos.append({
            'id_cliente': id_cliente,
            'fecha_compra': fecha_compra,
            'monto': monto,
            'categoria_producto': categoria_producto,
            'ciudad': ciudad,
            'metodo_pago': metodo_pago,
            'tendencia_aplicada': tendencia,
            'nivel_varianza': varianza
        })
    
    return pd.DataFrame(datos)

# Generar categorías realistas por ciudad
def generar_categorias_por_ciudad(ciudades):
    categorias_disponibles = CATEGORIAS
    
    categorias_por_ciudad = {}
    
    for ciudad in ciudades:
        # Determinar número de categorías para esta ciudad (3-6 categorías)
        num_categorias = np.random.randint(3, 7)
        
        # Seleccionar categorías aleatorias pero con cierta lógica geográfica
        categorias_seleccionadas = np.random.choice(
            categorias_disponibles, 
            size=num_categorias, 
            replace=False
        )
        
        # Generar distribución de probabilidad para las categorías
        weights = np.random.dirichlet(np.ones(num_categorias) * 2)
        
        # Ajustar pesos basado en tipo de categoría (algunas más populares)
        for i, categoria in enumerate(categorias_seleccionadas):
            if categoria in ['Electrónicos', 'Ropa']:
                weights[i] *= np.random.uniform(1.2, 1.8)
            elif categoria in ['Libros', 'Juguetes']:
                weights[i] *= np.random.uniform(0.6, 0.9)
        
        weights = weights / weights.sum()
        
        categorias_por_ciudad[ciudad] = dict(zip(categorias_seleccionadas, weights))
    
    return categorias_por_ciudad

 # Generar distribución realista de métodos de pago
def generar_distribucion_metodos_pago():
    metodos = [
        'Tarjeta Crédito', 'Transferencia', 'Daviplata', 'Efectivo',
        'Tarjeta Débito', 'PSE', 'Nequi'
    ]
    
    # Distribución base realista con variación aleatoria
    base_dist = np.array([28, 22, 18, 15, 10, 4, 3])
    variacion = np.random.uniform(0.8, 1.2, len(base_dist))
    
    weights = base_dist * variacion
    weights = weights / weights.sum()
    
    return dict(zip(metodos, weights))

# Generar distribución realista y aleatoria de ciudades
def generar_distribucion_ciudades():
    ciudades_principales = [
        'Bogotá', 'Medellín', 'Cali', 'Barranquilla', 'Cartagena',
        'Bucaramanga', 'Pereira', 'Manizales', 'Cúcuta', 'Ibagué'
    ]
    
    # Crear distribución que favorezca ciudades principales pero sea variable
    base_weights = np.random.dirichlet(np.ones(len(ciudades_principales)) * 2)
    
    # Aplicar factores de población realistas pero con variación
    factores_poblacion = np.array([8.0, 3.5, 2.8, 1.9, 1.2, 1.1, 0.9, 0.8, 0.7, 0.6])
    factores_poblacion = factores_poblacion * np.random.uniform(0.8, 1.2, len(factores_poblacion))
    
    weights = base_weights * factores_poblacion
    weights = weights / weights.sum()
    
    return dict(zip(ciudades_principales, weights))

def guardar_dataset(df, nombre_archivo='ventas_mensuales.csv'):
    """
    Guarda el DataFrame en un archivo CSV
    
    Parámetros:
    -----------
    df : pandas.DataFrame
        DataFrame a guardar
    nombre_archivo : str
        Nombre del archivo CSV de salida
    """

    print("="*60)

    df.to_csv(nombre_archivo, index=False, encoding='utf-8')
    print(f"✓   Dataset guardado como '{nombre_archivo}'")
    print(f"✓   Total de ventas generadas: {len(df)}")
    print(f"✓   Rango de fechas: {df['fecha_compra'].min()} a {df['fecha_compra'].max()}")
    
    # Mostrar información adicional si está disponible
    if 'tendencia_aplicada' in df.columns:
        print(f"✓   Tendencia aplicada: {df['tendencia_aplicada'].iloc[0]}")
    if 'nivel_varianza' in df.columns:
        print(f"✓   Nivel de varianza: {df['nivel_varianza'].iloc[0]}")

    print("="*60)