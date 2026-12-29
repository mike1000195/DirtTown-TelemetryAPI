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
