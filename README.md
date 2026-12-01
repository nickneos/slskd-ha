# slskd for Home Assistant

A custom Home Assistant (HACS) integration for monitoring and controlling a [slskd](https://github.com/slskd/slskd) instance via its REST API.

## Features

### Binary Sensors
| Entity | Description |
| --- | --- |
| **Soulseek server connected** | Indicates whether `slskd` is currently connected to the Soulseek network (`connectivity`). |

### Sensors
| Entity | Description |
| --- | --- |
| **Active downloads** | Total in-progress and queued download files. |
| **Active uploads** | Total in-progress and queued upload files. |
| **Download speed** | Current total download rate (native `B/s`, displayed as `kB/s` by default). |
| **Upload speed** | Current total upload rate (native `B/s`, displayed as `kB/s` by default). |
| **Shared files** | Total number of shared files (excluding excluded shares). |
| **Shared directories** | Total number of shared directories (excluding excluded shares). |

### Buttons
| Entity | Description |
| --- | --- |
| **Rescan shares** | Triggers a rescan of your `slskd` shared directories. |
| **Clear completed downloads** | Clears all completed downloads in `slskd`. |
| **Clear completed uploads** | Clears all completed uploads in `slskd`. |
| **Connect client** | Connects the client to the Soulseek network. |
| **Disconnect client** | Disconnects the client from the Soulseek network. |

![slskd](img/slskd.jpg)


## Prerequisites

1. **API Key:** Configure an API key in your `slskd.yml` (use `readwrite` or `administrator` if you plan to use the **Rescan shares** and **Clear completed downloads** buttons):
   ```yaml
   web:
     authentication:
       api_keys:
         home_assistant:
           key: your-api-key-here
           role: readwrite
   ```
2. **Telemetry Metrics:** Transfer counts and speeds are fetched from `/api/v0/telemetry/metrics`, so ensure metrics/telemetry are enabled in your `slskd` configuration.

## Installation

### HACS (Custom Repository)
1. Open **HACS** in Home Assistant.
2. Go to **Integrations** → **⋮** (top right) → **Custom repositories**.
3. Add `https://github.com/nickneos/slskd-ha` with category **Integration**.
4. Search for **slskd**, download it, and restart Home Assistant.

### Manual
1. Copy `custom_components/slskd` into your Home Assistant `config/custom_components/` directory.
2. Restart Home Assistant.

## Configuration

1. Go to **Settings** → **Devices & services** → **Add integration**.
2. Search for **slskd** and enter:
   - **slskd URL:** Base URL including protocol and port (e.g., `http://192.168.1.50:5030`).
   - **API key:** Your `slskd` API key (`X-API-Key`).
   - **Verify SSL certificate:** Disable if using a self-signed HTTPS certificate.
3. *(Optional)* Click **Configure** on the `slskd` integration entry to adjust the polling interval (`15`–`300` seconds, default `30` seconds).
