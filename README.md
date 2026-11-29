# slskd for Home Assistant (HACS)

Boilerplate custom integration for monitoring and controlling a [slskd](https://github.com/slskd/slskd) instance from Home Assistant.

## Structure

- `hacs.json` — HACS repository metadata.
- `custom_components/slskd/manifest.json` — Home Assistant integration manifest (`local_polling`, `config_flow: true`).
- `custom_components/slskd/__init__.py` — Integration lifecycle using typed `ConfigEntry.runtime_data`.
- `custom_components/slskd/config_flow.py` — UI setup flow and options flow (`scan_interval` between 15–300s).
- `custom_components/slskd/coordinator.py` — `DataUpdateCoordinator` polling `SlskdApiClient.async_get_status()`.
- `custom_components/slskd/api.py` — `aiohttp` API client skeleton (`# TODO` stubs for slskd endpoints and response parsing).
- `custom_components/slskd/entity.py` — Shared `CoordinatorEntity` base class and `DeviceInfo`.
- `custom_components/slskd/sensor.py` — Active downloads/uploads, download/upload speed, shared files/directories.
- `custom_components/slskd/binary_sensor.py` — Soulseek server connectivity (`is_connected`).
- `custom_components/slskd/button.py` — Rescan shares and clear completed downloads buttons.
- `custom_components/slskd/strings.json` & `translations/en.json` — UI and entity labels.

## Next Steps

1. Update `custom_components/slskd/manifest.json` with your GitHub username/URLs.
2. Implement the `# TODO` methods in `custom_components/slskd/api.py`.
3. Copy or symlink `custom_components/slskd` into your Home Assistant config's `custom_components/` directory to test.
