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
SELECT enabled, interval_seconds, use_polling_interval FROM sensor_recording WHERE device_id=? AND port=?

-- name: history_select_2
SELECT id,at,value,unit,interval_seconds,json_value,bucket IS NULL AND interval_seconds IS NULL AS published
                   FROM sensor_samples WHERE device_id=? AND port=? AND at BETWEEN ? AND ? ORDER BY at,id

-- name: configure_insert
INSERT INTO sensor_recording(device_id, port, enabled, interval_seconds, use_polling_interval)
                                VALUES (?, ?, ?, COALESCE(?, ?), COALESCE(?, ?))
                                ON CONFLICT(device_id, port) DO UPDATE SET enabled=excluded.enabled,
                                interval_seconds=COALESCE(?, sensor_recording.interval_seconds),
                                use_polling_interval=COALESCE(?, sensor_recording.use_polling_interval)
                                RETURNING interval_seconds, use_polling_interval

-- name: delete_readings_update
UPDATE sensor_recording SET cleared_at=? WHERE device_id=? AND port=?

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
