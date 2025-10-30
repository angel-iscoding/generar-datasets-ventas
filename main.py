# generar_ventas_ia.py
import os
from generar_ventas_automatico import (
    crear_carpeta_anio, 
    consolidar_ventas_anuales,
    mapear_configuracion,
    mostrar_configuracion_cargada
)
from generar_dataset import generar_datos_ventas, guardar_dataset
from IA_request import generate_sales_analysis, mostrar_resumen_ia, extraer_json_desde_respuesta

def main_ia():
    """
    Función principal que usa la IA para generar ventas anuales
    """
    print("GENERADOR DE VENTAS ANUALES CON INTELIGENCIA ARTIFICIAL")
    print("=" * 60)
    print("Este programa consultará a la IA para generar un análisis")
    print("de ventas realista y crear datasets basados en esa configuración.\n")
    
    try:
        # Solicitar parámetros al usuario
        año = int(input("Ingrese el año para generar las ventas (ej: 2024): "))
        ventas_por_mes = int(input("Ingrese el número de ventas por mes (ej: 1000): "))
        
        if año < 2000 or año > 2100:
            raise ValueError("El año debe estar entre 2000 y 2100")
        
        if ventas_por_mes <= 0:
            raise ValueError("El número de ventas por mes debe ser mayor a 0")
        
        # Preguntar sobre consolidación
        consolidar_input = input("\n¿Consolidar todos los meses en un archivo? (s/n) [s]: ").strip().lower()
        consolidar = consolidar_input != 'n'
        
        # Confirmar generación
        print(f"\n¿ESTÁ SEGURO DE GENERAR {ventas_por_mes * 12:,} VENTAS PARA {año} USANDO IA?")
        confirmacion = input("   Presione ENTER para continuar o 'n' para cancelar: ").strip().lower()
        
        if confirmacion == 'n':
            print("Generación cancelada por el usuario")
            return
        
        # Consultar a la IA
        print(f"\nCONSULTANDO A LA IA PARA CONFIGURACIÓN DE VENTAS...")
        respuesta_ia = generate_sales_analysis()
        
        # Mostrar resumen de la IA
        mostrar_resumen_ia(respuesta_ia)
        
        # Ejecutar generación con configuración de IA
        print(f"\nINICIANDO GENERACIÓN CON CONFIGURACIÓN DE IA...")
        exito = generar_ventas_desde_ia(año, ventas_por_mes, respuesta_ia, consolidar)
        guardar_respuesta_ia(respuesta_ia, año)
        
        if exito:
            print(f"\n✓ PROCESO COMPLETADO EXITOSAMENTE")
            print(f"Resumen:")
            print(f"   - Año: {año}")
            print(f"   - Ventas totales: {ventas_por_mes * 12:,}")
            print(f"   - Configuración generada por IA")
            print(f"   - Archivos generados: 14 (12 meses + resumen + consolidado)")
        
    except ValueError as e:
        print(f"Error en los datos ingresados: {e}")
    except KeyboardInterrupt:
        print(f"\nProceso cancelado por el usuario")
    except Exception as e:
        print(f"Error inesperado: {e}")

def generar_ventas_desde_ia(año, ventas_por_mes, respuesta_ia, consolidar=True):
    """
    Genera ventas anuales automáticamente basado en la respuesta de la IA
    
    Parámetros:
    -----------
    año : int
        Año para generar las ventas
    ventas_por_mes : int
        Número de ventas por mes
    respuesta_ia : str
        Respuesta completa de la IA con configuración
    consolidar : bool
        Si se debe consolidar todos los meses en un archivo único
    """
    # Extraer configuración del JSON de la IA
    configuracion_json = extraer_json_desde_respuesta(respuesta_ia)
    
    if configuracion_json is None:
        print("No se pudo obtener la configuración de la IA")
        return False
    
    # Mapear configuración a nombres reales
    configuracion_mapeada = mapear_configuracion(configuracion_json)
    
    if not configuracion_mapeada or len(configuracion_mapeada) != 12:
        print("Error: Configuración incompleta. Se necesitan 12 meses.")
        return False
    
    # Mostrar configuración cargada
    mostrar_configuracion_cargada(configuracion_mapeada)
    
    # Crear carpeta para el año
    carpeta = crear_carpeta_anio(año)
    
    # Diccionario para almacenar resumen anual
    resumen_anual = []
    
    print(f"\n{'='*60}")
    print(f"GENERANDO DATASETS CON CONFIGURACIÓN DE IA PARA {año}")
    print(f"{'='*60}")
    
    # Generar datos para cada mes según configuración de IA
    for mes in range(1, 13):
        config = configuracion_mapeada[mes]
        tendencia = config['tendencia']
        varianza = config['varianza']
        
        
        print("="*60)
        print(f"Procesando mes {mes}/12...")
        
        # Generar dataset del mes
        df_mes = generar_datos_ventas(
            mes=mes,
            año=año,
            tendencia=tendencia,
            num_ventas=ventas_por_mes,
            varianza=varianza
        )
        
        # Guardar archivo individual del mes
        nombre_archivo = f"ventas_{mes:02d}_{año}_{tendencia}_{varianza}_IA.csv"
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
        
        print(f"Generación del mes {mes} completado")
        print("="*60)
    
    # Consolidar si se solicita
    if consolidar:
        print(f"\nConsolidando archivos...")
        consolidar_ventas_anuales(carpeta, año)
    
    print(f"\n✓ ¡Generación con IA completada exitosamente!")
    print(f"Todos los archivos guardados en: '{carpeta}'")
    
    return True

def generar_multiple_anios_ia():
    """
    Función para generar múltiples años usando IA
    """
    print("\nGENERACIÓN DE MÚLTIPLES AÑOS CON IA")
    print("Esta función genera datasets para varios años usando IA")
    
    try:
        año_inicio = int(input("Año inicial (ej: 2023): "))
        año_fin = int(input("Año final (ej: 2025): "))
        ventas_por_mes = int(input("Ventas por mes (ej: 500): "))
        
        if año_inicio > año_fin:
            raise ValueError("El año inicial debe ser menor o igual al año final")
        
        confirmacion = input(f"\nGenerar {año_fin - año_inicio + 1} años ({ventas_por_mes * 12:,} ventas/año) con IA? (s/n): ")
        if confirmacion.lower() != 's':
            return
        
        for año in range(año_inicio, año_fin + 1):
            # Generar para cada año (misma configuración de IA para todos)
            print(f"\nCONSULTANDO A LA IA PARA CONFIGURACIÓN DEL AÑO {año}")
            respuesta_ia = generate_sales_analysis()
            mostrar_resumen_ia(respuesta_ia)

            generar_ventas_desde_ia(año, ventas_por_mes, respuesta_ia, consolidar=True)
            guardar_respuesta_ia(respuesta_ia, año)
        
        print(f"\nGENERACIÓN DE {año_fin - año_inicio + 1} AÑOS CON IA COMPLETADA")
        
    except Exception as e:
        print(f"Error: {e}")
    

def guardar_respuesta_ia(ruta, respuesta_ia, año):
    """
    Guarda la respuesta completa de la IA en un archivo para referencia
    
    Parámetros:
    -----------
    respuesta_ia : str
        Respuesta completa de la IA
    año : int
        Año de referencia
    """
    nombre_archivo = f"configuracion_ia_{año}.txt"
    try:
        with open((ruta + nombre_archivo), 'w', encoding='utf-8') as archivo:
            archivo.write("CONFIGURACIÓN GENERADA POR IA\n")
            archivo.write("=" * 50 + "\n")
            archivo.write(respuesta_ia)
        print(f"Configuración de IA guardada en: {nombre_archivo}")
    except Exception as e:
        print(f"No se pudo guardar la configuración de IA: {e}")

if __name__ == "__main__":
    print("GENERADOR DE VENTAS CON INTELIGENCIA ARTIFICIAL")
    print("1. Generar un año específico con IA")
    print("2. Generar múltiples años con IA")
    
    opcion = input("\nSeleccione opción (1/2) [1]: ").strip()
    
    if opcion == "2":
        generar_multiple_anios_ia()
    else:
        main_ia()