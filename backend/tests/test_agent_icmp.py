from datetime import UTC, datetime
from unittest.mock import Mock

import pytest

from app import agent
from app.network.icmp import ICMPMeasurement
from app.network.interfaces import NetworkInterface


@pytest.fixture
def interface(monkeypatch):
    interface = NetworkInterface(
        name="Ethernet",
        address="192.168.1.10",
        netmask="255.255.255.0",
        network="192.168.1.0/24",
    )

    monkeypatch.setattr(agent, "get_ipv4_interfaces", lambda: [interface])
    return interface


@pytest.fixture
def measure_mock(monkeypatch):
    mock = Mock()
    monkeypatch.setattr(agent, "measure_host", mock)
    return mock


@pytest.mark.parametrize(
    ("rtts", "status", "average"),
    [
        ((1.0, 2.0, 3.0, 4.0, 5.0), "Reachable", "3.000 ms"),
        ((), "No response", "N/A"),
    ],
)
def test_agent_ping(
    interface, measure_mock, monkeypatch, capsys, rtts, status, average
):
    measure_mock.return_value = ICMPMeasurement(
        ip_address="192.168.1.1",
        timestamp=datetime.now(UTC),
        packets_sent=5,
        rtts=rtts,
    )

    discovery_mock = Mock()
    monkeypatch.setattr(agent, "discover_devices", discovery_mock)

    result = agent.main(
        [
            "--interface",
            "Ethernet",
            "--ping",
            "192.168.1.1",
            "--authorized",
        ]
    )

    output = capsys.readouterr().out

    assert result == 0
    assert f"Status: {status}" in output
    assert f"Average RTT: {average}" in output

    measure_mock.assert_called_once_with(
        interface,
        "192.168.1.1",
        authorized=True,
    )

    discovery_mock.assert_not_called()


def test_agent_ping_requires_authorization(measure_mock):
    with pytest.raises(SystemExit) as error:
        agent.main(["--interface", "Ethernet", "--ping", "192.168.1.1"])

    assert error.value.code == 2
    measure_mock.assert_not_called()


def test_agent_ping_requires_interface(measure_mock):
    with pytest.raises(SystemExit) as error:
        agent.main(["--ping", "192.168.1.1", "--authorized"])

    assert error.value.code == 2
    measure_mock.assert_not_called()


@pytest.mark.parametrize(
    "extra_args",
    [
        ["--list-interfaces"],
        ["--target", "192.168.1.0/24"],
    ],
)
def test_agent_ping_conflicting_arguments(measure_mock, extra_args):
    with pytest.raises(SystemExit) as error:
        agent.main(
            [
                "--interface",
                "Ethernet",
                "--ping",
                "192.168.1.1",
                "--authorized",
                *extra_args,
            ]
        )

    assert error.value.code == 2
    measure_mock.assert_not_called()


def test_agent_ping_measurement_error(interface, measure_mock, capsys):
    measure_mock.side_effect = RuntimeError("ICMP transmission failed.")

    with pytest.raises(SystemExit) as error:
        agent.main(
            [
                "--interface",
                "Ethernet",
                "--ping",
                "192.168.1.1",
                "--authorized",
            ]
        )

    assert error.value.code == 1
    assert "ICMP transmission failed." in capsys.readouterr().err
