# Dirt Town Telemetry API

A read-only API that gives your own programs live data from [Dirt Town](https://store.steampowered.com/app/5275590). Build dashboards, display panels, readouts or a full simulator cab without digging through the game's memory yourself.

It works with any language that can open a web address. It can't control the game or change a save.

This page also has **Display Link**, a ready-made live 3D display that runs on the API.

![Display Link showing a hauler live in 3D](docs/display_link.jpg)

## Downloads

Get them from the [latest release](../../releases/latest):

| File | What it is |
|---|---|
| `TelemetryAPI_1.0.zip` | The API. Everyone needs this one. |
| `DisplayLink_1.0.zip` | The 3D display. Optional, and it needs the API too. |

## Requirements

- Dirt Town, public version, build `8bc760ee0dcf` (December 20 update). The API turns itself off on staging and beta versions.
- Dirt Town Mod Loader 4.1.1 or newer

In multiplayer, only the person using these needs them.

## Install

1. Close Dirt Town.
2. In Steam, right-click Dirt Town > Manage > Browse local files.
3. Copy the `telemetry_api` folder from the zip into the `mods` folder there.
4. For the 3D display, copy the `display_link` folder from its zip into the same `mods` folder.
5. Start the game, load a site and get in a machine.

Then open one of these in a browser:

- <http://127.0.0.1:8156/api/v1/text> for a list of live values
- <http://127.0.0.1:8156/panels/display-link> for Display Link

## Use it in your program

```python
import json, urllib.request

data = json.load(urllib.request.urlopen("http://127.0.0.1:8156/api/v1/state"))
machine = data["machine"]
if machine:
    print(machine["id"], round(machine["speed_mps"] * 3.6, 1), "km/h")
```

| Address | What you get |
|---|---|
| `/api/v1/state` | Everything once, as JSON |
| `/api/v1/stream?hz=60` | A live stream, 1 to 60 times a second |
| `/api/v1/text` | One `name=value` per line |
| `/api/v1/value/machine.rpm` | One value alone |
| `/api/v1/schema` | Every value with its type, unit and meaning |

Any value can be `null`, so check before using it. **[GUIDE.md](GUIDE.md) has everything else**: all 64 values, how the weights work, the 3D view, and using it from a tablet or another PC. Examples in Python, C# and PowerShell are in [examples](examples).

## What you can read

- Speed, revs, throttle, brake, heading and tilt
- Truck load, the same number as the game's LOAD row
- Bucket weight for stock and modded buckets
- Live load carried, lifted, pulled or towed on chains
- Blade height to grade, and compaction
- Weather, money, site and player position
- The machine's 3D model and moving parts

Weights are in metric tons. Grapple and boulder weights haven't had much testing in the game yet.

## Display Link

- Your real machine, stock or modded, moving as it does in the game
- Cut and fill colors on the ground: red needs cutting, blue needs filling, green is on grade
- Grade light bar, bucket weight, live load, truck load, speed, revs and tilt
- Rollers leave a trail that goes from red to green as the ground packs
- Works on a second monitor, or on a tablet or phone on your home network

The models are read from your own game. None are included in the download.

## Make your own panel mod

A code mod can add its own page to the API with [`sdk/telemetry_api.h`](sdk/telemetry_api.h). See "Make your panel a mod" in the guide.

## Problems

Check `mods\modloader.log` for lines starting `telemetry_api`, and the "If it doesn't work" part of the [guide](GUIDE.md#if-it-doesnt-work). If that doesn't fix it, open an issue and include the log.

Made by mike1000195. This is a fan-made mod, not made by the developers of Dirt Town.
