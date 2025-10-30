import os
import json
import pandas as pd
from generar_ventas_anuales import (
    crear_carpeta_anio, 
    consolidar_ventas_anuales
)
from generar_dataset import generar_datos_ventas, guardar_dataset, PARAMETROS_TENDENCIA

def cargar_configuracion_desde_json(ruta_archivo='anwser.json'):
    """
    Carga la configuración de tendencias y varianzas desde un archivo JSON
    
    Parámetros:
    -----------
    ruta_archivo : str
        Ruta del archivo JSON de configuración
    
    Retorna:
    --------
    dict
        Diccionario con la configuración por mes
    """
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            configuracion = json.load(archivo)
        
        print(f"Configuración cargada desde: {ruta_archivo}")
        return configuracion
    
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo {ruta_archivo}")
        return None
    except json.JSONDecodeError:
        print(f"Error: El archivo {ruta_archivo} no tiene formato JSON válido")
        return None

def mapear_configuracion(configuracion_json):
    """
    Mapea los números de tendencia y varianza a sus valores reales
    
    Parámetros:
    -----------
    configuracion_json : list
        Lista de diccionarios con configuración por mes
    
    Retorna:
    --------
    dict
        Diccionario con configuración mapeada por mes
    """
    # Mapeo de números a nombres de tendencia
    tendencias = list(PARAMETROS_TENDENCIA.keys())
    mapeo_tendencias = {i+1: tendencia for i, tendencia in enumerate(tendencias)}
    
    # Mapeo de números a niveles de varianza
    mapeo_varianzas = {
        1: 'baja',
        2: 'media', 
        3: 'alta'
    }
    
    configuracion_mapeada = {}
    
    for config_mes in configuracion_json:
        mes = config_mes['month']
        tendencia_num = config_mes['tendency']
        varianza_num = config_mes['variance']
        
        # Validar y mapear
        if tendencia_num not in mapeo_tendencias:
            print(f"Error: Tendencia {tendencia_num} no válida para mes {mes}")
            continue
        
        if varianza_num not in mapeo_varianzas:
            print(f"Error: Varianza {varianza_num} no válida para mes {mes}")
            continue
        
        configuracion_mapeada[mes] = {
            'tendencia': mapeo_tendencias[tendencia_num],
            'varianza': mapeo_varianzas[varianza_num]
        }
    
    return configuracion_mapeada

def mostrar_configuracion_cargada(configuracion_mapeada):
    """
    Muestra la configuración cargada en formato legible
    """
    meses = {
        1: "Enero", 2: "Febrero", 3: "Marzo", 4: "Abril",
        5: "Mayo", 6: "Junio", 7: "Julio", 8: "Agosto", 
        9: "Septiembre", 10: "Octubre", 11: "Noviembre", 12: "Diciembre"
    }
    
    print("\nCONFIGURACIÓN CARGADA:")
    print("=" * 70)
    print(f"{'Mes':<12} | {'Tendencia':<15} | {'Varianza':<10} | {'Media Esperada':<15}")
    print("-" * 70)
    
    for mes in range(1, 13):
        if mes in configuracion_mapeada:
            config = configuracion_mapeada[mes]
            params = PARAMETROS_TENDENCIA[config['tendencia']]
            print(f"{meses[mes]:<12} | {config['tendencia']:<15} | {config['varianza']:<10} | ${params['media']:>12,} COP")
    
    print("=" * 70)

def generar_ventas_automaticas(año, ventas_por_mes, configuracion_mapeada, consolidar=True):
    """
    Genera ventas anuales automáticamente basado en la configuración cargada
    
    Parámetros:
    -----------
    año : int
        Año para generar las ventas
    ventas_por_mes : int
        Número de ventas por mes
    configuracion_mapeada : dict
        Configuración de tendencia y varianza por mes
    consolidar : bool
        Si se debe consolidar todos los meses en un archivo único
    """
    # Validar que tenemos configuración para todos los meses
    meses_faltantes = [mes for mes in range(1, 13) if mes not in configuracion_mapeada]
    if meses_faltantes:
        print(f"Error: Faltan configuraciones para los meses: {meses_faltantes}")
        return False
    
    # Crear carpeta para el año
    carpeta = crear_carpeta_anio(año)
    
    # Diccionario para almacenar resumen anual
    resumen_anual = []
    
    print(f"\n{'='*60}")
    print(f"GENERANDO DATASETS AUTOMÁTICOS PARA {año}")
    print(f"{'='*60}")
    
    # Generar datos para cada mes según configuración
    for mes in range(1, 13):
        config = configuracion_mapeada[mes]
        tendencia = config['tendencia']
        varianza = config['varianza']
        
        print(f"\nProcesando mes {mes}/12 automáticamente...")
        print(f"   Configuración: {tendencia} (varianza: {varianza})")
        
        # Generar dataset del mes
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
        
        print(f"Mes {mes} completado automáticamente")
    
    # Consolidar si se solicita
    if consolidar:
        print(f"\nConsolidando archivos...")
        consolidar_ventas_anuales(carpeta, año)
    
    print(f"\n¡Generación automática completada exitosamente!")
    print(f"Todos los archivos guardados en: '{carpeta}'")
    
    return True

def generar_configuracion_ejemplo():
    """
    Genera un archivo JSON de ejemplo si no existe
    """
    configuracion_ejemplo = [
        {"month": 1, "tendency": 6, "variance": 1},
        {"month": 2, "tendency": 6, "variance": 1},
        {"month": 3, "tendency": 8, "variance": 2},
        {"month": 4, "tendency": 8, "variance": 2},
        {"month": 5, "tendency": 2, "variance": 2},
        {"month": 6, "tendency": 1, "variance": 3},
        {"month": 7, "tendency": 1, "variance": 3},
        {"month": 8, "tendency": 2, "variance": 2},
        {"month": 9, "tendency": 2, "variance": 1},
        {"month": 10, "tendency": 2, "variance": 1},
        {"month": 11, "tendency": 2, "variance": 1},
        {"month": 12, "tendency": 2, "variance": 1}
    ]
    
    with open('configuracion_ejemplo.json', 'w', encoding='utf-8') as archivo:
        json.dump(configuracion_ejemplo, archivo, indent=2, ensure_ascii=False)
    
    print("✅ Archivo de configuración ejemplo creado: 'configuracion_ejemplo.json'")
    return configuracion_ejemplo

def main():
    """
    Función principal del generador automático
    """
    print("GENERADOR AUTOMÁTICO DE VENTAS ANUALES")
    print("=" * 50)
    print("Este programa genera datasets automáticamente basado en")
    print("un archivo JSON de configuración (anwser.json)\n")
    
    # Cargar configuración
    configuracion_json = cargar_configuracion_desde_json()
    
    # Si no existe el archivo, crear uno de ejemplo
    if configuracion_json is None:
        print("\nCreando archivo de configuración de ejemplo...")
        configuracion_json = generar_configuracion_ejemplo()
    
    # Mapear configuración
    configuracion_mapeada = mapear_configuracion(configuracion_json)
    
    if not configuracion_mapeada or len(configuracion_mapeada) != 12:
        print("Error: Configuración incompleta. Se necesitan 12 meses.")
        return
    
    # Mostrar configuración cargada
    mostrar_configuracion_cargada(configuracion_mapeada)
    
    # Solicitar parámetros al usuario
    try:
        año = int(input("\nIngrese el año para generar las ventas (ej: 2024): "))
        ventas_por_mes = int(input("Ingrese el número de ventas por mes (ej: 1000): "))
        
        if año < 2000 or año > 2100:
            raise ValueError("El año debe estar entre 2000 y 2100")
        
        if ventas_por_mes <= 0:
            raise ValueError("El número de ventas por mes debe ser mayor a 0")
        
        # Preguntar sobre consolidación
        consolidar_input = input("\n¿Consolidar todos los meses en un archivo? (s/n) [s]: ").strip().lower()
        consolidar = consolidar_input != 'n'
        
        # Confirmar generación
        print(f"\n¿ESTÁ SEGURO DE GENERAR {ventas_por_mes * 12:,} VENTAS PARA {año}?")
        confirmacion = input("   Presione ENTER para continuar o 'n' para cancelar: ").strip().lower()
        
        if confirmacion == 'n':
            print("Generación cancelada por el usuario")
            return
        
        # Ejecutar generación automática
        print(f"\nINICIANDO GENERACIÓN AUTOMÁTICA...")
        exito = generar_ventas_automaticas(año, ventas_por_mes, configuracion_mapeada, consolidar)
        
        if exito:
            print(f"\nPROCESO COMPLETADO EXITOSAMENTE")
            print(f"Resumen:")
            print(f"   - Año: {año}")
            print(f"   - Ventas totales: {ventas_por_mes * 12:,}")
            print(f"   - Configuración: {len(configuracion_mapeada)} meses")
            print(f"   - Archivos generados: {len(configuracion_mapeada) + 2}")  # +2 por resumen y consolidado
        
    except ValueError as e:
        print(f"Error en los datos ingresados: {e}")
    except KeyboardInterrupt:
        print(f"\nProceso cancelado por el usuario")
    except Exception as e:
        print(f"Error inesperado: {e}")

def generar_multiple_anios():
    """
    Función avanzada para generar múltiples años automáticamente
    """
    print("\nGENERACIÓN DE MÚLTIPLES AÑOS")
    print("Esta función genera datasets para varios años consecutivos")
    
    try:
        # Cargar configuración
        configuracion_json = cargar_configuracion_desde_json()
        if configuracion_json is None:
            return
        
        configuracion_mapeada = mapear_configuracion(configuracion_json)
        
        # Solicitar parámetros
        año_inicio = int(input("Año inicial (ej: 2023): "))
        año_fin = int(input("Año final (ej: 2025): "))
        ventas_por_mes = int(input("Ventas por mes (ej: 500): "))
        
        if año_inicio > año_fin:
            raise ValueError("El año inicial debe ser menor o igual al año final")
        
        confirmacion = input(f"\nGenerar {año_fin - año_inicio + 1} años ({ventas_por_mes * 12:,} ventas/año)? (s/n): ")
        if confirmacion.lower() != 's':
            return
        
        # Generar para cada año
        for año in range(año_inicio, año_fin + 1):
            print(f"\nGENERANDO AÑO {año}...")
            generar_ventas_automaticas(año, ventas_por_mes, configuracion_mapeada, consolidar=True)
        
        print(f"\nGENERACIÓN DE {año_fin - año_inicio + 1} AÑOS COMPLETADA")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print("GENERADOR AUTOMÁTICO DE VENTAS")
    print("1. Generar un año específico")
    print("2. Generar múltiples años")
    
    opcion = input("\nSeleccione opción (1/2) [1]: ").strip()
    
    if opcion == "2":
        generar_multiple_anios()
    else:
        main()