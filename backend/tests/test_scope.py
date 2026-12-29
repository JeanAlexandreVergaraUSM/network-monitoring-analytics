import pytest

from app.network.interfaces import NetworkInterface
from app.network.scope import get_scan_network


@pytest.fixture
def interface():
    return NetworkInterface(
        name="Ethernet",
        address="192.168.0.10",
        netmask="255.255.254.0",
        network="192.168.0.0/23",
    )


def test_valid_scan_network(interface):
    network = get_scan_network(interface, "192.168.0.0/24")

    assert str(network) == "192.168.0.0/24"


def test_network_outside_local_subnet(interface):
    with pytest.raises(ValueError):
        get_scan_network(interface, "192.168.2.0/24")


def test_network_exceeds_scan_limit(interface):
    with pytest.raises(ValueError):
        get_scan_network(interface)
