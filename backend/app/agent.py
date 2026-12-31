import argparse

from icmplib import ICMPLibError

from app.network.discovery import discover_devices
from app.network.icmp import ICMPMeasurement, measure_host
from app.network.interfaces import get_ipv4_interfaces
from app.network.scope import get_scan_network


def format_rtt(value: float | None) -> str:
    return f"{value:.3f} ms" if value is not None else "N/A"


def print_measurement(measurement: ICMPMeasurement) -> None:
    status = "Reachable" if measurement.is_reachable else "No response"

    print(f"IP address: {measurement.ip_address}")
    print(f"Timestamp: {measurement.timestamp.isoformat()}")
    print(f"Status: {status}")
    print(f"Packets sent: {measurement.packets_sent}")
    print(f"Packets received: {measurement.packets_received}")
    print(f"Packet loss: {measurement.packet_loss_percent:.1f}%")
    print(f"Minimum RTT: {format_rtt(measurement.min_rtt_ms)}")
    print(f"Average RTT: {format_rtt(measurement.avg_rtt_ms)}")
    print(f"Maximum RTT: {format_rtt(measurement.max_rtt_ms)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Network Monitoring & Analytics")

    parser.add_argument("--list-interfaces", action="store_true")
    parser.add_argument("--interface", help="Network interface name")
    parser.add_argument("--target", help="Target network in CIDR notation")
    parser.add_argument(
        "--ping",
        metavar="IP",
        help="Measure ICMP performance for a local IPv4 host.",
    )
    parser.add_argument(
        "--authorized",
        action="store_true",
        help="Confirm authorization to scan the target network",
    )

    args = parser.parse_args(argv)

    if args.ping is not None:
        if args.list_interfaces or args.target is not None:
            parser.error(
                "--ping cannot be combined with --list-interfaces or --target."
            )

    if args.list_interfaces:
        interfaces = get_ipv4_interfaces()

        for interface in interfaces:
            print(f"{interface.name:<20}{interface.address:<18}{interface.network}")

        return 0

    if not args.interface:
        if args.ping is not None:
            parser.error("--ping requires --interface.")

        parser.print_help()
        return 0

    if not args.authorized:
        parser.error("Network discovery requires authorization")

    interfaces = [
        interface
        for interface in get_ipv4_interfaces()
        if interface.name == args.interface
    ]

    if len(interfaces) != 1:
        parser.error("Unable to identify a unique IPv4 interface")

    interface = interfaces[0]

    if args.ping is not None:
        print("Network Monitoring & Analytics")
        print(f"Interface: {interface.name}")
        print("Measuring ICMP performance...\n")

        try:
            measurement = measure_host(
                interface,
                args.ping,
                authorized=args.authorized,
            )

        except (ValueError, RuntimeError, OSError, ICMPLibError) as error:
            parser.exit(1, f"Error: {error}\n")

        print_measurement(measurement)
        return 0

    try:
        network = get_scan_network(interface, args.target)

        print("Network Monitoring & Analytics")
        print(f"Interface: {interface.name}")
        print(f"Network: {network}")
        print("Discovering devices...\n")

        devices = discover_devices(
            interface,
            target=str(network),
            authorized=args.authorized,
        )

    except (ValueError, RuntimeError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")

    print(f"{'IP Address':<18} {'MAC Address'}")
    print("-" * 40)

    for device in devices:
        print(f"{device.ip_address:<18} {device.mac_address}")

    print(f"\nDevices discovered: {len(devices)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
