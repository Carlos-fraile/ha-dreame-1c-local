"""Config flow for Dreame 1C local."""
from __future__ import annotations

import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_TOKEN
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.device_registry import format_mac

from .api import DreameApi
from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_NAME,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
    PROPS_FAST,
    SUPPORTED_MODELS,
)

_LOGGER = logging.getLogger(__name__)
_TOKEN_RE = re.compile(r"^[0-9a-fA-F]{32}$")


def _schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_HOST, default=defaults.get(CONF_HOST, "")): cv.string,
            vol.Required(CONF_TOKEN, default=defaults.get(CONF_TOKEN, "")): cv.string,
            vol.Optional(CONF_NAME, default=defaults.get(CONF_NAME, DEFAULT_NAME)): cv.string,
        }
    )


def _probe(host: str, token: str) -> dict[str, Any]:
    api = DreameApi(host, token)
    info = api.info()
    api.get_props(PROPS_FAST[:1])
    return info


class DreameConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow."""

    VERSION = 1

    def __init__(self) -> None:
        self._data: dict[str, Any] = {}
        self._info: dict[str, Any] = {}

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip()
            if not _TOKEN_RE.match(token):
                errors[CONF_TOKEN] = "invalid_token"
            else:
                try:
                    info = await self.hass.async_add_executor_job(_probe, host, token)
                except Exception:  # noqa: BLE001
                    _LOGGER.debug("Connection test failed", exc_info=True)
                    errors["base"] = "cannot_connect"
                else:
                    await self.async_set_unique_id(format_mac(info["mac"]))
                    self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_TOKEN: token})
                    self._data = {CONF_HOST: host, CONF_TOKEN: token}
                    self._info = info
                    name = user_input.get(CONF_NAME) or DEFAULT_NAME
                    if info["model"] not in SUPPORTED_MODELS:
                        self.context["title_placeholders"] = {"name": name}
                        self._data[CONF_NAME] = name
                        return await self.async_step_unsupported()
                    return self.async_create_entry(title=name, data=self._data)
        return self.async_show_form(
            step_id="user", data_schema=_schema(user_input or {}), errors=errors
        )

    async def async_step_unsupported(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Warn about an untested model and let the user continue anyway."""
        if user_input is not None:
            name = self._data.pop(CONF_NAME)
            return self.async_create_entry(title=name, data=self._data)
        return self.async_show_form(
            step_id="unsupported",
            description_placeholders={"model": self._info.get("model", "?")},
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return DreameOptionsFlow()


class DreameOptionsFlow(OptionsFlow):
    """Polling interval."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCAN_INTERVAL, default=current): vol.All(
                        vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=MAX_SCAN_INTERVAL)
                    )
                }
            ),
        )
