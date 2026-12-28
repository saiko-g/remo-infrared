# Remo Infrared

Adds a Nature Remo to Home Assistant as an infrared emitter, over the local network and without the Nature cloud. Other integrations that use Home Assistant's infrared platform, such as MHI IR Climate, can then send through it.

- Tested with a Remo mini (firmware 2.0.62). The Remo nano has no local API.
- The Remo's local API has no password: any device on your network can use it. This integration doesn't change that.
- Infrared is one-way, so Home Assistant can't tell whether a device reacted.

## Setup

1. Give the Remo a fixed IP address in your router.
2. In the Marketplace, add this repository as a custom integration and install it.
3. Go to **Settings > Devices & services > Add integration > Remo Infrared**, then enter a name and the IP address. Setup sends no infrared.
