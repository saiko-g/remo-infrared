"""Client for the Nature Remo local API (http://<remo>/messages)."""

from __future__ import annotations

from collections.abc import Sequence

import aiohttp

HEADERS = {"X-Requested-With": "HomeAssistant"}
TIMEOUT = aiohttp.ClientTimeout(total=10)


class RemoError(Exception):
    """The Remo could not be reached or refused the request."""


async def async_probe(session: aiohttp.ClientSession, host: str) -> str:
    """Return the model and firmware from the Server header.

    A read only: it never makes the Remo transmit. A Remo that has not received
    a signal can answer 404, so the header decides, not the status.
    """
    try:
        async with session.get(
            f"http://{host}/messages",
            headers=HEADERS,
            timeout=TIMEOUT,
            allow_redirects=False,
        ) as response:
            server = response.headers.get("Server", "")
    except (aiohttp.ClientError, TimeoutError, ValueError) as err:
        raise RemoError(f"No answer from {host}: {err}") from err
    if not server.startswith("Remo"):
        raise RemoError(f"{host} is not a Nature Remo")
    return server


async def async_send(
    session: aiohttp.ClientSession, host: str, timings: Sequence[int], modulation: int
) -> None:
    """Transmit raw timings: microseconds, marks and spaces alternating."""
    signal = {
        "format": "us",
        "freq": round(modulation / 1000),
        "data": [abs(timing) for timing in timings],
    }
    try:
        async with session.post(
            f"http://{host}/messages",
            json=signal,
            headers=HEADERS,
            timeout=TIMEOUT,
            allow_redirects=False,
        ) as response:
            status = response.status
    except (aiohttp.ClientError, TimeoutError) as err:
        raise RemoError(f"No answer from {host}: {err}") from err
    if status != 200:
        raise RemoError(f"{host} answered HTTP {status}")
