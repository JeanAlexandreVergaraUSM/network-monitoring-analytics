import socket
from types import SimpleNamespace

from app.network.interfaces import NetworkInterface, get_ipv4_interfaces


def test_get_ipv4_interfaces(monkeypatch):
    stats = {
        "Ethernet": SimpleNamespace(isup=True),
        "Wi-Fi": SimpleNamespace(isup=False),
    }

    addresses = {
        "Ethernet": [
            SimpleNamespace(
                family=socket.AF_INET,
                address="192.168.1.10",
                netmask="255.255.255.0",
            )
        ],
        "Wi-Fi": [
            SimpleNamespace(
                family=socket.AF_INET,
                address="192.168.2.10",
                netmask="255.255.255.0",
            )
        ],
    }

    monkeypatch.setattr("psutil.net_if_stats", lambda: stats)
    monkeypatch.setattr("psutil.net_if_addrs", lambda: addresses)

    result = get_ipv4_interfaces()

    assert result == [
        NetworkInterface(
            name="Ethernet",
            address="192.168.1.10",
            netmask="255.255.255.0",
            network="192.168.1.0/24",
        )
    ]
