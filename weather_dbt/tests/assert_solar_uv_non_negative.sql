SELECT
    station_id,
    uv_index,
    solar_radiation
FROM {{ ref('fct_weather_measurements') }}
WHERE
    (uv_index IS NOT NULL AND uv_index < 0)
    OR (solar_radiation IS NOT NULL AND solar_radiation < 0)