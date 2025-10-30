import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

# Configuración de la base de datos (modifica con tus credenciales)
DB_CONFIG = {
    "host": "localhost",
    "database": "tu_base_de_datos",
    "user": "tu_usuario",
    "password": "tu_contraseña",
    "port": 5432
}

# Ruta al archivo CSV
CSV_FILE = "ruta/a/tu/archivo.csv"

# 1. Leer el CSV con pandas
df = pd.read_csv(CSV_FILE)

# 2. Conectar a PostgreSQL
conn = psycopg2.connect(**DB_CONFIG)
cursor = conn.cursor()

# 3. Definir la consulta de inserción (ajusta el nombre de la tabla y columnas)
table_name = "tu_tabla"
columns = list(df.columns)  # Usa los mismos nombres que en la tabla PostgreSQL
query = f"""
    INSERT INTO {table_name} ({', '.join(columns)})
    VALUES %s
"""

# 4. Convertir DataFrame a lista de tuplas
data_tuples = [tuple(row) for row in df.to_numpy()]

# 5. Ejecutar la inserción masiva
try:
    execute_values(cursor, query, data_tuples)
    conn.commit()
    print("Datos insertados correctamente.")
except Exception as e:
    conn.rollback()
    print(f"Error: {e}")
finally:
    cursor.close()
    conn.close()