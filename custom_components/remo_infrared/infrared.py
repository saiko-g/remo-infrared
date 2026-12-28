"""Infrared emitter for a Nature Remo."""

from __future__ import annotations

import asyncio
from typing import override

from homeassistant.components.infrared import InfraredCommand, InfraredEmitterEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import RemoError, async_send
from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the emitter."""
    async_add_entities([RemoEmitter(entry)])


class RemoEmitter(InfraredEmitterEntity):
    """Sends raw infrared timings through the Remo."""

    _attr_has_entity_name = True
    _attr_name = "IR emitter"

    def __init__(self, entry: ConfigEntry) -> None:
        """Initialize the emitter."""
        self._host = entry.data[CONF_HOST]
        self._lock = asyncio.Lock()
        self._attr_unique_id = f"{entry.entry_id}-emitter"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            manufacturer="Nature",
            model="Remo",
            name=entry.title,
        )

    @override
    async def async_send_command(self, command: InfraredCommand) -> None:
        """Send one command; the Remo handles one signal at a time."""
        async with self._lock:
            try:
                await async_send(
                    async_get_clientsession(self.hass),
                    self._host,
                    command.get_raw_timings(),
                    command.modulation,
                )
            except RemoError as err:
                raise HomeAssistantError(f"Infrared not sent: {err}") from err
