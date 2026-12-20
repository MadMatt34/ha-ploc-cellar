"""Config and options flows for Ploc Cellar."""
from __future__ import annotations

import logging
from typing import Any, cast
from uuid import uuid4

from aiohttp import DummyCookieJar
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigEntry, OptionsFlowWithReload
from homeassistant.core import callback
from homeassistant.helpers import selector
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .auth import PlocAuthError, PlocConnectionError, async_authenticate
from .const import (
    CONF_DEVICE,
    CONF_LANGUAGE,
    CONF_SCAN_INTERVAL_HOURS,
    CONF_TOKEN,
    DOMAIN,
    MAX_SCAN_INTERVAL_HOURS,
    MIN_SCAN_INTERVAL_HOURS,
    SUPPORTED_LANGUAGES,
)
from .interval import get_scan_interval_hours, normalize_scan_interval_hours
from .language import get_default_ploud_language, get_ploud_language
from .types import (
    ConfigFlowUserInput,
    OptionsFlowInput,
    ReauthFlowInput,
)

_LOGGER = logging.getLogger(__name__)


async def _async_authenticate_isolated(
    hass: Any,
    username: str,
    password: str,
    language: str,
) -> str:
    """Authenticate with a short-lived session that cannot share cookies."""
    session = async_create_clientsession(
        hass,
        auto_cleanup=False,
        cookie_jar=DummyCookieJar(),
    )
    try:
        return await async_authenticate(session, username, password, language)
    finally:
        await session.close()


def _is_valid_email(value: str) -> bool:
    """Validate an email address with Voluptuous."""
    try:
        email_validator = cast(Any, vol.Email)  # type: ignore[reportUnknownMemberType]
        email_validator()(value)
    except vol.Invalid:
        return False
    return True


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a PLOC account and activate PLOUD for Home Assistant."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Sign in to PLOC and activate PLOUD."""
        errors: dict[str, str] = {}
        if user_input is not None:
            credentials = cast(ConfigFlowUserInput, user_input)
            if not _is_valid_email(credentials["username"]):
                errors["username"] = "invalid_email"
            if "username" not in errors:
                try:
                    token = await _async_authenticate_isolated(
                        self.hass,
                        credentials["username"],
                        credentials["password"],
                        get_default_ploud_language(self.hass),
                    )
                except PlocAuthError as err:
                    _LOGGER.warning("PLOC/PLOUD authentication failed")
                    errors["base"] = "invalid_auth"
                except PlocConnectionError as err:
                    _LOGGER.warning("PLOC/PLOUD authentication service unavailable")
                    errors["base"] = "cannot_connect"
                else:
                    # Keep the full UUID in configuration. PLOUD requests use
                    # the five-character short identifier derived from it.
                    device = str(uuid4())
                    await self.async_set_unique_id(device)
                    self._abort_if_unique_id_configured()
                    return self.async_create_entry(
                        title="Ploc Cellar",
                        data={
                            CONF_TOKEN: token,
                            CONF_DEVICE: device,
                        },
                    )

        schema = cast(
            Any,
            vol.Schema(
                {
                    vol.Required("username"): str,
                    vol.Required("password"): selector.TextSelector(  # pyright: ignore[reportUnknownMemberType]
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD,
                            autocomplete="current-password",
                        )
                    ),
                }
            ),
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )

    async def async_step_reauth(
        self, entry_data: dict[str, Any]
    ) -> config_entries.ConfigFlowResult:
        """Start PLOC account reauthentication."""
        entry = self._get_reauth_entry()
        await self.async_set_unique_id(entry.unique_id)
        self._abort_if_unique_id_mismatch()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Sign in again and renew PLOUD activation."""
        errors: dict[str, str] = {}
        if user_input is not None:
            credentials = cast(ReauthFlowInput, user_input)
            entry = self._get_reauth_entry()
            if not _is_valid_email(credentials["username"]):
                errors["username"] = "invalid_email"
            else:
                try:
                    token = await _async_authenticate_isolated(
                        self.hass,
                        credentials["username"],
                        credentials["password"],
                        get_ploud_language(
                            self.hass, entry.options.get(CONF_LANGUAGE)
                        ),
                    )
                except PlocAuthError as err:
                    _LOGGER.warning("PLOC/PLOUD reauthentication failed")
                    errors["base"] = "invalid_auth"
                except PlocConnectionError as err:
                    _LOGGER.warning("PLOC/PLOUD service unavailable: %s", err)
                    errors["base"] = "cannot_connect"
                else:
                    # HA 2026.12.0 exposes partially unknown Undefined
                    # parameter types on this config-flow helper.
                    return self.async_update_reload_and_abort(  # pyright: ignore[reportUnknownMemberType]
                        entry,
                        # Reauthentication renews credentials without changing
                        # the fixed PLOUD endpoint.
                        data_updates={CONF_TOKEN: token},
                    )

        schema = cast(
            Any,
            vol.Schema(
                {
                    vol.Required("username"): str,
                    vol.Required("password"): selector.TextSelector(  # pyright: ignore[reportUnknownMemberType]
                        selector.TextSelectorConfig(
                            type=selector.TextSelectorType.PASSWORD,
                            autocomplete="current-password",
                        )
                    ),
                }
            ),
        )
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlowWithReload:
        """Create the options flow."""
        return PlocCellarOptionsFlow()


class PlocCellarOptionsFlow(OptionsFlowWithReload):
    """Configure polling and PLOUD response language."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Update the integration options."""
        if user_input is not None:
            try:
                interval_hours = normalize_scan_interval_hours(
                    user_input.get(CONF_SCAN_INTERVAL_HOURS)
                )
            except ValueError as err:
                raise vol.Invalid(str(err)) from err

            language = user_input.get(CONF_LANGUAGE)
            if not isinstance(language, str) or language not in (
                *SUPPORTED_LANGUAGES,
                "auto",
            ):
                raise vol.Invalid("Invalid PLOUD language")

            validated_input: OptionsFlowInput = {
                CONF_SCAN_INTERVAL_HOURS: interval_hours,
                CONF_LANGUAGE: language,
            }
            return self.async_create_entry(title="", data=validated_input)

        current_interval = get_scan_interval_hours(self.config_entry.options)

        raw_language = self.config_entry.options.get(
            CONF_LANGUAGE,
            "auto",
        )
        current_language = (
            raw_language
            if isinstance(raw_language, str)
            and raw_language in (*SUPPORTED_LANGUAGES, "auto")
            else "auto"
        )

        schema = cast(
            Any,
            vol.Schema(
                {
                    vol.Required(
                        CONF_SCAN_INTERVAL_HOURS,
                        default=current_interval,
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=MIN_SCAN_INTERVAL_HOURS,
                            max=MAX_SCAN_INTERVAL_HOURS,
                            step=1,
                            mode=NumberSelectorMode.SLIDER,
                            unit_of_measurement="h",
                        )
                    ),
                    vol.Required(
                        CONF_LANGUAGE,
                        default=current_language,
                    ): selector.SelectSelector(  # pyright: ignore[reportUnknownMemberType]
                        selector.SelectSelectorConfig(
                            options=[
                                selector.SelectOptionDict(
                                    value="auto",
                                    label="Auto",
                                ),
                                selector.SelectOptionDict(
                                    value="fr",
                                    label="Français",
                                ),
                                selector.SelectOptionDict(
                                    value="en",
                                    label="English",
                                ),
                            ],
                            mode=selector.SelectSelectorMode.DROPDOWN,
                        )
                    ),
                }
            ),
        )
        return self.async_show_form(
            step_id="init",
            data_schema=schema,
        )
