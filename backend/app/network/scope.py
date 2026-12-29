from ipaddress import IPv4Network

from app.network.interfaces import NetworkInterface

MAX_SCAN_ADDRESSES = 256


def get_scan_network(
    interface: NetworkInterface,
    target: str | None = None,
) -> IPv4Network:
    local_network = IPv4Network(interface.network)
    scan_network = IPv4Network(target) if target else local_network

    if not scan_network.subnet_of(local_network):
        raise ValueError("Target network is outside the local subnet")

    if scan_network.num_addresses > MAX_SCAN_ADDRESSES:
        raise ValueError("Target network exceeds the maximum scan size")

    return scan_network
