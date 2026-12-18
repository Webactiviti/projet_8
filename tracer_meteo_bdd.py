import os
from pathlib import Path
from dotenv import load_dotenv
import matplotlib.pyplot as plt
import pandas as pd
import psycopg2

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

    # Requête SQL sur les tables nettoyées de marts
    requete = """
    SELECT
        f.station_id,
        COALESCE(d.station_name, f.station_id) AS station_name,
        COALESCE(d.source_type, 'inconnu') AS source_type,
        f.temperature,
        f.humidity,
        f.pressure,
        f.wind_speed,
        f.wind_gust,
        f.dew_point,
        f.precipitation
    FROM public.fct_weather_measurements f
    LEFT JOIN public.dim_weather_stations d
        ON f.station_id = d.station_id
    WHERE f.station_id IS NOT NULL
    """

    df = pd.read_sql_query(requete, conn)


    print(f"Nombre total de lignes nettoyées : {len(df)}")
    print(
        df.groupby(["station_id", "station_name"])[
            ["temperature", "humidity", "wind_speed", "precipitation"]
        ].agg(["count", "mean", "min", "max"])
    )

    # 4. Graphique : Température moyenne par station (avec min/max ou comparaison)
    stats_station = (
        df.groupby("station_name")[["temperature", "humidity", "wind_speed"]]
        .mean(numeric_only=True)
        .dropna(how="all")
    )

    fig, axes = plt.subplots(1, 3, figsize=(14, 5))

    stats_station["temperature"].plot(
        kind="bar", ax=axes[0], color="#3498db", edgecolor="black", linewidth=0.6
    )
    axes[0].set_title("Température moyenne (°C)")
    axes[0].set_ylabel("°C")
    axes[0].grid(axis="y", linestyle="--", alpha=0.5)
    axes[0].tick_params(axis="x", rotation=25)

    stats_station["humidity"].plot(
        kind="bar", ax=axes[1], color="#2ecc71", edgecolor="black", linewidth=0.6
    )
    axes[1].set_title("Humidité moyenne (%)")
    axes[1].set_ylabel("%")
    axes[1].grid(axis="y", linestyle="--", alpha=0.5)
    axes[1].tick_params(axis="x", rotation=25)

    stats_station["wind_speed"].plot(
        kind="bar", ax=axes[2], color="#e67e22", edgecolor="black", linewidth=0.6
    )
    axes[2].set_title("Vent moyen (km/h)")
    axes[2].set_ylabel("km/h")
    axes[2].grid(axis="y", linestyle="--", alpha=0.5)
    axes[2].tick_params(axis="x", rotation=25)

    plt.suptitle(
        "Données météo nettoyées par station (fct_weather_measurements)",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout()

    sortie = Path("test_archives/meteo_nettoyee_marts.png")
    sortie.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(sortie, dpi=150, bbox_inches="tight")
    plt.show()
    print(f"Graphique enregistré dans : {sortie}")
    cursor.close()
    conn.close()

except Exception as e:
    print(f"\n❌ ERREUR CRITIQUE de connexion : {e}")
