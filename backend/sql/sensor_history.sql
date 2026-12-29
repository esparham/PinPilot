-- name: store_sample_delete
DELETE FROM sensor_samples WHERE device_id=? AND port=?
                      AND bucket>=? AND bucket<? AND interval_seconds IS NULL

-- name: store_sample_insert
INSERT INTO sensor_samples(device_id, port, bucket, at, value, unit, interval_seconds, json_value)
                  VALUES(?,?,?,?,?,?,?,?)
                  ON CONFLICT(device_id, port, bucket) DO UPDATE SET at=excluded.at,
                  value=excluded.value, unit=excluded.unit, json_value=excluded.json_value,
                  interval_seconds=COALESCE(excluded.interval_seconds, sensor_samples.interval_seconds)

-- name: recordings_select
SELECT device_id, port FROM sensor_recording WHERE enabled=1

-- name: sampling_intervals_select
SELECT device_id, port, interval_seconds, use_polling_interval FROM sensor_recording WHERE enabled=1

-- name: history_select
SELECT enabled, interval_seconds, use_polling_interval, cleared_at FROM sensor_recording WHERE device_id=? AND port=?

-- name: raw_page
SELECT id, at FROM sensor_samples
WHERE device_id=:device AND port=:port AND at BETWEEN :start AND MIN(:end,:before_at)
  AND (at,id) < (:before_at,:before_id)
ORDER BY at DESC,id DESC LIMIT 26

-- name: page_values
SELECT id,at,value,unit,interval_seconds,json_value,bucket IS NULL AND interval_seconds IS NULL AS published
FROM sensor_samples WHERE id IN (SELECT value FROM json_each(?)) ORDER BY at,id

-- name: chart_resolution
SELECT
    (SELECT at FROM sensor_samples
     WHERE device_id=:device AND port=:port AND at BETWEEN :start AND :end
       AND json_value IS NULL ORDER BY at LIMIT 1) AS first_at,
    (SELECT at FROM sensor_samples
     WHERE device_id=:device AND port=:port AND at BETWEEN :start AND :end
       AND json_value IS NULL ORDER BY at DESC LIMIT 1) AS last_at,
    EXISTS(SELECT 1 FROM sensor_samples
           WHERE device_id=:device AND port=:port AND at BETWEEN :start AND :end
             AND json_value IS NULL LIMIT 1 OFFSET :capacity) AS dense

-- name: chart_raw
SELECT id,at,value,unit,interval_seconds,bucket IS NULL AND interval_seconds IS NULL AS published
FROM sensor_samples
WHERE device_id=:device AND port=:port AND at BETWEEN :start AND :end AND json_value IS NULL
ORDER BY at,id LIMIT :capacity

-- name: chart
-- Each epoch-aligned bucket contributes its endpoints and its actual extrema.
WITH RECURSIVE buckets(lo) AS (
    SELECT :first
    UNION ALL SELECT lo+:width FROM buckets WHERE lo+:width <= :end
), bounds AS (
    SELECT MAX(:start,lo) AS lo,lo+:width AS hi FROM buckets
), points AS (
    SELECT (SELECT id FROM sensor_samples
            WHERE device_id=:device AND port=:port AND at>=lo AND at<hi AND at<=:end
              AND json_value IS NULL ORDER BY at,id LIMIT 1) FROM bounds
    UNION
    SELECT (SELECT id FROM sensor_samples
            WHERE device_id=:device AND port=:port AND at>=lo AND at<hi AND at<=:end
              AND json_value IS NULL ORDER BY at DESC,id DESC LIMIT 1) FROM bounds
    UNION
    SELECT (SELECT id FROM sensor_samples
            WHERE device_id=:device AND port=:port AND at>=lo AND at<hi AND at<=:end
              AND json_value IS NULL ORDER BY value,at,id LIMIT 1) FROM bounds
    UNION
    SELECT (SELECT id FROM sensor_samples
            WHERE device_id=:device AND port=:port AND at>=lo AND at<hi AND at<=:end
              AND json_value IS NULL ORDER BY value DESC,at,id LIMIT 1) FROM bounds
)
SELECT id,at,value,unit,interval_seconds,bucket IS NULL AND interval_seconds IS NULL AS published
FROM sensor_samples WHERE id IN (SELECT * FROM points) ORDER BY at,id

-- name: configure_insert
INSERT INTO sensor_recording(device_id, port, enabled, interval_seconds, use_polling_interval)
                                VALUES (?, ?, ?, COALESCE(?, ?), COALESCE(?, ?))
                                ON CONFLICT(device_id, port) DO UPDATE SET enabled=excluded.enabled,
                                interval_seconds=COALESCE(?, sensor_recording.interval_seconds),
                                use_polling_interval=COALESCE(?, sensor_recording.use_polling_interval)
                                RETURNING interval_seconds, use_polling_interval

-- name: delete_readings_update
INSERT INTO sensor_recording(device_id,port,enabled,use_polling_interval,cleared_at)
VALUES(?,?,0,?,?) ON CONFLICT(device_id,port) DO UPDATE SET cleared_at=excluded.cleared_at

-- name: delete_readings_delete
DELETE FROM sensor_samples WHERE device_id=? AND port=?

-- name: publish_begin
BEGIN IMMEDIATE

-- name: publish_select
SELECT port FROM sensor_recording WHERE device_id=? AND enabled=1

-- name: poll_delete
DELETE FROM sensor_samples WHERE at<?

-- name: poll_select
SELECT r.device_id,r.port,r.interval_seconds,r.cleared_at,r.use_polling_interval
                    FROM sensor_recording r WHERE r.enabled=1 AND (r.use_polling_interval=1 OR NOT EXISTS (
                        SELECT 1 FROM sensor_samples s WHERE s.device_id=r.device_id AND s.port=r.port
                        AND s.bucket BETWEEN CAST(? - r.interval_seconds AS INTEGER) AND ?
                        AND s.at > ? - r.interval_seconds AND s.at <= ?))

-- name: previous_select
SELECT at FROM sensor_samples
                                         WHERE device_id=? AND port=? AND interval_seconds IS NOT NULL
                                         ORDER BY at DESC LIMIT 1
