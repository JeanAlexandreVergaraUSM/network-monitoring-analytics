# ARP Discovery Experiment

## Objective

Validate ARP request generation, response processing,
and device discovery on a local IPv4 network.

## Environment

- Windows
- Python 3.12
- Scapy 2.8.0
- Npcap
- Wireshark
- Ethernet interface

## Methodology

1. Identify the active IPv4 interface and subnet.
2. Generate an Ethernet frame containing an ARP request.
3. Send the request to the local gateway.
4. Capture the request and response using Wireshark.
5. Compare the captured response with Scapy's output.
6. Repeat discovery using a restricted target range.

## Results

| Metric | Result |
|---|---|
| ARP request captured | Successful |
| ARP response captured | Successful |
| Gateway MAC resolution | Successful |
| Request capture length | 42 bytes |
| Response capture length | 60 bytes |
| Observed response interval | Approximately 1.063 ms |
| Restricted range discovery | Successful |

## Observations

The ARP request was sent using the Ethernet broadcast
address, while the reply was directed to the monitoring
interface.

The response included the gateway's IPv4 and MAC addresses.
The captured response also contained Ethernet padding.

The observed response interval corresponds to a single
exchange and should not be treated as a performance benchmark.

## Conclusion

The monitoring agent successfully generated ARP requests,
processed responses, and discovered a device on an
authorized local network.
