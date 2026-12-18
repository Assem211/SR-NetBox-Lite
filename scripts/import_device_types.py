import os
import json
import time
import yaml
import urllib.request
import urllib.parse
import urllib.error
from pathlib import Path

BASE = "http://127.0.0.1:8000/api/"
TOKEN = os.environ["NETBOX_TOKEN"]

def api(endpoint, method="GET", data=None):
    request = urllib.request.Request(
        BASE + endpoint,
        data=json.dumps(data).encode() if data is not None else None,
        headers={
            "Authorization": f"Token {TOKEN}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Connection": "close"
        },
        method=method
    )

    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as e:
            print(f"HTTP {e.code}: {e.read().decode()}")
            raise
        except (OSError, TimeoutError) as e:
            if method != "GET" or attempt == 4:
                raise
            print(f"Retry {attempt + 1}: {e}")
            time.sleep(3)

def find(endpoint, **filters):
    query = urllib.parse.urlencode(filters)
    return api(f"{endpoint}/?{query}")["results"]

manufacturer = find("dcim/manufacturers", slug="nokia")

if manufacturer:
    manufacturer_id = manufacturer[0]["id"]
else:
    manufacturer_id = api(
        "dcim/manufacturers/",
        "POST",
        {"name": "Nokia", "slug": "nokia"}
    )["id"]

files = [
    "7220-IXR-D2L-25-100GE.yaml",
    "7220-IXR-D3-32-100GE.yaml"
]

for filename in files:
    config = yaml.safe_load(
        (Path("device_types") / filename).read_text()
    )

    slug = config["slug"]

    print(f"\n===== {slug} =====", flush=True)

    existing = find("dcim/device-types", slug=slug)

    if existing:
        device_id = existing[0]["id"]
        print(f"Device type exists: ID={device_id}")
    else:
        payload = {
            "manufacturer": manufacturer_id,
            "model": config["model"],
            "slug": slug,
            "part_number": config.get("part_number", ""),
            "u_height": config.get("u_height", 1),
            "is_full_depth": config.get("is_full_depth", True)
        }

        device_id = api(
            "dcim/device-types/", "POST", payload
        )["id"]

        print(f"Device type created: ID={device_id}")

    existing_interfaces = find(
        "dcim/interface-templates",
        device_type_id=device_id,
        limit=200
    )

    existing_names = {
        item["name"] for item in existing_interfaces
    }

    missing = []

    for interface in config["interfaces"]:
        if interface["name"] not in existing_names:
            missing.append({
                "device_type": device_id,
                "name": interface["name"],
                "type": interface["type"],
                "mgmt_only": interface.get("mgmt_only", False)
            })

    for start in range(0, len(missing), 5):
        batch = missing[start:start + 5]

        api("dcim/interface-templates/", "POST", batch)

        print(f"Created {len(batch)} interfaces", flush=True)
        time.sleep(1)

    actual = find(
        "dcim/interface-templates",
        device_type_id=device_id,
        limit=200
    )

    actual_names = {item["name"] for item in actual}
    expected_names = {item["name"] for item in config["interfaces"]}

    print(f"Expected interfaces: {len(expected_names)}")
    print(f"Actual interfaces: {len(actual_names)}")

    if not expected_names.issubset(actual_names):
        raise RuntimeError("Missing interface templates")

    print("STATUS: SUCCESS")

print("\nALL REQUIRED DEVICE TYPES IMPORTED SUCCESSFULLY")
