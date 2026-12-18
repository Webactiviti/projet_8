import psycopg2
import os
from pathlib import Path
from dotenv import load_dotenv

# Chargement des identifiants depuis .env (à la racine ou dans weather_dbt)
for env_candidate in [Path(".env"), Path("weather_dbt/.env")]:
    if env_candidate.exists():
        load_dotenv(env_candidate)
        break

db_name = os.getenv("POSTGRES_DB", "data_weather")
db_user = os.getenv("POSTGRES_USER", "postgres")
db_password = os.getenv("POSTGRES_PASSWORD", "")
db_host = os.getenv("POSTGRES_HOST", "localhost")
db_port = os.getenv("POSTGRES_PORT", "5433")

# Configuration de connexion 
DB_CONFIG = {
    "host": db_host,          # ou l'IP de votre serveur postgres
    "database": db_name,     # nom de votre base de données
    "user": db_user,       # nom de l'utilisateur Airbyte
    "password": db_password, # mot de passe
    "port": 5433
}

SCHEMA_NAME = "public"            # Le schéma visé 

try:
    print("1. Tentative de connexion au serveur PostgreSQL...")
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()
    print("✅ Connexion réussie !\n")

    print(f"Vérification du privilège USAGE sur le schéma '{SCHEMA_NAME}'...")
    cursor.execute(f"SELECT has_schema_privilege('{DB_CONFIG['user']}', '{SCHEMA_NAME}', 'USAGE');")
    has_usage = cursor.fetchone()[0]
    
    if has_usage:
        print(f"✅ L'utilisateur '{DB_CONFIG['user']}' a bien le droit d'utiliser (USAGE) le schéma '{SCHEMA_NAME}'.")
    else:
        print(f"❌ ERREUR : L'utilisateur n'a PAS le privilège USAGE sur le schéma '{SCHEMA_NAME}'.")
        print(f"   Exécutez : GRANT USAGE ON SCHEMA {SCHEMA_NAME} TO {DB_CONFIG['user']};")

    print(f"\n3. Vérification des tables visibles dans le schéma '{SCHEMA_NAME}'...")
    cursor.execute(f"""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = '{SCHEMA_NAME}';
    """)
    tables = cursor.fetchall()
    
    if tables:
        print(f"✅ Tables trouvées ({len(tables)}) : {[t[0] for t in tables]}")
    else:
        print(f"⚠️ Aucune table n'est visible pour cet utilisateur dans le schéma '{SCHEMA_NAME}'.")
        print("   (C'est normal si la base est vide et que vous configurez une destination, mais cela déclenche l'erreur Airbyte si vous configurez une Source).")

    cursor.close()
    conn.close()

except Exception as e:
    print(f"\n❌ ERREUR CRITIQUE de connexion : {e}")
