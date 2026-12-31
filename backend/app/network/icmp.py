from dataclasses import dataclass
from datetime import UTC, datetime
from ipaddress import IPv4Address, IPv4Network
from statistics import fmean

from icmplib import ping

from app.network.interfaces import NetworkInterface
from app.network.scope import get_scan_network


@dataclass(frozen=True)
class ICMPMeasurement:
    ip_address: str
    timestamp: datetime
    packets_sent: int
    rtts: tuple[float, ...]

    @property
    def packets_received(self) -> int:
        return len(self.rtts)

    @property
    def packet_loss_percent(self) -> float:
        return (1 - self.packets_received / self.packets_sent) * 100

    @property
    def min_rtt_ms(self) -> float | None:
        return min(self.rtts) if self.rtts else None

    @property
    def avg_rtt_ms(self) -> float | None:
        return fmean(self.rtts) if self.rtts else None

    @property
    def max_rtt_ms(self) -> float | None:
        return max(self.rtts) if self.rtts else None

    @property
    def is_reachable(self) -> bool:
        return self.packets_received > 0


def measure_host(
    interface: NetworkInterface,
    ip_address: str,
    *,
    count: int = 5,
    authorized: bool = False,
) -> ICMPMeasurement:
    if not authorized:
        raise PermissionError("Monitoring requires explicit authorization.")

    if not 1 <= count <= 10:
        raise ValueError("Packet count must be between 1 and 10.")

    address = IPv4Address(ip_address)
    network = IPv4Network(interface.network)

    get_scan_network(interface, f"{address}/32")

    if network.prefixlen <= 30 and address in (
        network.network_address,
        network.broadcast_address,
    ):
        raise ValueError("Target must be a usable host address.")

    if address == IPv4Address(interface.address):
        raise ValueError("Cannot monitor the local interface.")

    host = ping(
        str(address),
        count=count,
        interval=1,
        timeout=1,
        source=interface.address,
        payload_size=32,
    )

    if host.packets_sent != count:
        raise RuntimeError("Not all ICMP requests were transmitted.")

    return ICMPMeasurement(
        ip_address=str(address),
        timestamp=datetime.now(UTC),
        packets_sent=host.packets_sent,
        rtts=tuple(host.rtts),
    )
