"""Config and options flow."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
import homeassistant.helpers.config_validation as cv
import voluptuous as vol

from .const import CONF_AREAS, CONF_RESORT, DOMAIN, RESORTS

CONF_RESORTS = "resorts"
CONF_DEFAULT = "default"


def _areas_schema(resort: str, default: list[str], is_default: bool | None = None) -> vol.Schema:
    schema: dict = {vol.Required(CONF_AREAS, default=default): cv.multi_select(RESORTS[resort]["areas"])}
    if is_default is not None:
        schema[vol.Required(CONF_DEFAULT, default=is_default)] = bool
    return vol.Schema(schema)


class SkiStarConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self) -> None:
        self._resort = ""

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        configured = {e.data[CONF_RESORT] for e in self._async_current_entries()}
        options = {k: v["name"] for k, v in RESORTS.items() if k not in configured}
        if not options:
            return self.async_abort(reason="already_configured")
        if user_input is not None:
            first, *rest = user_input[CONF_RESORTS]
            # Extra resorts become their own entries with all areas enabled.
            for key in rest:
                self.hass.async_create_task(
                    self.hass.config_entries.flow.async_init(
                        DOMAIN, context={"source": "import"}, data={CONF_RESORT: key}
                    )
                )
            self._resort = first
            await self.async_set_unique_id(first)
            self._abort_if_unique_id_configured()
            return await self.async_step_areas()
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {vol.Required(CONF_RESORTS, default=[next(iter(options))]): cv.multi_select(options)}
            ),
        )

    async def async_step_import(self, data: dict[str, Any]) -> ConfigFlowResult:
        key = data[CONF_RESORT]
        await self.async_set_unique_id(key)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=f"SkiStar {RESORTS[key]['name']}",
            data={CONF_RESORT: key, CONF_AREAS: list(RESORTS[key]["areas"])},
        )

    async def async_step_areas(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            has_default = any(e.options.get(CONF_DEFAULT) for e in self._async_current_entries())
            return self.async_create_entry(
                title=f"SkiStar {RESORTS[self._resort]['name']}",
                data={CONF_RESORT: self._resort, CONF_AREAS: user_input[CONF_AREAS]},
                options={CONF_DEFAULT: not has_default},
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
            if user_input[CONF_DEFAULT]:
                # Only one resort can be the default: clear the flag on the others.
                for other in self.hass.config_entries.async_entries(DOMAIN):
                    if other.entry_id != self.config_entry.entry_id and other.options.get(CONF_DEFAULT):
                        self.hass.config_entries.async_update_entry(
                            other, options={**other.options, CONF_DEFAULT: False}
                        )
            return self.async_create_entry(data=user_input)
        resort = self.config_entry.data[CONF_RESORT]
        current = self.config_entry.options.get(CONF_AREAS) or self.config_entry.data[CONF_AREAS]
        is_default = bool(self.config_entry.options.get(CONF_DEFAULT))
        return self.async_show_form(step_id="init", data_schema=_areas_schema(resort, current, is_default))
