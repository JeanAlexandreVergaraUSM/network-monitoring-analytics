# Network Monitoring & Analytics

A modular network monitoring platform for device discovery,
network performance analysis, and incident detection.

## Overview

This project focuses on active network monitoring using standard
networking protocols such as ARP and ICMP.

The main goal is to collect, store, and analyze network metrics
from authorized local networks.

## Planned Features

- IPv4 device discovery using ARP.
- IP and MAC address identification.
- RTT and packet loss measurements using ICMP.
- Historical network metrics.
- Performance analysis and incident detection.
- Web-based monitoring dashboard.
- Simulation mode.

## Current Status

Early development. The initial project structure, monitoring agent,
and development tools are configured.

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
