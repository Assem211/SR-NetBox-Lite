import os
import json
import subprocess
import urllib.request
from datetime import datetime
from pathlib import Path

URL = "http://127.0.0.1:8000"
TOKEN = os.environ["NETBOX_TOKEN"]

request = urllib.request.Request(
    URL + "/api/dcim/devices/?limit=100",
    headers={
        "Authorization": f"Token {TOKEN}",
        "Accept": "application/json"
    }
)

with urllib.request.urlopen(request, timeout=30) as response:
    devices = json.load(response)["results"]

timestamp = datetime.now().astimezone().isoformat()
results = []

print("=" * 65)
print("     AUTOMATED NETWORK HEALTH MONITOR")
print("=" * 65)
print("Timestamp:", timestamp)
print("Source: NetBox Dynamic Inventory")
print("-" * 65)
print(f"{'Device':<16}{'IP Address':<20}{'Status':<15}")
print("-" * 65)

for device in devices:
    primary_ip = device.get("primary_ip4")
    ip = primary_ip["address"].split("/")[0] if primary_ip else None

    if ip:
        check = subprocess.run(
            ["ping", "-c", "2", "-W", "2", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        status = "UP" if check.returncode == 0 else "DOWN"
    else:
        status = "NO_IP"

    results.append({
        "device": device["name"],
        "ip": ip,
        "status": status
    })

    print(f"{device['name']:<16}{ip or 'N/A':<20}{status:<15}")

up = sum(d["status"] == "UP" for d in results)
down = sum(d["status"] == "DOWN" for d in results)
unknown = len(results) - up - down

print("-" * 65)
print("Total Devices:", len(results))
print("Reachable:", up)
print("Unreachable:", down)
print("Unknown:", unknown)
print("Network Status:", "HEALTHY" if results and up == len(results)
      else "CHECK REQUIRED")
print("=" * 65)

report = {
    "timestamp": timestamp,
    "total": len(results),
    "reachable": up,
    "unreachable": down,
    "unknown": unknown,
    "devices": results
}

Path("results").mkdir(exist_ok=True)

with open("results/health_history.jsonl", "a") as f:
    f.write(json.dumps(report) + "\n")

print("Report saved: results/health_history.jsonl")
