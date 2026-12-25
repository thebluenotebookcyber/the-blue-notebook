# Day 04 — Ethernet, MAC Addresses & ARP

## Learning objectives

By the end of this day, I learned to:

- Explain Ethernet and the role of Layer 2.
- Understand MAC addresses and Ethernet frames.
- Explain how ARP resolves IPv4 addresses to MAC addresses on a local network.
- Describe how switches learn MAC addresses and forward frames.
- Distinguish the roles of IP addresses and MAC addresses.
- Trace the basic journey of a packet to a remote destination.
- Use Windows networking commands to inspect ARP entries, routes, gateway reachability, and network hops.

## 1. Ethernet

Ethernet is a family of technologies commonly used to connect devices in wired Local Area Networks (LANs). It defines how devices format and transmit data in Ethernet frames.

Ethernet is associated with the Physical Layer (Layer 1) and Data Link Layer (Layer 2) of the OSI model:

- Layer 1 deals with transmitting bits over the physical medium.
- Layer 2 handles local link delivery using frames and MAC addresses.

## 2. MAC addresses

MAC means **Media Access Control**.

A standard MAC-48 address is 48 bits (6 bytes) long and is commonly written as six hexadecimal pairs, for example:

`A4:5E:60:12:AB:9F`

A MAC address is used for Layer 2 communication on a local network. Switches use destination MAC addresses to decide where to forward Ethernet frames.

Important notes:

- A MAC address is associated with a network interface.
- MAC addresses are usually represented in hexadecimal.
- A MAC address is not an IP address; the two operate at different layers.
- MAC addresses can sometimes be changed or randomized by software, so they should not be treated as permanent proof of a device's identity.

## 3. Ethernet frames

An Ethernet frame is the Layer 2 data unit carried over an Ethernet link.

A simplified Ethernet II frame contains:

| Field | Purpose |
|---|---|
| Destination MAC | Identifies the intended Layer 2 recipient on the link |
| Source MAC | Identifies the sending interface on the link |
| EtherType | Identifies the type of payload, such as IPv4 or IPv6 |
| Payload | Carries the encapsulated data |
| FCS | Frame Check Sequence used for error detection |

For a standard untagged Ethernet II frame, the header is 14 bytes and the FCS is 4 bytes. The usual payload range is 46–1500 bytes.

## 4. ARP — Address Resolution Protocol

ARP is used by IPv4 devices on a local network to discover the MAC address associated with a known IPv4 address.

### Basic ARP process

1. A device checks its ARP cache for an existing IP-to-MAC mapping.
2. If there is no usable entry, it sends an ARP Request as a local broadcast.
3. The device configured with the requested IPv4 address can send an ARP Reply containing its MAC address.
4. The sender can cache the mapping for later communication.

ARP resolves a local-link IPv4 neighbour. It does not discover the MAC address of a remote internet server across routers.

**IPv6 does not use ARP.** IPv6 uses Neighbor Discovery Protocol (NDP), which operates using ICMPv6.

## 5. Switches and MAC address learning

A Layer 2 switch connects devices in a LAN and forwards Ethernet frames using its MAC address table (also called a CAM table).

A switch learns by examining the **source MAC address** of an incoming frame and recording the port on which that frame arrived.

Typical forwarding behaviour:

- **Known unicast:** forwards the frame through the port associated with the destination MAC.
- **Unknown unicast:** floods the frame through eligible ports in the same VLAN, except the incoming port.
- **Broadcast:** floods the frame through eligible ports in the same VLAN, except the incoming port.

A router separates Layer 2 broadcast domains. VLANs also provide Layer 2 segmentation.

## 6. IP addresses and MAC addresses work together

### When the destination is on the same subnet

The sender resolves the destination device's MAC address using ARP (if it does not already have a usable mapping), then sends the frame to that destination MAC.

### When the destination is on a different network

The sender sends the Ethernet frame to the **default gateway's MAC address**. The IP packet still carries the remote server's destination IP address.

The router removes the incoming Layer 2 frame, examines the IP packet, makes a routing decision, and encapsulates the packet in a new Layer 2 frame for the next link.

The source and destination MAC addresses therefore change from link to link. The IP source and destination normally remain the same end-to-end, unless a function such as NAT modifies them.

## 7. A simplified packet journey

Example network:

- Laptop IPv4 address: `192.168.1.10/24`
- Default gateway: `192.168.1.1`
- Illustrative remote server IPv4 address: `93.184.216.34`

When the laptop opens an HTTPS website:

1. The device obtains the server IP address through DNS, if it is not already cached.
2. It checks whether the destination IP is in its local subnet.
3. Since the example server is outside `192.168.1.0/24`, the laptop uses its default gateway.
4. If needed, ARP discovers the gateway's MAC address.
5. The laptop creates an Ethernet frame addressed to the gateway's MAC. The IP packet's destination remains the remote server IP.
6. The switch forwards the frame to the router.
7. The router checks its routing table and forwards the packet in a new Layer 2 frame on the next link.
8. The process continues across the network until the destination is reached; replies travel back through the network.

DNS commonly uses UDP port 53. Traditional HTTP/1.1 and HTTP/2 over TLS use TCP port 443; HTTP/3 uses QUIC over UDP.

## 8. Windows practical lab

The following observations are from the Windows networking lab performed for Day 04. Private MAC addresses and device identifiers are intentionally omitted.

### A. Inspect interface configuration — `ipconfig /all`

Observed active Wi-Fi configuration:

| Field | Observation |
|---|---|
| IPv4 address | `192.168.0.107` |
| Subnet mask | `255.255.255.0` (`/24`) |
| Default gateway | `192.168.0.1` |
| DHCP enabled | Yes |
| DHCP server | `192.168.0.1` |
| DNS server | `192.168.0.1` |

The corresponding local network is `192.168.0.0/24`, with broadcast address `192.168.0.255`.

The machine also showed virtual network interfaces for VirtualBox and VMware. These had separate private subnets and were not the active Wi-Fi default route.

### B. Inspect the ARP cache — `arp -a`

Observed:

- The Wi-Fi interface was listed with IPv4 address `192.168.0.107`.
- A dynamic ARP entry existed for the default gateway `192.168.0.1`.
- Another dynamic entry existed for `192.168.0.104`.
- A broadcast entry appeared for `192.168.0.255`.

Interpretation:

- The dynamic gateway entry is evidence that the laptop had learned a local IPv4-to-MAC mapping for its gateway.
- The entry for `192.168.0.104` shows another local mapping, but the ARP table alone does not identify what device owns that address.
- MAC values are omitted from this public documentation.

### C. Inspect the routing table — `route print -4`

The default route showed:

| Field | Observed value |
|---|---|
| Network destination | `0.0.0.0` |
| Netmask | `0.0.0.0` |
| Gateway | `192.168.0.1` |
| Interface | `192.168.0.107` |
| Metric | `40` |

This is the default route. It is used when no more specific route matches the destination.

The table also showed on-link routes for the Wi-Fi network and the VirtualBox/VMware virtual networks. An on-link route indicates that Windows considers the destination network directly reachable through that interface.

### D. Test gateway reachability — `ping 192.168.0.1`

The successful test returned four replies:

- Packets sent: 4
- Packets received: 4
- Packet loss: 0%
- Minimum: 3 ms
- Maximum: 5 ms
- Average: 3 ms (as reported by Windows)

Interpretation: the configured default gateway responded to ICMP echo requests at the time of the test.

**Troubleshooting correction:** An earlier ping was sent to `192.168.1.1`, which was not the configured gateway for this Wi-Fi interface. That test had 100% packet loss. It did not establish that the real gateway was down. Checking `ipconfig /all` revealed the correct gateway, and the corrected test to `192.168.0.1` succeeded.

### E. Trace the route — `tracert -d 8.8.8.8`

Observed route:

- First hop: `192.168.0.1`
- Intermediate hops: `150.107.27.213`, `150.107.27.97`, `72.14.219.218`, `192.178.110.123`, `209.85.250.139`
- Final hop: `8.8.8.8`
- Result: trace complete

Interpretation:

- The first hop matched the configured default gateway.
- The trace showed multiple Layer 3 hops between the laptop and the destination.
- The destination responded and the trace completed at the time of testing.
- Traceroute does not reveal every physical network detail, and a hop's IP address alone does not identify the organisation or device owner.

## 9. Key takeaways

- Ethernet frames are Layer 2 data units.
- MAC addresses are used for local-link delivery.
- ARP resolves IPv4 neighbours on the local network.
- Switches learn source MAC addresses and associate them with ports.
- A known unicast frame is forwarded to the learned destination port.
- Unknown unicast and broadcast frames are flooded within the relevant VLAN, excluding the incoming port.
- For a remote destination, the laptop sends the frame to its gateway's MAC address.
- Routers forward IP packets between networks and create new Layer 2 frames for outgoing links.
- The default route is represented by destination `0.0.0.0` and mask `0.0.0.0`.
- NDP is used for IPv6 neighbour discovery instead of ARP.

## 10. Revision checklist

- [x] Explain Ethernet and MAC addresses.
- [x] Describe the main fields in an Ethernet II frame.
- [x] Explain the ARP request and reply process.
- [x] Explain switch MAC learning and forwarding.
- [x] Distinguish IP addressing from MAC addressing.
- [x] Explain how a router forwards a packet to another network.
- [x] Inspect the ARP cache and routing table in Windows.
- [x] Test the default gateway and trace a route to an external destination.
- [x] Complete the Day 04 final revision quiz (10/10).

---

**Learning approach:** Learn → Understand → Practice → Document → Share

*Day 04 completed as part of The Blue Notebook — Networking Fundamentals.*
