"""Config flow for Keiser M3i integration."""
from __future__ import annotations

from typing import Any
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult

from .const import CONF_EQUIPMENT_ID, DOMAIN


class KeiserM3iConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Keiser M3i Bike."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        if user_input is not None:
            equip_id = user_input[CONF_EQUIPMENT_ID]
            await self.async_set_unique_id(f"{DOMAIN}_{equip_id}")
            self._abort_if_unique_id_configured()

            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default="Keiser M3i"): str,
                vol.Required(CONF_EQUIPMENT_ID, default=0): vol.All(
                    vol.Coerce(int), vol.Range(min=0, max=255)
                ),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema)
