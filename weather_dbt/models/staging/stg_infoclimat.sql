-- models/stg_infoclimat.sql
SELECT
    _airbyte_extracted_at AS extracted_at,
    
    -- Récupération de l'identifiant de la station depuis la clé du dictionnaire hourly
    station_key.key AS station_id,
    
    -- Extraction et typage des champs météo horaires
    (record.value ->> 'temperature')::numeric AS temperature,
    (record.value ->> 'pression')::numeric AS pression,
    (record.value ->> 'humidite')::numeric AS humidite,
    (record.value ->> 'point_de_rosee')::numeric AS point_de_rosee,
    (record.value ->> 'vent_moyen')::numeric AS vent_moyen,
    (record.value ->> 'vent_rafales')::numeric AS vent_rafales,
    (record.value ->> 'vent_direction')::numeric AS vent_direction,
    (record.value ->> 'pluie_1h')::numeric AS pluie_1h,
    (record.value ->> 'pluie_3h')::numeric AS pluie_3h

FROM {{ source('infoclimat', 'infoclimat') }}

-- Parcourt les clés du dictionnaire 'hourly' (les codes des stations)
CROSS JOIN LATERAL jsonb_each(hourly) AS station_key(key, value)


CROSS JOIN LATERAL jsonb_array_elements(station_key.value) AS record(value)

-- Correction requete aprés DBT test
WHERE
    station_key.key IS NOT NULL
    AND NOT (
        (record.value ->> 'temperature')::numeric IS NULL
        AND (record.value ->> 'humidite')::numeric IS NULL
        AND (record.value ->> 'pression')::numeric IS NULL
        AND (record.value ->> 'vent_moyen')::numeric IS NULL
        AND (record.value ->> 'pluie_1h')::numeric IS NULL
    )
