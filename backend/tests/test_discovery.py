from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from scapy.all import ARP, Ether

from app.network import discovery
from app.network.discovery import DiscoveredDevice
from app.network.interfaces import NetworkInterface


@pytest.fixture
def interface():
    return NetworkInterface(
        name="Ethernet",
        address="192.168.1.100",
        netmask="255.255.255.0",
        network="192.168.1.0/24",
    )


@pytest.fixture
def adapter(monkeypatch):
    fake_adapter = SimpleNamespace(mac="02:00:00:00:00:10")

    monkeypatch.setattr(
        discovery,
        "resolve_adapter",
        lambda _: fake_adapter,
    )

    return fake_adapter


def test_discover_devices(monkeypatch, interface, adapter):
    def fake_srp(packet, **kwargs):
        sent = list(packet)

        assert [p[ARP].pdst for p in sent] == [
            "192.168.1.1",
            "192.168.1.2",
        ]

        reply = Ether(
            src="02:00:00:00:00:01",
            dst=adapter.mac,
        ) / ARP(
            op=2,
            hwsrc="02:00:00:00:00:01",
            psrc="192.168.1.1",
            hwdst=adapter.mac,
            pdst=interface.address,
        )

        return [(sent[0], reply)], [sent[1]]

    monkeypatch.setattr(discovery, "srp", fake_srp)

    devices = discovery.discover_devices(
        interface,
        target="192.168.1.0/30",
        authorized=True,
    )

    assert devices == [
        DiscoveredDevice(
            ip_address="192.168.1.1",
            mac_address="02:00:00:00:00:01",
        )
    ]


def test_discover_devices_without_responses(monkeypatch, interface, adapter):
    monkeypatch.setattr(
        discovery,
        "srp",
        lambda *args, **kwargs: ([], []),
    )

    devices = discovery.discover_devices(
        interface,
        target="192.168.1.0/30",
        authorized=True,
    )

    assert devices == []


def test_discovery_requires_authorization(monkeypatch, interface):
    send_packets = Mock()

    monkeypatch.setattr(discovery, "srp", send_packets)

    with pytest.raises(PermissionError):
        discovery.discover_devices(interface)

    send_packets.assert_not_called()
