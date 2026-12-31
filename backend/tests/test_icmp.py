from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.network import icmp
from app.network.interfaces import NetworkInterface


@pytest.fixture
def interface():
    return NetworkInterface(
        name="Ethernet",
        address="192.168.1.10",
        netmask="255.255.255.0",
        network="192.168.1.0/24",
    )


@pytest.fixture
def ping_mock(monkeypatch):
    mock = Mock()
    monkeypatch.setattr(icmp, "ping", mock)
    return mock


def test_measure_host(interface, ping_mock):
    ping_mock.return_value = SimpleNamespace(
        packets_sent=5,
        rtts=[0.0, 1.0, 2.0, 3.0, 4.0],
    )

    result = icmp.measure_host(
        interface,
        "192.168.1.1",
        authorized=True,
    )

    assert result.ip_address == "192.168.1.1"
    assert result.packets_sent == 5
    assert result.packets_received == 5
    assert result.packet_loss_percent == 0.0
    assert result.min_rtt_ms == 0.0
    assert result.avg_rtt_ms == 2.0
    assert result.max_rtt_ms == 4.0
    assert result.is_reachable is True

    ping_mock.assert_called_once_with(
        "192.168.1.1",
        count=5,
        interval=1,
        timeout=1,
        source="192.168.1.10",
        payload_size=32,
    )


def test_measure_host_partial_packet_loss(interface, ping_mock):
    ping_mock.return_value = SimpleNamespace(
        packets_sent=5,
        rtts=[2.0, 4.0, 6.0],
    )

    result = icmp.measure_host(
        interface,
        "192.168.1.1",
        authorized=True,
    )

    assert result.packets_received == 3
    assert result.packet_loss_percent == pytest.approx(40.0)
    assert result.avg_rtt_ms == 4.0
    assert result.is_reachable is True


def test_measure_host_without_responses(interface, ping_mock):
    ping_mock.return_value = SimpleNamespace(
        packets_sent=5,
        rtts=[],
    )

    result = icmp.measure_host(
        interface,
        "192.168.1.1",
        authorized=True,
    )

    assert result.packets_received == 0
    assert result.packet_loss_percent == 100.0
    assert result.min_rtt_ms is None
    assert result.avg_rtt_ms is None
    assert result.max_rtt_ms is None
    assert result.is_reachable is False


def test_measure_host_requires_authorization(interface, ping_mock):
    with pytest.raises(PermissionError):
        icmp.measure_host(interface, "192.168.1.1")

    ping_mock.assert_not_called()


@pytest.mark.parametrize(
    "target",
    [
        "192.168.2.1",
        "192.168.1.0",
        "192.168.1.255",
        "192.168.1.10",
    ],
)
def test_measure_host_invalid_target(interface, ping_mock, target):
    with pytest.raises(ValueError):
        icmp.measure_host(interface, target, authorized=True)

    ping_mock.assert_not_called()


@pytest.mark.parametrize("count", [0, 11])
def test_measure_host_invalid_count(interface, ping_mock, count):
    with pytest.raises(ValueError):
        icmp.measure_host(
            interface,
            "192.168.1.1",
            count=count,
            authorized=True,
        )

    ping_mock.assert_not_called()


def test_measure_host_incomplete_transmission(interface, ping_mock):
    ping_mock.return_value = SimpleNamespace(
        packets_sent=3,
        rtts=[1.0, 2.0],
    )

    with pytest.raises(RuntimeError):
        icmp.measure_host(
            interface,
            "192.168.1.1",
            authorized=True,
        )
