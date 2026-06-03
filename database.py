import psycopg2
from psycopg2.extras import RealDictCursor

# The structural credentials to open our local database gateway
DB_CONFIG = {
    "dbname": "logistics_db",
    "user": "postgres",
    "password": "130625",
    "host": "localhost",
    "port": "5432"
}

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)