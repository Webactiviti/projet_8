-- Ce test échoue si au moins une ligne a une rafale (wind_gust)
-- strictement inférieure au vent moyen (wind_speed).
SELECT
    station_id,
    wind_speed,
    wind_gust
FROM {{ ref('fct_weather_measurements') }}
WHERE
    wind_speed IS NOT NULL
    AND wind_gust IS NOT NULL
    AND wind_gust < wind_speed