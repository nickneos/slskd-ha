"""Constants for the slskd integration."""

from __future__ import annotations

DOMAIN = "slskd"

CONF_SCAN_INTERVAL = "scan_interval"
CONF_VERIFY_SSL = "verify_ssl"

DEFAULT_SCAN_INTERVAL = 30
MIN_SCAN_INTERVAL = 15
MAX_SCAN_INTERVAL = 300

DEFAULT_TIMEOUT = 10
