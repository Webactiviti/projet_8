SELECT *
FROM {{ ref('fct_weather_measurements') }}
WHERE
    (temperature IS NOT NULL AND (temperature < -30 OR temperature > 50))
    OR (dew_point IS NOT NULL AND (dew_point < -40 OR dew_point > 35))
    OR (humidity IS NOT NULL AND (humidity < 0 OR humidity > 100))
    OR (pressure IS NOT NULL AND (pressure < 870 OR pressure > 1085))
    OR (wind_speed IS NOT NULL AND (wind_speed < 0 OR wind_speed > 250))
    OR (wind_gust IS NOT NULL AND (wind_gust < 0 OR wind_gust > 250))
    OR (precipitation IS NOT NULL AND precipitation < 0)