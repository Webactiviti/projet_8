-- Échoue si le point de rosée dépasse strictement la température mesurée
SELECT
    station_id,
    temperature,
    dew_point
FROM {{ ref('fct_weather_measurements') }}
WHERE
    temperature IS NOT NULL
    AND dew_point IS NOT NULL
    AND dew_point > temperature