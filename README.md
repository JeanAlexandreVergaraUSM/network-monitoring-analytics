# Network Monitoring & Analytics

A modular network monitoring platform for device discovery,
network performance analysis, and incident detection.

## Overview

This project focuses on active network monitoring using standard
networking protocols such as ARP and ICMP.

The main goal is to collect, store, and analyze network metrics
from authorized local networks.

## Implemented Features

- Automatic detection of active IPv4 network interfaces.
- IP address and subnet identification.
- ARP-based device discovery.
- IP and MAC address extraction.
- Network scope validation.
- Explicit scan authorization.
- Command-line interface.
- Automated tests with simulated network responses.

## Planned Features

- ICMP-based latency and packet loss measurements.
- Periodic network monitoring.
- Historical metrics storage.
- Statistical performance analysis.
- Incident detection and alerts.
- Web-based dashboard.
- Simulation mode.

## Current Status

The network discovery module is operational and has been
validated using Scapy, Npcap, and Wireshark on Windows.

## Getting Started

### Requirements

- Python 3.12
- Git

### Installation

```bash
git clone https://github.com/JeanAlexandreVergaraUSM/network-monitoring-analytics.git
cd network-monitoring-analytics
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project:

```bash
cd backend
python -m pip install -e ".[dev]"
```

### Usage

```bash
python -m app.agent
```

### Testing

```bash
python -m pytest
ruff check .
ruff format --check .
```

## License

This project is licensed under the MIT License.
