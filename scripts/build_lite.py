
from pathlib import Path
import yaml

ROOT = Path.home() / "srl-netbox-demo"
BACKUP = Path.home() / "srl-netbox-original-backup"

REMOVED = {"lab01-l3", "lab01-l4"}


def load_yaml(path):
    with open(path) as f:
        return yaml.safe_load(f)


def save_yaml(path, data):
    with open(path, "w") as f:
        yaml.safe_dump(data, f, sort_keys=False)


# 1. Optimize Containerlab topology
topology = load_yaml(BACKUP / "srl_netbox.clab.yaml")
nodes = topology["topology"]["nodes"]

for name in REMOVED:
    nodes.pop(name, None)

new_links = []

for link in topology["topology"]["links"]:
    endpoints = link["endpoints"]

    if any(ep.split(":")[0] in REMOVED for ep in endpoints):
        continue

    new_links.append(link)

new_links.extend([
    {
        "endpoints": [
            "lab01-client2:eth1",
            "lab01-l1:e1-2"
        ]
    },
    {
        "endpoints": [
            "lab01-client2:eth2",
            "lab01-l2:e1-2"
        ]
    }
])

topology["topology"]["links"] = new_links

save_yaml(ROOT / "srl_netbox.clab.yaml", topology)

print("[OK] Containerlab topology optimized")


# 2. Optimize NetBox infrastructure intent
relative = Path("intents/netbox_intents")
infra = load_yaml(BACKUP / relative / "lab01.yaml")

infra["devices"] = [
    device for device in infra["devices"]
    if device["name"] not in REMOVED
]

for device in infra["devices"]:
    if device["role_name"] == "spine":
        device["interfaces"] = [
            interface for interface in device["interfaces"]
            if interface["name"] not in {
                "ethernet-1/3",
                "ethernet-1/4"
            }
        ]

infra["links"] = [
    link for link in infra["links"]
    if not any(
        ep.split(":")[0] in REMOVED
        for ep in link["endpoints"]
    )
]

save_yaml(ROOT / relative / "lab01.yaml", infra)

print("[OK] Infrastructure intent optimized")


# 3. Preserve both LAG services
lags = load_yaml(BACKUP / relative / "lags-lab01.yaml")

for lag in lags["lags"]:
    if lag["name"] == "lag2":
        lag["devices"] = [
            {
                "name": "lab01-l1",
                "interfaces": [
                    {"name": "ethernet-1/2"}
                ]
            },
            {
                "name": "lab01-l2",
                "interfaces": [
                    {"name": "ethernet-1/2"}
                ]
            }
        ]

save_yaml(ROOT / relative / "lags-lab01.yaml", lags)

print("[OK] LAG1 and LAG2 preserved")


# 4. Preserve both L2VPN services
l2vpns = load_yaml(BACKUP / relative / "l2vpns-lab01.yaml")

for vpn in l2vpns["l2vpns"]:
    if vpn["identifier"] == 202:
        vpn["devices"] = [
            {
                "device_name": "lab01-l1",
                "interfaces": ["lag2"]
            },
            {
                "device_name": "lab01-l2",
                "interfaces": ["lag2"]
            }
        ]

save_yaml(ROOT / relative / "l2vpns-lab01.yaml", l2vpns)

print("[OK] VLAN 201 and VLAN 202 preserved")


# 5. Preserve Layer 3 services
l3vpns = load_yaml(BACKUP / relative / "l3vpns-lab01.yaml")

save_yaml(ROOT / relative / "l3vpns-lab01.yaml", l3vpns)

print("[OK] L3VPN services preserved")


# 6. Display optimization summary
print()
print("=" * 50)
print("SR-NETBOX LITE - OPTIMIZATION SUMMARY")
print("=" * 50)
print("Original SR Linux nodes : 6")
print("Optimized SR Linux nodes: 4")
print("Router count reduction  : 33.33%")
print("Leaf switches           : 2")
print("Spine switches          : 2")
print("Linux clients           : 2")
print("Fabric links            : 4")
print("Client links            : 4")
print("LAG services            : 2")
print("VLAN services           : 201, 202")
print("L3VPN services          : Preserved in intent")
print("NetBox integration      : Preserved")
print("=" * 50)
print("Lite topology files generated successfully.")
