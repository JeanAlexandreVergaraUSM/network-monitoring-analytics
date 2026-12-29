import ipaddress
import socket
from dataclasses import dataclass

import psutil


@dataclass(frozen=True)
class NetworkInterface:
    name: str
    address: str
    netmask: str
    network: str


def get_ipv4_interfaces() -> list[NetworkInterface]:
    interfaces = []
    stats = psutil.net_if_stats()

    for name, addresses in psutil.net_if_addrs().items():
        if name not in stats or not stats[name].isup:
            continue

        for addr in addresses:
            if addr.family != socket.AF_INET or not addr.netmask:
                continue

            interface = ipaddress.IPv4Interface(f"{addr.address}/{addr.netmask}")

            if interface.ip.is_loopback:
                continue

            interfaces.append(
                NetworkInterface(
                    name=name,
                    address=str(interface.ip),
                    netmask=addr.netmask,
                    network=str(interface.network),
                )
            )

    return interfaces
