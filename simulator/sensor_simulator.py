"""
Simulateur HTTP de données agricoles.
Exemple: python simulator/sensor_simulator.py --base-url http://127.0.0.1:8000 --token JWT --plot 1 --count 100
Obtenir le token: POST /api/token/ avec username/password.
"""
import argparse, math, random, time
from datetime import datetime, timezone
import requests

def make_reading(index, sensor_type, anomaly=None):
    hour = (index % 144) / 6.0
    if sensor_type == "moisture":
        value = 60 - (index % 24) * 0.35 + random.uniform(-1.5, 1.5)
        if index % 72 == 0: value = 27
    elif sensor_type == "temperature":
        value = 22 + 7 * math.sin((hour - 6) * math.pi / 12) + random.uniform(-1, 1)
        if index % 90 == 0: value = 36
    else:
        value = 65 - 0.45 * (22 + 7 * math.sin((hour - 6) * math.pi / 12) - 22) + random.uniform(-3, 3)
        if index % 110 == 0: value = 92
    if anomaly == "drop" and sensor_type == "moisture": value -= 25
    if anomaly == "spike" and sensor_type == "temperature": value += 15
    if anomaly == "drift": value += index * 0.08
    bounds = {"moisture": (0,100), "temperature": (-20,70), "humidity": (0,100)}
    value = max(bounds[sensor_type][0], min(bounds[sensor_type][1], value))
    return round(value, 2)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--token", required=True)
    parser.add_argument("--plot", type=int, required=True)
    parser.add_argument("--count", type=int, default=30)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--scenario", choices=["normal","drop","spike","drift"], default="normal")
    args = parser.parse_args()
    headers = {"Authorization": f"Bearer {args.token}"}
    url = args.base_url.rstrip("/") + "/api/sensor-readings/"
    for i in range(args.count):
        for kind in ("moisture","temperature","humidity"):
            payload = {"plot":args.plot, "sensor_type":kind, "value":make_reading(i,kind,args.scenario),
                       "timestamp":datetime.now(timezone.utc).isoformat(), "source":"simulator"}
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            if response.status_code not in (200,201):
                print("Erreur API", response.status_code, response.text)
            else:
                print(kind, payload["value"], "->", response.status_code)
        time.sleep(args.interval)
if __name__ == "__main__": main()
