# System Architecture

The system follows a modular architecture with an independent
monitoring agent and a web-based visualization platform.

## Planned Architecture

```mermaid
flowchart TD
    A[Local Network] <-->|ARP / ICMP| B[Monitoring Agent]
    B --> C[Analytics and Alerts]
    B --> D[(PostgreSQL)]
    C <-->|Metrics and incidents| D
    D <--> E[FastAPI]
    E <-->|REST API| F[React Dashboard]
```

## Components

- Network Discovery: discovers devices using ARP.
- Network Collector: collects performance metrics using ICMP.
- Analytics: processes historical network measurements.
- Alert Manager: detects and records network incidents.
- Database: stores devices, metrics, and incidents.
- API: exposes monitoring data.
- Dashboard: displays network performance and device status.

## Scope

The initial implementation focuses on authorized IPv4 local
networks. Additional protocols and distributed monitoring
will be considered in future releases.
