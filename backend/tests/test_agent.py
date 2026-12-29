from unittest.mock import Mock

import pytest

from app import agent
from app.network.discovery import DiscoveredDevice
from app.network.interfaces import NetworkInterface


def test_agent_help(capsys):
    result = agent.main([])

    assert result == 0
    assert "Network Monitoring & Analytics" in capsys.readouterr().out


def test_agent_list_interfaces(monkeypatch, capsys):
    interface = NetworkInterface(
        name="Ethernet",
        address="192.168.1.10",
        netmask="255.255.255.0",
        network="192.168.1.0/24",
    )

    monkeypatch.setattr(
        agent,
        "get_ipv4_interfaces",
        lambda: [interface],
    )

    result = agent.main(["--list-interfaces"])

    assert result == 0
    assert "192.168.1.10" in capsys.readouterr().out


def test_agent_requires_authorization(monkeypatch):
    discover = Mock()
    monkeypatch.setattr(agent, "discover_devices", discover)

    with pytest.raises(SystemExit) as error:
        agent.main(["--interface", "Ethernet"])

    assert error.value.code == 2
    discover.assert_not_called()


def test_agent_discovery(monkeypatch, capsys):
    interface = NetworkInterface(
        name="Ethernet",
        address="192.168.1.10",
        netmask="255.255.255.0",
        network="192.168.1.0/24",
    )

    monkeypatch.setattr(
        agent,
        "get_ipv4_interfaces",
        lambda: [interface],
    )

    discover = Mock(
        return_value=[
            DiscoveredDevice(
                ip_address="192.168.1.1",
                mac_address="02:00:00:00:00:01",
            )
        ]
    )

    monkeypatch.setattr(agent, "discover_devices", discover)

    result = agent.main(["--interface", "Ethernet", "--authorized"])

    assert result == 0
    assert "Devices discovered: 1" in capsys.readouterr().out

    discover.assert_called_once_with(
        interface,
        target="192.168.1.0/24",
        authorized=True,
    )
