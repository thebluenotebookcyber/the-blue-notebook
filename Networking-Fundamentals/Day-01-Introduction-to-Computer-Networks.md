# Day 01 — Introduction to Computer Networks

**Learning path:** Networking Fundamentals  
**Level:** Beginner  
**Environment:** Windows 11  
**Tools:** Windows Command Prompt (CMD)  
**Project:** The Blue Notebook

---

## 1. Learning objectives

By the end of this lab, I aimed to:

- Understand what a computer network is.
- Identify basic network components.
- Inspect the network configuration of a Windows computer.
- Test the local TCP/IP stack and connectivity to the default gateway.
- Perform a basic DNS lookup.

## 2. Concepts learned

### What is a computer network?

A computer network is a group of connected devices that communicate and share information or resources.

Examples include sharing files, accessing websites, sending email, connecting printers, and communicating with servers.

### Basic network components

| Component | Purpose |
|---|---|
| Client | Requests a service or resource. |
| Server | Provides services or resources. |
| Router | Connects different IP networks and forwards traffic between them. |
| Switch | Connects devices within a local network and forwards frames to the appropriate device. |

### LAN and WAN

- **LAN (Local Area Network):** A network covering a limited area, such as a home, office, or campus.
- **WAN (Wide Area Network):** A network that connects locations or networks across larger geographical areas.

## 3. Practical lab 1 — Inspect network configuration

**Command:**

```cmd
ipconfig
```

This command displays the IP configuration of Windows network adapters.

### Observed active Wi-Fi configuration

| Field | Observed value |
|---|---|
| IPv4 address | `192.168.0.100` |
| Subnet mask | `255.255.255.0` |
| Default gateway | `192.168.0.1` |

I also noticed several virtual and disconnected network adapters. The presence of multiple adapters is expected on a computer with virtualisation software and other networking components installed.

## 4. Practical lab 2 — Test the local networking stack

**Command:**

```cmd
ping 127.0.0.1
```

### Result

- Packets sent: 4
- Packets received: 4
- Packets lost: 0 (0% loss)
- Reported response time: less than 1 ms

### Observation

The loopback test succeeded. `127.0.0.1` is an IPv4 loopback address used by a computer to communicate with its own TCP/IP networking stack. This test does not verify connectivity to another device or to the internet.

## 5. Practical lab 3 — Test default gateway connectivity

**Command:**

```cmd
ping 192.168.0.1
```

### Result

- Packets sent: 4
- Packets received: 4
- Packets lost: 0 (0% loss)
- Minimum response time: 1 ms
- Maximum response time: 9 ms
- Average response time: 4 ms

### Observation

The laptop received replies from `192.168.0.1`, its configured default gateway. This confirms that the laptop could reach the gateway over the local network at the time of the test. It does not, by itself, prove that internet access is working.

## 6. Practical lab 4 — Inspect detailed network configuration

**Command:**

```cmd
ipconfig /all
```

This command displays detailed configuration for each network adapter.

### Active Wi-Fi adapter

| Field | Observed value |
|---|---|
| Adapter description | Realtek 8852BE Wireless LAN WiFi 6 PCI-E NIC |
| Physical (MAC) address | Redacted in this public documentation |
| DHCP enabled | Yes |
| IPv4 address | `192.168.0.100` |
| Subnet mask | `255.255.255.0` |
| Default gateway | `192.168.0.1` |
| DHCP server | `192.168.0.1` |
| DNS server shown | `192.168.0.1` |

### Concepts identified

- **MAC address:** A link-layer address used for communication on a local network. It can be changed or randomized in some configurations, so it should not be treated as an immutable device identity.
- **DHCP (Dynamic Host Configuration Protocol):** Automatically supplies network configuration, such as an IP address, subnet mask, gateway, and DNS server.
- **DNS (Domain Name System):** Resolves domain names into IP addresses.
- **Default gateway:** The next-hop device a host generally uses to reach destinations outside its local IP network.

### DHCP process — DORA

The common four-step DHCP address allocation process is:

1. **Discover** — the client looks for a DHCP server.
2. **Offer** — a DHCP server offers configuration.
3. **Request** — the client requests the offered configuration.
4. **Acknowledge** — the server confirms the lease.

In this configuration, the Wi-Fi adapter lists `192.168.0.1` as its DHCP server.

## 7. Practical lab 5 — Perform a DNS lookup

**Command:**

```cmd
nslookup youtube.com
```

### Observed output summary

- DNS server address: `192.168.0.1`
- Query name: `youtube.com`
- Returned IPv4 addresses included:
  - `192.178.211.136`
  - `192.178.211.93`
  - `192.178.211.190`
  - `192.178.211.91`
- Multiple IPv6 addresses were also returned.

### Observation

The DNS lookup successfully returned addresses for `youtube.com`.

The output displayed `Server: UnKnown`. This means Windows did not display a hostname for the DNS server; it does not mean the lookup failed.

The response was labelled `Non-authoritative answer`, which is normal when a recursive resolver returns an answer rather than the response coming directly from the domain's authoritative DNS server.

The presence of both IPv4 and IPv6 results introduced the two IP protocol versions. They will be studied in a later lesson.

## 8. Virtual networking observations

The computer also showed these virtual adapters:

| Adapter | Observed address | General purpose |
|---|---|---|
| VirtualBox Host-Only Ethernet Adapter #2 | `192.168.96.1` | Host-only communication between the host and virtual machines on that virtual network. |
| VMware VMnet1 | `192.168.29.1` | VMware host-only virtual network. |
| VMware VMnet8 | `192.168.31.1` | VMware NAT virtual network. |

These adapters use separate address ranges from the active Wi-Fi network. Their presence is consistent with virtualisation software being installed. The exact VM connectivity should be verified in the virtualisation settings and with later practical tests.

## 9. Commands practised

```cmd
ipconfig
ipconfig /all
ping 127.0.0.1
ping 192.168.0.1
nslookup youtube.com
```

## 10. Key takeaways

1. A network allows connected devices to communicate and share resources.
2. Clients request services; servers provide them.
3. Routers connect different IP networks; switches connect devices within a LAN.
4. `ipconfig` and `ipconfig /all` help inspect Windows network configuration.
5. A successful loopback ping tests the local TCP/IP stack.
6. A successful gateway ping confirms reachability to the local gateway at the time of testing.
7. DHCP can automatically provide a host's network configuration.
8. DNS resolves domain names into IP addresses.
9. Virtualisation software can create additional virtual network adapters.

## 11. Questions to revisit

- How is an IPv4 address structured?
- What does each part of a subnet mask represent?
- What is the difference between private and public IP addresses?
- What does CIDR notation such as `/24` mean?
- How does a DHCP client obtain a lease in more detail?
- How does DNS resolution work beyond a basic lookup?
- What is the practical difference between VirtualBox host-only and VMware NAT networking?

## 12. Conclusion

Day 01 introduced the fundamentals of computer networking through basic Windows command-line exercises. I inspected my active Wi-Fi configuration, tested the local TCP/IP stack, checked connectivity to my default gateway, and performed a DNS lookup.

The exercises connected introductory networking concepts with observable behaviour on my own computer. The next step is to understand IPv4 addressing in detail.

**Next lesson:** Day 02 — IPv4 Addressing Fundamentals.

---

**Learn → Understand → Practice → Document → Share**  
*The Blue Notebook — Building cybersecurity knowledge one practical exercise at a time.*
