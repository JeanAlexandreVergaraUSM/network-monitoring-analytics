from dataclasses import dataclass
from ipaddress import IPv4Address

from scapy.all import ARP, Ether, conf, srp

from app.network.interfaces import NetworkInterface
from app.network.scope import get_scan_network


@dataclass(frozen=True)
class DiscoveredDevice:
    ip_address: str
    mac_address: str


def resolve_adapter(interface: NetworkInterface):
    adapters = [
        adapter for adapter in conf.ifaces.values() if adapter.ip == interface.address
    ]

    if len(adapters) != 1:
        raise RuntimeError("Unable to identify the network adapter")

    return adapters[0]


def discover_devices(
    interface: NetworkInterface,
    target: str | None = None,
    *,
    authorized: bool = False,
) -> list[DiscoveredDevice]:
    if not authorized:
        raise PermissionError("Network discovery requires authorization")

    network = get_scan_network(interface, target)
    adapter = resolve_adapter(interface)

    targets = [str(host) for host in network.hosts() if str(host) != interface.address]

    if not targets:
        return []

    packet = Ether(
        src=adapter.mac,
        dst="ff:ff:ff:ff:ff:ff",
    ) / ARP(
        hwsrc=adapter.mac,
        psrc=interface.address,
        pdst=targets,
    )

    answered, _ = srp(
        packet,
        iface=adapter,
        timeout=2,
        inter=0.01,
        retry=0,
        verbose=False,
    )

    devices = set()

    for sent, received in answered:
        if not received.haslayer(ARP):
            continue

        reply = received[ARP]

        if reply.op != 2 or reply.psrc != sent[ARP].pdst:
            continue

        devices.add(
            DiscoveredDevice(
                ip_address=reply.psrc,
                mac_address=reply.hwsrc,
            )
        )

    return sorted(
        devices,
        key=lambda device: IPv4Address(device.ip_address),
    )
