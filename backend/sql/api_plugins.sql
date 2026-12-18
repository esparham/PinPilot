-- name: uninstall_plugin_select
SELECT COUNT(*) FROM devices WHERE kind IN ({placeholders})
