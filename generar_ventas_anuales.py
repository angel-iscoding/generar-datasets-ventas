import os
import pandas as pd
from generar_dataset import generar_datos_ventas, guardar_dataset, PARAMETROS_TENDENCIA

def crear_carpeta_anio(año):
    """
    Crea una carpeta para almacenar los archivos del año si no existe
    """
    nombre_carpeta = f"ventas_{año}"
    if not os.path.exists(nombre_carpeta):
        os.makedirs(nombre_carpeta)
        print(f"✓ Carpeta '{nombre_carpeta}' creada exitosamente")
    else:
        print(f"✓ Carpeta '{nombre_carpeta}' ya existe")
    
    return nombre_carpeta

def obtener_tendencia_mes(mes):
    """
    Solicita al usuario la tendencia para un mes específico con menú dinámico
    """
    meses = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    
    tendencias = list(PARAMETROS_TENDENCIA.keys())
    
    while True:
        print(f"\nCONFIGURACIÓN PARA {meses[mes].upper()} ---")
        
        # Mostrar menú de tendencias
        mostrar_menu_tendencias()
        
        opcion = input(f"Seleccione la tendencia (1-{len(tendencias)}) o ingrese el nombre: ").strip().lower()
        
        # Opción por número
        if opcion.isdigit():
            opcion_num = int(opcion)
            if 1 <= opcion_num <= len(tendencias):
                return tendencias[opcion_num - 1]
        
        # Opción por nombre
        if opcion in tendencias:
            return opcion
        
        # Opción por nombre sin underscores
        opcion_sin_underscore = opcion.replace(' ', '_')
        if opcion_sin_underscore in tendencias:
            return opcion_sin_underscore
        
        # Buscar coincidencias parciales
        coincidencias = [t for t in tendencias if opcion in t.lower() or opcion.replace(' ', '_') in t]
        if len(coincidencias) == 1:
            return coincidencias[0]
        elif len(coincidencias) > 1:
            print(f"Múltiples coincidencias: {', '.join(coincidencias)}")
            continue
        
        print(f"Opción inválida. Por favor seleccione un número (1-{len(tendencias)}) o ingrese el nombre de la tendencia.")

def mostrar_menu_tendencias():
    """
    Muestra un menú dinámico con todas las tendencias disponibles
    """
    print("\nOPCIONES DE TENDENCIA DISPONIBLES:")
    print("=" * 60)
    
    tendencias = list(PARAMETROS_TENDENCIA.keys())
    
    for i, tendencia in enumerate(tendencias, 1):
        params = PARAMETROS_TENDENCIA[tendencia]
        print(f"{params['color']} {i:2d}. {tendencia:<15} | Media: ${params['media']:>8,} | {params['descripcion']}")
    
    print("=" * 60)
    return tendencias

def generar_ventas_anuales():
    """
    Función principal que genera ventas para todo un año - VERSIÓN MEJORADA
    """
    print("=== GENERADOR DE VENTAS ANUALES ===")
    print("Este programa generará datasets de ventas para los 12 meses del año")
    
    try:
        # Solicitar parámetros base al usuario
        año = int(input("Ingrese el año para generar las ventas (ej: 2024): "))
        ventas_por_mes = int(input("Ingrese el número de ventas a generar por mes (ej: 100): "))
        
        if año < 2000 or año > 2100:
            raise ValueError("El año debe estar entre 2000 y 2100")
        
        if ventas_por_mes <= 0:
            raise ValueError("El número de ventas por mes debe ser mayor a 0")
        
        # Crear carpeta para el año
        carpeta = crear_carpeta_anio(año)
        
        # Diccionario para almacenar resumen anual
        resumen_anual = []
        
        print(f"\n{'='*60}")
        print(f"GENERANDO DATASETS PARA EL AÑO {año}")
        print(f"CONFIGURACIÓN: Tendencia y Varianza individual por mes")
        print(f"{'='*60}")
        
        # Generar datos para cada mes
        for mes in range(1, 13):
            print(f"\nProcesando mes {mes}/12...")
            
            # Obtener tendencia Y varianza para el mes actual
            tendencia, varianza = obtener_configuracion_mes(mes)
            
            print(f"Configuración mes {mes}: Tendencia={tendencia}, Varianza={varianza}")
            
            # Generar dataset del mes con varianza específica
            df_mes = generar_datos_ventas(
                mes=mes,
                año=año,
                tendencia=tendencia,
                num_ventas=ventas_por_mes,
                varianza=varianza
            )
            
            # Guardar archivo individual del mes
            nombre_archivo = f"ventas_{mes:02d}_{año}_{tendencia}_{varianza}.csv"
            ruta_completa = os.path.join(carpeta, nombre_archivo)
            guardar_dataset(df_mes, ruta_completa)
            
            # Agregar al resumen anual
            resumen_anual.append({
                'mes': mes,
                'tendencia': tendencia,
                'varianza': varianza,
                'ventas_generadas': len(df_mes),
                'monto_promedio': df_mes['monto'].mean(),
                'monto_total': df_mes['monto'].sum(),
                'desviacion_estandar': df_mes['monto'].std(),
                'archivo': nombre_archivo
            })
            
            print(f"Mes {mes} completado - Tendencia: {tendencia} - Varianza: {varianza}")
        
        print(f"\n✓ ¡Generación completada exitosamente!")
        print(f"Todos los archivos se guardaron en la carpeta: '{carpeta}'")
        
    except ValueError as e:
        print(f"Error en los datos ingresados: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")

def consolidar_ventas_anuales(carpeta, año):
    """
    Opcional: Consolida todos los meses en un solo archivo CSV
    
    Parámetros:
    -----------
    carpeta : str
        Carpeta donde están los archivos mensuales
    año : int
        Año a consolidar
    """
    try:
        # Leer todos los archivos CSV de la carpeta (excluyendo resumen y consolidado)
        archivos_mensuales = [f for f in os.listdir(carpeta) 
                             if f.startswith('ventas_') and f.endswith('.csv')
                             and 'resumen' not in f and 'consolidado' not in f]
        
        if not archivos_mensuales:
            print("No se encontraron archivos mensuales para consolidar")
            return
        
        dataframes = []
        for archivo in archivos_mensuales:
            ruta_archivo = os.path.join(carpeta, archivo)
            df = pd.read_csv(ruta_archivo)
            dataframes.append(df)
        
        # Consolidar todos los DataFrames
        df_consolidado = pd.concat(dataframes, ignore_index=True)
        
        # Guardar archivo consolidado
        archivo_consolidado = os.path.join(carpeta, f"ventas_consolidadas_{año}.csv")
        df_consolidado.to_csv(archivo_consolidado, index=False, encoding='utf-8')
        
        print(f"Archivo consolidado creado: {archivo_consolidado}")
        print(f"   - Total de registros: {len(df_consolidado):,}")
        print(f"   - Rango de fechas: {df_consolidado['fecha_compra'].min()} a {df_consolidado['fecha_compra'].max()}")
        
    except Exception as e:
        print(f"Error al consolidar archivos: {e}")

def obtener_configuracion_mes(mes):
    """
    Solicita al usuario la tendencia Y varianza para un mes específico
    """
    meses = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto",
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    
    tendencias = list(PARAMETROS_TENDENCIA.keys())
    
    while True:
        print(f"\nCONFIGURACIÓN PARA {meses[mes].upper()} ---")
        
        # Mostrar menú de tendencias
        mostrar_menu_tendencias()
        
        # Obtener tendencia
        opcion_tendencia = input(f"Seleccione la tendencia (1-{len(tendencias)}) o ingrese el nombre: ").strip().lower()
        
        tendencia = None
        # Procesar tendencia
        if opcion_tendencia.isdigit():
            opcion_num = int(opcion_tendencia)
            if 1 <= opcion_num <= len(tendencias):
                tendencia = tendencias[opcion_num - 1]
        elif opcion_tendencia in tendencias:
            tendencia = opcion_tendencia
        else:
            opcion_sin_underscore = opcion_tendencia.replace(' ', '_')
            if opcion_sin_underscore in tendencias:
                tendencia = opcion_sin_underscore
            else:
                coincidencias = [t for t in tendencias if opcion_tendencia in t.lower() or opcion_tendencia.replace(' ', '_') in t]
                if len(coincidencias) == 1:
                    tendencia = coincidencias[0]
                elif len(coincidencias) > 1:
                    print(f"Múltiples coincidencias: {', '.join(coincidencias)}")
                    continue
        
        if tendencia is None:
            print(f"Tendencia inválida. Por favor seleccione un número (1-{len(tendencias)}) o ingrese el nombre.")
            continue
        
        # Obtener varianza para este mes específico
        print(f"\nCONFIGURACIÓN DE VARIANZA PARA {meses[mes].upper()}:")
        varianza = obtener_nivel_varianza()
        
        return tendencia, varianza

def obtener_nivel_varianza(mensaje_personalizado=None):
    """
    Pregunta al usuario el nivel de varianza deseado
    """
    if mensaje_personalizado:
        print(mensaje_personalizado)
    else:
        print("\nNIVEL DE VARIANZA EN LOS DATOS:")
    
    print("1. Baja - Datos más consistentes y predecibles")
    print("2. Media - Balance entre consistencia y variabilidad")
    print("3. Alta - Datos más diversos y realistas")
    
    while True:
        opcion = input("Seleccione el nivel de varianza (1-3) [por defecto: Media]: ").strip()
        
        if opcion == '':
            return 'media'
        elif opcion == '1':
            return 'baja'
        elif opcion == '2':
            return 'media'
        elif opcion == '3':
            return 'alta'
        else:
            print("Opción inválida. Por favor seleccione 1, 2 o 3.")

if __name__ == "__main__":
    generar_ventas_anuales()
    
    # Opcional: Preguntar si desea consolidar
    consolidar = input("\n¿Desea consolidar todos los meses en un solo archivo? (s/n): ").lower()
    if consolidar == 's':
        año = int(input("Ingrese el año a consolidar: "))
        carpeta = f"ventas_{año}"
        if os.path.exists(carpeta):
            consolidar_ventas_anuales(carpeta, año)
        else:
            print(f"No existe la carpeta '{carpeta}'")