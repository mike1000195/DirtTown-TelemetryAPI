# Telemetry API for Dirt Town

Version 1.0, by mike1000195. This mod lets your own program read live data from the game: speed, revs, tilt, truck load, bucket weight, chain pull, blade height, compaction and more. Use it to build dashboards, display panels, readouts or a simulator cab without having to find anything in the game's memory yourself.

It works with any language that can open a web address. It only reads the game, so your program can't control the game or change a save.

## Quick start

You need the public version of Dirt Town (build `8bc760ee0dcf`, the December 20 update) and Dirt Town Mod Loader 4.1.1 or newer. The mod turns itself off on staging and beta versions.

1. Close Dirt Town. In Steam, right-click it, then Manage, then Browse local files.
2. Copy the `telemetry_api` folder into the `mods` folder there, so you have `Dirt Town\mods\telemetry_api\telemetry_api.dll`.
3. Start the game, load a site and get in a machine.
4. Open a command prompt and run:

```
curl http://127.0.0.1:8156/api/v1/text
```

You should see every value listed. For a finished panel that needs no programming, install Display Link, a separate mod that uses this API. `http://127.0.0.1:8156` lists the panels you have installed.

People who use your program need this mod too. Other players in their session don't.

## Addresses

Put `http://127.0.0.1:8156` in front of each. There is no key or sign-in.

| Address | What you get |
|---|---|
| `/api/v1/state` | Everything once, as JSON. Best for most programs. |
| `/api/v1/stream?hz=60` | Everything over and over on one connection, as server-sent events. Choose 1 to 60 a second; without `hz` it is 10. Best for simulator cabs and smooth gauges. |
| `/api/v1/text` | Everything once, one `name=value` per line. Good for tools without a JSON reader. |
| `/api/v1/value/machine.rpm` | One value alone, as plain text. Works with any name in the lists below. |
| `/api/v1/schema` | The list of every value with its type, unit and meaning, as JSON. Works in the main menu too. |

### What the JSON looks like

Sample numbers:

```
{
  "api": 1, "mod_version": "1.0", "seq": 4821, "live": true,
  "site": { "name": "Valley", "tick": 214022, "money": 40250.50,
    "weather": { "season": "fall", "temperature_c": 11.5, "rain_mm_h": 0.00, "snow_m_h": 0.0000, "wetness": 0.120 } },
  "player": { "seated": true, "multiplayer": false, "host": true,
    "position": { "x": 210.44, "y": 98.12, "z": -35.90 } },
  "machine": { "id": "hauler_1", "kind": "truck",
    "speed_mps": 3.012, "forward_mps": 3.010, "heading_deg": 314.6, "pitch_deg": 4.01, "roll_deg": -1.20,
    "engine": "running", "rpm": 1580, "throttle": 0.405, "brake": 0.000, "speed_range": 0.660,
    "pump_load": null, "drive_load": null,
    "load": { "tonnes": 27.60, "material": "Gravel" }, "bucket": null, "tool": null,
    "active_load": { "tonnes": 6.02, "lift_tonnes": 0.41, "chain_tonnes": 6.02, "dirt_tonnes": 0.00,
      "held_tonnes": 0.00, "chains": 2, "held_objects": 0 },
    "side_view": { "parts": [], "ground": [], "target": [] },
    "blade": null, "compaction": null }
}
```

## Rules that keep your program working

- Any value can be `null`: the machine doesn't have it, or it can't be read. Check before using it.
- `machine` is `null` on foot. In menus, while loading and when paused, `live` is `false`, and `site`, `player` and `machine` are `null`.
- In the text form, a missing group is one line, such as `machine.load=null`.
- The connection fails when the game is closed. Wait a couple of seconds and try again.
- Values refresh with the game's own clock, 60 times a second at full speed. Load and compaction refresh about twice a second, weights and positions about 20 times.
- `seq` goes up with every refresh. If it hasn't changed, the data hasn't either.
- Up to 24 connections can be open at once. Use GET only.
- Ask by `127.0.0.1`, `localhost` or the PC's IP address. Other names are refused.
- Names under `/api/v1` are meant to stay the same. New ones may be added, so ignore names you don't know.

## Examples

These are also in the `examples` folder.

### Python, live stream for a simulator cab

```
# Live data for a simulator cab: one connection, 60 updates a second. Needs only Python 3.
# Replace the print line with whatever drives your hardware.
import json, time, urllib.request

URL = "http://127.0.0.1:8156/api/v1/stream?hz=60"

while True:
    try:
        with urllib.request.urlopen(URL, timeout=5) as stream:
            for line in stream:
                if not line.startswith(b"data: "):
                    continue
                machine = json.loads(line[6:])["machine"]
                if machine:
                    print(machine["rpm"], machine["forward_mps"], machine["pitch_deg"], machine["roll_deg"])
    except OSError:
        print("Waiting for Dirt Town")
        time.sleep(2)
```

### Python, ask when you need it

```
# Prints speed, revs and load four times a second. Needs only Python 3: python python_example.py
import json, time, urllib.request

URL = "http://127.0.0.1:8156/api/v1/state"

while True:
    try:
        with urllib.request.urlopen(URL, timeout=2) as reply:
            data = json.load(reply)
    except OSError:
        print("Dirt Town is not running")
        time.sleep(2)
        continue
    machine = data["machine"]          # None on foot, in a menu, or paused
    if machine:
        speed = (machine["speed_mps"] or 0) * 3.6
        load = machine["load"]         # None when the machine has no load bed
        tonnes = f'{load["tonnes"]:.1f} t' if load else "no bed"
        print(f'{machine["id"]}: {speed:.1f} km/h, {machine["rpm"] or 0:.0f} rpm, {tonnes}')
    else:
        print("Not in a machine")
    time.sleep(0.25)
```

### C#, one value

```
// Prints the revs using the one-value address, so no JSON reader is needed.
using System;
using System.Net;
using System.Threading;

class Example
{
    static void Main()
    {
        var web = new WebClient();
        while (true)
        {
            try
            {
                string rpm = web.DownloadString("http://127.0.0.1:8156/api/v1/value/machine.rpm");
                Console.WriteLine(rpm == "null" ? "Not in a machine" : rpm + " rpm");
            }
            catch (WebException) { Console.WriteLine("Dirt Town is not running"); Thread.Sleep(2000); }
            Thread.Sleep(250);
        }
    }
}
```

### PowerShell

```
# Prints speed and revs twice a second.
while ($true) {
    try {
        $m = (Invoke-RestMethod 'http://127.0.0.1:8156/api/v1/state' -TimeoutSec 2).machine
        if ($m) { '{0}: {1:N1} km/h, {2} rpm' -f $m.id, ($m.speed_mps * 3.6), $m.rpm }
        else { 'Not in a machine' }
    } catch { 'Dirt Town is not running'; Start-Sleep 2 }
    Start-Sleep -Milliseconds 500
}
```

### A web page

Browsers block pages from reading other addresses. For a page of your own, set `let other web pages read it = true` in `Dirt Town\mod_configs\telemetry_api.ini` and restart the game. Any website that is open could then read the data too, so leave it off if you don't need it. Normal programs never need it.

```
const live = new EventSource("http://127.0.0.1:8156/api/v1/stream?hz=30");
live.onmessage = e => {
  const m = JSON.parse(e.data).machine;
  document.title = m ? Math.round(m.speed_mps * 3.6) + " km/h" : "Not in a machine";
};
```

## Make your panel a mod

A code mod can add its own web page to the API. The page then opens from the same address as the data, so players don't have to change any setting. Include `sdk\telemetry_api.h` from this download and call this from a thread of your own, not from `DllMain`:

```
TelemetryAddPage("/panels/my-panel", "My panel", "text/html; charset=utf-8", page, pageBytes);
```

Players then open `http://127.0.0.1:8156/panels/my-panel`. In the page, read `/api/v1/stream` with nothing in front of it. The header explains the rules. List the Telemetry API as a requirement of your mod.

## All values

Distances are meters and speeds are meters per second. Multiply by 3.6 for km/h or 2.237 for mph.

### Game, site and player

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `api` | number | 1 | Version of this format |
| `mod_version` | text |  | Version of the mod |
| `seq` | number |  | Goes up with every refresh |
| `live` | boolean |  | A site is running |
| `site.name` | text |  | Name of the site |
| `site.tick` | number |  | The site clock, 60 a second |
| `site.money` | number | dollars | The balance your game shows |
| `site.weather.season` | text | summer, fall, winter, spring | Season |
| `site.weather.temperature_c` | number | °C | Air temperature |
| `site.weather.rain_mm_h` | number | mm per hour | Rainfall |
| `site.weather.snow_m_h` | number | m per hour | Snowfall |
| `site.weather.wetness` | number |  | How wet the ground is; 0 is dry |
| `player.seated` | boolean |  | In a machine |
| `player.multiplayer` | boolean |  | In a session |
| `player.host` | boolean |  | You are the host, or playing alone |
| `player.position.x` | number | m | Where you are; y is up |
| `player.position.y` | number | m | Where you are; y is up |
| `player.position.z` | number | m | Where you are; y is up |

### Machine

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.id` | text |  | The game's own name for it, such as dozer_2 |
| `machine.speed_mps` | number | m/s | Speed, never negative |
| `machine.forward_mps` | number | m/s | Same, negative in reverse |
| `machine.heading_deg` | number | 0 to 360 | Clockwise from the site's +z direction. This may not match north on a map |
| `machine.pitch_deg` | number | degrees | Nose up is positive |
| `machine.roll_deg` | number | degrees | Leaning right is positive |
| `machine.engine` | text | off, starting, running | Engine state |
| `machine.rpm` | number | rev/min | Engine revs |
| `machine.throttle` | number | -1 to 1 | Drive pedal or lever |
| `machine.brake` | number | 0 to 1 | Brake pedal |
| `machine.speed_range` | number | 0 to 1 | The chosen speed range as a share of top speed |
| `machine.pump_load` | number | 1 is full | Hydraulic load. Modded machines only |
| `machine.drive_load` | number | 1 is full | Drive load. Modded machines only |
| `machine.kind` | text | excavator, dozer, loader, truck, roller, plant, bike, other | Best guess from its name and what it can do |

### Load, for machines with a load bed

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.load.tonnes` | number | t | Weight of loose material in the bed |
| `machine.load.material` | text |  | What most of it is |

### Bucket weight and active load

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.bucket.tonnes` | number | t | Weight in the bucket, measured once the bucket, arm and machine have been still for a second. Keeps the last weight while moving, null before the first |
| `machine.bucket.settled` | boolean |  | True while the bucket is off the ground and still, so the weight is current |
| `machine.bucket.status` | text | settled, settling, moving, on_ground | What the scale is doing |
| `machine.active_load.tonnes` | number | t | Everything carried, lifted, pulled or towed on chains right now, averaged over a second |
| `machine.active_load.lift_tonnes` | number | t | The part of it that pulls straight down. For a load hanging still, this is its weight |
| `machine.active_load.chain_tonnes` | number | t | From chains and winch lines |
| `machine.active_load.dirt_tonnes` | number | t | Loose dirt carried in the bucket or on the blade |
| `machine.active_load.held_tonnes` | number | t | From rocks, pipes and other objects held or carried |
| `machine.active_load.chains` | number |  | Chains and lines attached to this machine |
| `machine.active_load.held_objects` | number |  | Objects held or carried |

See [Reading the weights](#reading-the-weights) for which one to use.

- **Bucket** works like a loader scale: lift, hold still for a second, read. Small wobbles are fine. It adds up the loose dirt lying on the tool's own steel, by material, plus rocks and objects in it. It works for stock and modded buckets. It is `null` for machines with a load bed.
- **Active load** is the same dirt and objects live, plus the pull on chains. The push of digging or dozing is not in it. Forces are added as directions. Several chains on one load share the weight, so it is counted once. A chain hooked between two points of the same machine adds nothing.
- Trailers on a hitch are not in the active load, only chains and winch lines.
- Objects count at their full weight once they are off the ground and moving with the machine.

### Tool position

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.tool.pitch_deg` | number | degrees | Tilt of the blade or bucket, front up is positive |
| `machine.tool.roll_deg` | number | degrees | Leaning right is positive |
| `machine.tool.swing_deg` | number | degrees | Direction of the tool from straight ahead, right is positive |

### Side view, JSON only

`machine.side_view` has what you need to draw the machine from the side. All points are `[forward, up]` in meters from the machine's position, looking square on to the arm. `parts` is a list of four-cornered shapes with `part` (a number), `kind` (`part`, `tool` or `tool_plate`) and `points`. `ground` and `target` are lines along the same view. This part is new and may still change.

### Blade or bucket, for machines with grade control

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.blade.height_m` | number | m | Height of the cutting edge |
| `machine.blade.above_ground_m` | number | m | Edge above the ground under it |
| `machine.blade.target_m` | number | m | Height your grade sticks ask for here, with your offset. null with no grade area nearby |
| `machine.blade.to_grade_m` | number | m | Edge minus target. Positive is above grade, negative is below |
| `machine.blade.offset_m` | number | m | Your grade offset |
| `machine.blade.hold` | boolean |  | Grade hold is on |
| `machine.blade.held_height_m` | number | m | The level being held |
| `machine.blade.width_m` | number | m | Width of the cutting edge |
| `machine.blade.left_to_grade_m` | number | m | Same as to_grade_m, at the left end |
| `machine.blade.right_to_grade_m` | number | m | Same, at the right end |
| `machine.blade.left_above_ground_m` | number | m | Left end above the ground |
| `machine.blade.right_above_ground_m` | number | m | Right end above the ground |

### Compaction, for the roller

The DOG 56 DD has these too when DOG 56 DD Vibration is installed.

| Name | Type | Unit or values | Meaning |
|---|---|---|---|
| `machine.compaction.vibration` | boolean |  | Vibration is on |
| `machine.compaction.soil` | text |  | Soil under the drum |
| `machine.compaction.percent` | number | 0 to 100 | How well it is packed. null on a hard surface |
| `machine.compaction.hard_surface` | boolean |  | The drum is on something that cannot be packed |
| `machine.compaction.advice` | text | done, needs vibration | null when there is nothing to say |

### Not included

- Fuel, temperatures and engine hours.
- The kind of material in a bucket.
- Throttle and brake are `null` in multiplayer when another player's game is running the machine.

## Reading the weights

All weights are in metric tons. Multiply by 1.102 for US short tons or 2204.6 for pounds.

| You want | Read |
|---|---|
| What a truck is hauling | `machine.load.tonnes`, the same number as the game's own LOAD row |
| What is in a bucket, as a steady number | `machine.bucket.tonnes` while `machine.bucket.settled` is true |
| A needle or bar that moves while you work | `machine.active_load.tonnes` |
| What hangs on a chain | `machine.active_load.lift_tonnes`, with the load off the ground and hanging still |
| How hard a chain is pulling | `machine.active_load.chain_tonnes` |

- With only dirt in the bucket, bucket weight and active load show the same number. That is right.
- `machine.bucket.tonnes` is `null` until the first weighing. After that it keeps the last weight while you move, so check `settled` or `status`.
- With the bucket on the ground, `status` is `on_ground`. The weight still updates when you hold still, but dirt piled over the bucket can count too. Lift it for a true reading.
- When you drag or tow something, active load is the pull on the chain, not the weight of the object. It changes with the ground and the slope.
- On a dozer, active load is the dirt riding on the blade, not everything you are pushing.

### How close is it?

Checked in the game by dumping a bucket into a truck: 13.59 t in the bucket added 13.51 t to the truck's LOAD, and 6.01 t added 5.98 t. A dozer pulling as hard as it could read about the same on three chains as on one.

### Python, bucket weight

```
import json, urllib.request

data = json.load(urllib.request.urlopen("http://127.0.0.1:8156/api/v1/state"))
machine = data["machine"]
if machine and machine["bucket"]:
    bucket = machine["bucket"]
    if bucket["settled"]:
        print("In the bucket: %.2f t" % bucket["tonnes"])
    else:
        print("Bucket is", bucket["status"])
if machine and machine["active_load"]:
    print("Live: %.2f t" % machine["active_load"]["tonnes"])
```

## 3D view of the machine

Three more addresses give you the machine's real model and where every piece of it is, so you can draw it live. The Display Link panel is made with them. This part is new and may still change.

| Address | What you get |
|---|---|
| `/api/v1/models` | JSON: which models the driven machine is made of. Each has a `slot`, a `model` number to download (`null` if the file was not found) and its factory `paint`. `setup` changes when this list does. |
| `/api/v1/model/0` | The game's own `.mesh` file, byte for byte, from the player's PC. |
| `/api/v1/pose` | A binary stream, about 30 times a second. Read it with a streaming fetch. |

The stream is a row of blocks: four letters, a 32-bit length, then the data. All numbers are little-endian.

- `POSE`: u32 sequence, u32 setup, three f64 for the machine's position, u32 count, then 28 bytes for each piece: u8 slot, u8 unused, u16 record (the draw range in the mesh), three f32 position from the machine's, four i16 rotation as a quaternion x y z w times 32767, three u8 color, u8 unused. White means the piece has no color of its own.
- `GRID`: u32 cells on a side, f32 cell size in meters, f64 x and f64 z of the first cell, then an f32 ground height for each cell and an f32 grade height for each cell (NaN where there is no grade).
- `IDLE`: nothing new, for example while paused.

The mod gathers this only while something is reading it. The models belong to the game and the mod authors: draw them, but don't copy or share the files.

## Use it from another device

By default only programs on the same PC can connect. For a tablet, a Raspberry Pi or a second PC:

1. Run the game once with the mod, then close it.
2. Open `Dirt Town\mod_configs\telemetry_api.ini` in Notepad and set `share on home network = true`.
3. Start the game. If Windows asks about Dirt Town and networks, allow private networks only.
4. Look in `Dirt Town\mods\modloader.log` for a line starting `telemetry_api: ready: on a phone or tablet`. Use that address in place of `127.0.0.1`.

Anyone on your home network can then read the data. Leave this off on public or shared Wi-Fi, and don't forward the port on your router.

## If it doesn't work

Open `Dirt Town\mods\modloader.log` and search for `telemetry_api`.

| What you see | What to do |
|---|---|
| No `telemetry_api` lines | The folder is in the wrong place, or the mod loader isn't running. The main menu should say "Mod Loader active". |
| `made for game build ..., this is ...: off` | You're on a different game version. Leave the beta in Steam, or wait for an update of this mod. |
| `port 8156 could not be opened` | Another program uses that number. Change `port` in `mod_configs\telemetry_api.ini`, for example to 8157, and use it in the address. If you make a program, let people change the port. |
| `fault reading the ...` | That group of values is switched off after three of these, to protect the game. Please report it with the log. |
| `live` stays `false` | Load a site and unpause. |
| Another device can't connect | Check that `share on home network` is true, both are on the same network, and Windows Firewall allows Dirt Town on private networks. |

To remove the mod, close the game and delete `mods\telemetry_api`.
