# Day 02 — IPv4 Addressing Fundamentals

## Learning objectives

By the end of this lesson, I can:

- Explain how IPv4 addresses are structured.
- Convert between binary and decimal notation.
- Explain subnet masks and CIDR prefixes.
- Identify private and public IPv4 address ranges.
- Calculate network, broadcast and usable host addresses for a conventional subnet.
- Use bitwise AND to identify a network address.
- Explain how a device decides whether a destination is local or remote.
- Explain the role of a default gateway.
- Distinguish static and dynamic IPv4 addressing.
- Inspect IPv4 configuration and routes on Windows.

---

## 1. What is an IP address?

An Internet Protocol (IP) address is a logical address assigned to a network interface. It helps identify the interface within an IP network and allows IP packets to be delivered towards a destination.

An IP address is different from a MAC address:

- IP address: logical addressing used at the network layer.
- MAC address: link-layer address used to deliver frames across a local network link.

An IP address can change when a device connects to a different network or receives a new DHCP lease.

## 2. IPv4 structure

IPv4 uses a 32-bit address. It is written as four decimal octets separated by dots.

Example:

`192.168.0.100`

Each octet contains 8 bits, so each decimal octet ranges from 0 to 255.

The four octets together contain 32 bits:

`192 . 168 . 0 . 100`

## 3. Binary number system

Binary is a base-2 number system that uses only two digits: 0 and 1. Digital systems use binary to represent information.

The place values in an 8-bit octet, from left to right, are:

| Bit position | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Weight | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |

A bit set to 1 contributes its weight; a bit set to 0 contributes zero.

Example:

`00001010` = 8 + 2 = 10

`11000000` = 128 + 64 = 192

## 4. Binary-to-decimal conversion

To convert an 8-bit binary number to decimal:

1. Write the bit weights: 128, 64, 32, 16, 8, 4, 2, 1.
2. Add the weights wherever the corresponding bit is 1.
3. Ignore weights where the bit is 0.

Example:

`01100100`

= 64 + 32 + 4

= 100

## 5. Decimal-to-binary conversion

One method is repeated division by 2:

1. Divide the decimal number by 2.
2. Record the remainder.
3. Continue dividing the quotient by 2 until it reaches zero.
4. Read the remainders from bottom to top.
5. Add leading zeros until the result has eight bits.

Examples:

- 10 = `00001010`
- 100 = `01100100`
- 192 = `11000000`

The IPv4 address `192.168.0.100` in binary is:

`11000000.10101000.00000000.01100100`

## 6. Subnet mask

A subnet mask is a 32-bit value used with an IPv4 address to identify the network portion and the host portion.

Example:

- IP address: `192.168.0.100`
- Subnet mask: `255.255.255.0`

Binary mask:

`11111111.11111111.11111111.00000000`

The first 24 bits identify the network; the remaining 8 bits identify the host portion.

This mask is written in CIDR notation as `/24`.

## 7. Private and public IPv4 addresses

Private IPv4 addresses are used inside private networks and are not globally routed across the public internet.

The three private IPv4 ranges are:

| Private range | CIDR |
|---|---|
| 10.0.0.0 – 10.255.255.255 | 10.0.0.0/8 |
| 172.16.0.0 – 172.31.255.255 | 172.16.0.0/12 |
| 192.168.0.0 – 192.168.255.255 | 192.168.0.0/16 |

Important: Not every address beginning with 172 is private. The private range is specifically 172.16.0.0 through 172.31.255.255.

Public IPv4 addresses are globally routable addresses allocated for use on the internet, subject to routing and network policy.

A home or organizational network commonly uses private addresses internally. Network Address Translation (NAT) can translate traffic between private addresses and an external address. Some networks also use carrier-grade NAT, so a device's network may not have a unique public IPv4 address of its own.

## 8. CIDR notation

Classless Inter-Domain Routing (CIDR) notation writes an IP address followed by a slash and the number of network bits.

Examples:

- `10.0.0.1/8`
- `172.16.5.10/16`
- `192.168.1.20/24`
- `192.168.1.20/25`

For `192.168.0.100/24`, the prefix length is 24 bits. The remaining 8 bits are host bits.

CIDR is the modern way to express network prefixes; it is more flexible than the older class-based addressing approach.

## 9. Network, broadcast and usable host addresses

For a conventional IPv4 subnet such as `192.168.0.0/24`:

| Address type | Address |
|---|---|
| Network address | 192.168.0.0 |
| First traditionally usable host | 192.168.0.1 |
| Last traditionally usable host | 192.168.0.254 |
| Broadcast address | 192.168.0.255 |

A /24 has 8 host bits. The traditional usable-host calculation is:

`2^8 - 2 = 254`

The subtraction accounts for the network and broadcast addresses. This formula describes conventional subnets; special prefixes such as /31 and /32 have different usage rules.

## 10. Bitwise AND and finding the network address

A network address can be calculated by applying a bitwise AND operation between the IP address and subnet mask.

AND rule:

| First bit | Second bit | Result |
|---:|---:|---:|
| 1 | 1 | 1 |
| 1 | 0 | 0 |
| 0 | 1 | 0 |
| 0 | 0 | 0 |

Example:

- IP address: `192.168.10.25`
- Subnet mask: `255.255.255.0`

The mask keeps the first 24 bits and sets the host portion to zero. The resulting network address is:

`192.168.10.0`

Two devices with addresses `192.168.20.40/24` and `192.168.20.80/24` have the same network address, `192.168.20.0/24`, so they belong to the same subnet.

A device at `192.168.21.80/24` belongs to a different subnet.

## 11. Local and remote destinations; default gateway

A device uses its IP address and subnet mask to determine whether a destination is on its local subnet.

- If the destination is local, the device can send traffic directly over the local network.
- If the destination is on another network, the device normally sends the traffic to its configured default gateway.

A default gateway is usually a router that forwards traffic from a local network towards other networks.

Example:

- Laptop A: `192.168.20.40/24`
- Default gateway: `192.168.20.1`
- Remote server: `192.168.30.50/24`

The server is on a different subnet, so Laptop A sends the packet towards its default gateway.

For the first Ethernet frame on the local link:

- Source MAC: Laptop A's network-interface MAC address.
- Destination MAC: the gateway's MAC address.
- Source IP: `192.168.20.40`.
- Destination IP: `192.168.30.50`.

The IP destination remains the remote server while the packet is routed. The link-layer frame is appropriate to the current local link and is replaced at each routed hop. Address translation, if used, can change IP addressing.

If the sender does not already know the gateway's MAC address, it can use ARP (Address Resolution Protocol) to resolve the gateway's IPv4 address to a MAC address on the local network.

## 12. Static and dynamic IPv4 addressing

### Dynamic addressing

Dynamic Host Configuration Protocol (DHCP) automatically provides network configuration to a device. This can include an IPv4 address, subnet mask, default gateway and DNS server.

A DHCP lease is assigned for a period of time and may be renewed.

### Static addressing

A static IP address is configured to remain consistent rather than being dynamically selected from a DHCP pool.

Static addressing or a DHCP reservation is often useful for infrastructure such as servers, printers and network devices that need predictable addresses.

A DHCP reservation is configured on the DHCP server so that a particular device consistently receives a chosen address. This differs from manually configuring a static address on the device itself.

| Dynamic IP | Static IP |
|---|---|
| Automatically assigned by DHCP | Manually configured or reserved |
| Lease-based | Intended to remain consistent |
| Common for client devices | Often used for infrastructure |
| May change over time | Predictable address |

---

# Practical lab — Windows IPv4 configuration

## Commands used

```cmd
ipconfig
ipconfig /all
route print -4
```

## 1. Inspecting the active Wi-Fi adapter

Observed output:

| Parameter | Actual observation |
|---|---|
| Adapter description | Realtek 8852BE Wireless LAN WiFi 6 PCI-E NIC |
| IPv4 address | 10.168.245.97 |
| Subnet mask | 255.255.255.0 |
| CIDR prefix | /24 |
| Calculated network | 10.168.245.0/24 |
| Calculated broadcast | 10.168.245.255 |
| Default gateway (IPv4) | 10.168.245.229 |
| DHCP enabled | Yes |
| DHCP server | 10.168.245.229 |
| DNS server (IPv4) | 10.168.245.229 |

The Wi-Fi IPv4 address is within the private `10.0.0.0/8` range.

The network and broadcast addresses above are calculated from the observed IPv4 address and /24 mask; they were not displayed as separate fields by ipconfig.

## 2. Inspecting virtual network adapters

The computer also displayed these virtual adapters:

| Adapter | IPv4 address | Subnet mask | Gateway shown |
|---|---|---|---|
| VirtualBox Host-Only Ethernet Adapter #2 | 192.168.96.1 | 255.255.255.0 | None |
| VMware VMnet1 | 192.168.29.1 | 255.255.255.0 | None |
| VMware VMnet8 | 192.168.31.1 | 255.255.255.0 | None |

These are separate virtual network interfaces. VirtualBox Host-Only is typically used for communication between the host and appropriately configured virtual machines. VMware VMnet1 is typically host-only, while VMnet8 is typically used for NAT networking.

The host-side virtual adapters showing no default gateway is not, by itself, evidence of a fault.

The Ethernet 3 VirtualBox adapter showed DHCP disabled. The VMware adapters showed DHCP enabled and DHCP server addresses in their respective virtual networks.

## 3. DHCP evidence

The Wi-Fi adapter showed:

- DHCP Enabled: Yes
- DHCP Server: 10.168.245.229
- Lease obtained: 17 December 2026
- Lease expires: 17 December 2026

This is evidence that the Wi-Fi adapter was using DHCP when the command was run.

## 4. Inspecting the IPv4 routing table

The command used was:

```cmd
route print -4
```

The default route observed was:

| Network destination | Netmask | Gateway | Interface |
|---|---|---|---|
| 0.0.0.0 | 0.0.0.0 | 10.168.245.229 | 10.168.245.97 |

The destination `0.0.0.0` with mask `0.0.0.0` represents the default route. It is used when no more specific matching route is selected.

The routing table also showed on-link routes for:

- `10.168.245.0/24` through `10.168.245.97`
- `192.168.29.0/24` through `192.168.29.1`
- `192.168.31.0/24` through `192.168.31.1`
- `192.168.96.0/24` through `192.168.96.1`

On-link indicates that Windows considers the destination network directly reachable through the associated interface. The route table therefore demonstrates that multiple network interfaces and subnets can coexist on one computer.

## Practical observations

1. The active Wi-Fi address was `10.168.245.97/24`, which is different from the `192.168.0.100/24` address observed in the earlier Day 01 lab. Network configuration can change when connecting to a different network.
2. The Wi-Fi adapter received its IPv4 configuration through DHCP.
3. The Wi-Fi default gateway and DHCP server were both `10.168.245.229`.
4. The computer had VirtualBox and VMware virtual network adapters in addition to its Wi-Fi adapter.
5. The IPv4 routing table contained a default route through the Wi-Fi gateway and specific on-link routes for the virtual networks.
6. Several other adapters were disconnected at the time of testing.

## Security and privacy note

Before publishing command output, redact device hostnames, MAC addresses, DHCP client identifiers, public or globally assigned addresses where appropriate, and any other personal or organizational network details. This document intentionally omits those identifiers.

---

# Key takeaways

- IPv4 addresses are 32 bits long and are written as four octets.
- A subnet mask separates the network portion from the host portion.
- CIDR expresses the network prefix length.
- Private IPv4 ranges are 10/8, 172.16/12 and 192.168/16.
- Bitwise AND of an IP address and subnet mask identifies the network address.
- A device uses its subnet information to determine whether a destination is local or remote.
- A default gateway forwards traffic towards other networks.
- ARP can resolve a local IPv4 address to a MAC address.
- DHCP dynamically provides IP configuration; static addressing or DHCP reservations provide predictable addresses.
- A computer can have several network interfaces and routes at the same time.

# Revision questions

1. How many bits are in an IPv4 address?
2. What is the binary value of decimal 10 in an 8-bit octet?
3. What does a /24 prefix mean?
4. Which IPv4 ranges are reserved for private networks?
5. What is the network address of 192.168.10.25/24?
6. How many traditionally usable host addresses are in a /24 subnet?
7. What does a default gateway do?
8. What destination MAC address is used in the first Ethernet frame when sending to a remote subnet?
9. What is the purpose of DHCP?
10. What does the default route 0.0.0.0/0 represent?

## Day 02 completion

This lesson combined IPv4 addressing theory with practical inspection of Windows network configuration and the IPv4 routing table.

**Learning journey:** Learn → Understand → Practice → Document → Share

The next lesson will build on these foundations rather than repeat them.
