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
