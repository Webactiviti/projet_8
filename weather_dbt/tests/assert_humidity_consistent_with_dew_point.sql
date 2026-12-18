SELECT
    station_id,
    temperature,
    dew_point,
    humidity
FROM {{ ref('fct_weather_measurements') }}
WHERE
    temperature IS NOT NULL
    AND dew_point IS NOT NULL
    AND humidity IS NOT NULL
    AND humidity >= 95
    AND (temperature - dew_point) > 3