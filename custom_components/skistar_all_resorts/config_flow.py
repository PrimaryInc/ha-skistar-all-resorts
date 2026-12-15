"""Config and options flow."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .const import CONF_AREAS, CONF_RESORT, DOMAIN, RESORTS


def _areas_schema(resort: str, default: list[str]) -> vol.Schema:
    return vol.Schema(
        {vol.Required(CONF_AREAS, default=default): cv.multi_select(RESORTS[resort]["areas"])}
    )


class SkiStarConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._resort = ""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            self._resort = user_input[CONF_RESORT]
            await self.async_set_unique_id(self._resort)
            self._abort_if_unique_id_configured()
            return await self.async_step_areas()
        options = {key: value["name"] for key, value in RESORTS.items()}
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_RESORT, default=next(iter(options))): vol.In(options)}
            ),
        )

    async def async_step_areas(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title=f"SkiStar {RESORTS[self._resort]['name']}",
                data={CONF_RESORT: self._resort, CONF_AREAS: user_input[CONF_AREAS]},
            )
        return self.async_show_form(
            step_id="areas",
            data_schema=_areas_schema(self._resort, list(RESORTS[self._resort]["areas"])),
        )

    @staticmethod
    def async_get_options_flow(config_entry) -> OptionsFlow:
        return SkiStarOptionsFlow()


class SkiStarOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        resort = self.config_entry.data[CONF_RESORT]
        current = self.config_entry.options.get(CONF_AREAS) or self.config_entry.data[CONF_AREAS]
        return self.async_show_form(step_id="init", data_schema=_areas_schema(resort, current))
