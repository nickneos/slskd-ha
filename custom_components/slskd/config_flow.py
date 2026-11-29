"""Config flow for the slskd integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_API_KEY, CONF_URL
from homeassistant.core import callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)
import voluptuous as vol

from .api import SlskdApiClient, SlskdApiError, SlskdAuthError, SlskdConnectionError
from .const import (
    CONF_SCAN_INTERVAL,
    CONF_VERIFY_SSL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL_SELECTOR = NumberSelector(
    NumberSelectorConfig(
        min=MIN_SCAN_INTERVAL,
        max=MAX_SCAN_INTERVAL,
        step=1,
        unit_of_measurement="s",
        mode=NumberSelectorMode.BOX,
    )
)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL, default="http://localhost:5030"): str,
        vol.Required(CONF_API_KEY): str,
        vol.Optional(CONF_VERIFY_SSL, default=True): bool,
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): SCAN_INTERVAL_SELECTOR,
    }
)


class SlskdConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for slskd."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> SlskdOptionsFlow:
        """Return the options flow handler."""
        return SlskdOptionsFlow()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Handle the initial configuration step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            normalized_url = user_input[CONF_URL].strip().rstrip("/")
            data = {
                CONF_URL: normalized_url,
                CONF_API_KEY: user_input[CONF_API_KEY].strip(),
                CONF_VERIFY_SSL: user_input.get(CONF_VERIFY_SSL, True),
            }

            self._async_abort_entries_match({CONF_URL: normalized_url})

            session = async_get_clientsession(
                self.hass,
                verify_ssl=data[CONF_VERIFY_SSL],
            )
            client = SlskdApiClient(
                base_url=data[CONF_URL],
                api_key=data[CONF_API_KEY],
                session=session,
            )

            try:
                await client.async_validate_connection()
            except SlskdAuthError:
                errors["base"] = "invalid_auth"
            except SlskdConnectionError:
                errors["base"] = "cannot_connect"
            except SlskdApiError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error validating slskd connection")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=f"slskd ({normalized_url})",
                    data=data,
                    options={
                        CONF_SCAN_INTERVAL: int(
                            user_input.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                        )
                    },
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )


class SlskdOptionsFlow(OptionsFlow):
    """Handle options flow for slskd."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Manage slskd options."""
        if user_input is not None:
            return self.async_create_entry(
                data={
                    CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL]),
                }
            )

        current_interval = self.config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=current_interval,
                ): SCAN_INTERVAL_SELECTOR,
            }
        )

        return self.async_show_form(step_id="init", data_schema=schema)
