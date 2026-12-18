SELECT *
FROM {{ ref('fct_weather_measurements') }}
WHERE
    station_id IS NULL
    OR (
        temperature IS NULL
        AND humidity IS NULL
        AND pressure IS NULL
        AND wind_speed IS NULL
        AND precipitation IS NULL
    )