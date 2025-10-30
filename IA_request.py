# IA_request.py
import os
import json
import re
from openai import OpenAI

def mostrar_resumen_ia(respuesta_ia):
    """
    Muestra el resumen generado por la IA de forma legible
    """
    # Separar el resumen del JSON
    lineas = respuesta_ia.split('\n')
    resumen = []
    
    for linea in lineas:
        if linea.strip().startswith('[') or linea.strip().startswith('{'):
            break
        if linea.strip() and not linea.strip().startswith('```'):
            resumen.append(linea)
    
    return resumen

def extraer_json_desde_respuesta(respuesta_ia):
    """
    Extrae el JSON de la respuesta de la IA que contiene el resumen y la configuración
    
    Parámetros:
    -----------
    respuesta_ia : str
        Respuesta completa de la IA con resumen y JSON
    
    Retorna:
    --------
    list
        Lista de diccionarios con configuración por mes
    """
    try:
        # Buscar el JSON en la respuesta usando expresiones regulares
        patron_json = r'\[.*\]'
        coincidencia = re.search(patron_json, respuesta_ia, re.DOTALL)
        
        if coincidencia:
            json_str = coincidencia.group(0)
            configuracion = json.loads(json_str)
            return configuracion
        else:
            return None
            
    except json.JSONDecodeError as e:
        return None
    except Exception as e:
        return None

def generate_sales_analysis(api_key: str = None, base_url: str = "https://api.deepseek.com") -> str:
    """
    Genera un análisis de ventas anual usando IA con prompts predefinidos
    
    Args:
        api_key (str, optional): API key para DeepSeek. Por defecto usa la variable de entorno DEEPSEEK_API_KEY
        base_url (str, optional): URL base de la API
    
    Returns:
        str: Respuesta de la IA con el resumen y JSON de tendencias
    """
    # Configuración por defecto del prompt
    content_system = """
    Eres un analista de ventas. Imagina el rendimiento anual de una empresa colombiana de tecnología ficticia y genera un resumen breve de las ventas. Luego, para cada mes (1-12), asigna un código de tendencia (1-8) y varianza (1-3) basado en el resumen.

    Tendencias:
    1: muy_alta
    2: alta
    3: estandar
    4: baja
    5: muy_baja
    6: estacional_alta
    7: promocional
    8: crecimiento

    Varianza:
    1: baja
    2: media
    3: alta

    Responde solo con el resumen y un JSON en formato: [{"month":1,"tendency":1,"variance":1}, ...]
    """
    content_user = "Genera el resumen y el JSON para el año."

    # Usar API key proporcionada o variable de entorno
    if api_key is None:
        api_key = os.getenv("DEEPSEEK_API_KEY", "sk-4837ae052f214b5489d17488965d55ce")

    client = OpenAI(api_key=api_key, base_url=base_url)

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": content_system},
            {"role": "user", "content": content_user},
        ],
        stream=False
    )
    
    return response.choices[0].message.content

# Ejemplo de uso
if __name__ == "__main__":
    resultado = generate_sales_analysis()
    print(mostrar_resumen_ia(resultado))
    print(extraer_json_desde_respuesta(resultado))
