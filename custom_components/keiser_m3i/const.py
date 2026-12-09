"""Constants for the Keiser M3i integration."""

DOMAIN = "keiser_m3i"

CONF_EQUIPMENT_ID = "equipment_id"

# Keiser Company ID (0x0102 little-endian)
KEISER_COMPANY_ID = 258

# Update throttling and availability timeouts
UPDATE_INTERVAL_SECONDS = 1.0
STALE_TIMEOUT_SECONDS = 15.0
