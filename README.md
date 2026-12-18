# SR-NetBox-Lite

## Lightweight Intent-Based Network Automation Using SR Linux, NetBox, and Ansible

**Student:** Assem Ahmad

**University:** An-Najah National University

**Supervisor:** Jehad Hamamra

## Project Overview

SR-NetBox-Lite is an academic extension of the
SR Linux and NetBox demonstration project.

The project implements a lightweight network automation
environment suitable for resource-constrained virtual machines.

## Technologies

- Nokia SR Linux
- Containerlab
- NetBox
- Ansible
- Docker
- Python
- Ubuntu Server
- VirtualBox

## Network Topology

The optimized topology consists of:

- 2 Leaf routers
- 2 Spine routers
- 2 Linux clients
- 4 Leaf-Spine interconnections
- NetBox and supporting services

## Implemented Improvements

### Lightweight Network Topology

The original six-router topology was reduced to four
routers, representing a 33.3% reduction in router count.

### Optimized Device Type Import

A Python script imports the required Nokia device types
and interface templates using the NetBox REST API.

### OpenAPI Schema Caching

Local OpenAPI schema caching resolves the observed
Ansible dynamic inventory timeout.

### Automated Intent Generation

Infrastructure and service intents are generated
automatically from NetBox inventory data.

### Automated Network Health Monitoring

A Python monitoring tool retrieves device information
from NetBox and checks management IP reachability
using ICMP.

Features:

- Dynamic device discovery
- Management IP extraction
- Reachability checks
- UP and DOWN status reporting
- Timestamped JSONL reports

## Experimental Results

| Metric | Observed Result |
|---|---|
| Original SR Linux routers | 6 |
| Optimized SR Linux routers | 4 |
| Router count reduction | 33.3% |
| Discovered network devices | 4 |
| Generated intent files | 7 |
| Dynamic inventory execution | 11.114 seconds |
| Normal management reachability | 4/4 |
| Normal reachability percentage | 100% |

## Health Monitoring

After deploying and initializing the lab, provide a
valid NetBox API token through the NETBOX_TOKEN
environment variable.

Run:

    python3 scripts/health_monitor.py

Reports are stored locally in:

    results/health_history.jsonl

## Project Status and Limitations

Topology deployment, NetBox integration, dynamic
inventory discovery, intent generation, and normal
management reachability monitoring were demonstrated.

Automated configuration deployment was attempted
but did not complete successfully.

End-to-end VPN connectivity was not verified.

Health monitoring measures ICMP management
reachability, not complete device or service health.

Automatic self-healing is not implemented.

This publication copy requires local credentials and
sanitized initialization configuration before redeployment.

## Original Project

https://github.com/srl-labs/srl-netbox-demo

This academic project extends the original demonstration.
Original authorship and applicable licenses are retained.
