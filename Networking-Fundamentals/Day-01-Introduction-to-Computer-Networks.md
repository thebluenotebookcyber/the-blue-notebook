# Day 01 — Introduction to Computer Networks

**Learning path:** Networking Fundamentals  
**Level:** Beginner  
**Environment:** Windows 11  
**Tools:** Windows Command Prompt (CMD)  
**Project:** The Blue Notebook

---

## 1. Learning objectives

By the end of this lesson, I aimed to:

- Understand what a computer network is and why networks are used.
- Identify common network devices and their roles.
- Understand basic network types and communication terms.
- Inspect the network configuration of a Windows computer.
- Test the local TCP/IP stack and connectivity to the default gateway.
- Perform a basic DNS lookup.
- Connect networking theory with observations from a real computer.

## 2. Networking foundations — definitions and examples

### 2.1 Basic concepts

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **Computer network** | A collection of two or more computing devices connected through wired or wireless links to exchange data and share resources. | Two laptops connected to the same Wi-Fi and sharing a file. | Computers in an office accessing shared printers, applications and file servers. |
| **Networking** | The process and practice of connecting devices so they can communicate and exchange information. | Connecting a laptop to home Wi-Fi. | Employees accessing company applications over an office network. |
| **Node** | A device or connection point that participates in a network. | A laptop, printer or router. | A home network containing phones, laptops, a smart TV and a router. |
| **Data** | Information represented in a form that can be stored, processed or transmitted. | A photo sent from one phone to another. | Video and audio information delivered from a streaming service to a viewer. |
| **Protocol** | An agreed set of rules that governs how devices communicate and exchange data. | HTTP is used for web communication. | HTTPS helps protect communication between a browser and a banking website. |

### 2.2 Network devices and roles

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **Client** | A device or software application that requests a service or resource from another system. | A browser requesting a webpage. | When a user opens YouTube, the browser/app acts as a client requesting content. |
| **Server** | A computer or software system that provides services, resources or data to clients. | A web server hosting a website. | Web servers deliver website content when users request it. |
| **Router** | A networking device that connects IP networks and forwards packets between them using routing information. | A home Wi-Fi router. | A home router forwards traffic from the home network towards the ISP and internet. |
| **Switch** | A network device that connects devices in a LAN and forwards frames using MAC address information. | An Ethernet switch connecting desktop computers. | An office switch connects wired computers, printers and access points. |
| **Modem** | A device that modulates and demodulates signals to enable communication over a particular transmission technology, such as cable or DSL. | A cable or DSL modem. | A cable modem connects a home network to the provider's cable infrastructure. Some fibre installations use an optical network terminal (ONT) instead. |
| **Network Interface Card (NIC)** | A hardware component that enables a device to connect to a network. | An Ethernet port or Wi-Fi adapter. | The Wi-Fi adapter in a laptop connects it to a wireless network. |

### 2.3 Types of networks

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **LAN — Local Area Network** | A network covering a limited geographical area, such as a home, office or building. | Devices connected to a home router. | Computers and printers connected within one office. |
| **WAN — Wide Area Network** | A network that connects smaller networks across large geographical areas. | A network connecting offices in different cities. | A company network connecting branches across countries. |
| **WLAN — Wireless Local Area Network** | A LAN in which devices communicate wirelessly, commonly using Wi-Fi. | A laptop connected to home Wi-Fi. | A café providing wireless network access to customers. |
| **Internet** | A global system of interconnected networks that communicate using the TCP/IP protocol suite. | Visiting a public website. | A user in India accessing a service hosted on infrastructure in another country. |

### 2.4 Addressing and network configuration

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **IP address** | A logical address assigned to a network interface that identifies it within an IP network and helps deliver packets to and from it. | `192.168.0.100` | A laptop uses an IP address to communicate on its home or office network. |
| **IPv4** | Internet Protocol version 4; an IP addressing system using 32-bit addresses, usually written as four decimal octets separated by dots. | `192.168.0.100` | A home router assigns an IPv4 address to a connected laptop. |
| **MAC address** | A link-layer address associated with a network interface and used in local network communication. | `F8-3D-C6-AD-73-46` (example format; actual device values should be kept private). | An Ethernet switch uses MAC address information to forward frames within a LAN. |
| **Subnet mask** | A 32-bit value used with an IPv4 address to identify the network portion and host portion of the address. | `255.255.255.0` | A computer uses its IP address and subnet mask to determine whether a destination is local. |
| **Default gateway** | The next-hop device a host uses to reach destinations outside its local network when no more specific route applies. | `192.168.0.1` | A laptop sends internet-bound traffic to its home router. |
| **DHCP — Dynamic Host Configuration Protocol** | A protocol that automatically provides devices with IP configuration, such as an IP address, subnet mask, default gateway and DNS server. | A router assigns `192.168.0.100` to a laptop. | A phone receives network settings automatically when it joins Wi-Fi. |
| **DNS — Domain Name System** | A distributed naming system that helps translate domain names into IP addresses and provides other DNS records. | Resolving `youtube.com`. | A browser uses DNS information to find the network address for a website. |

### 2.5 Communication and performance

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **Packet** | A formatted unit of data carried by a network-layer protocol such as IP. | An IP packet carrying part of a request. | IP packets carry traffic between a laptop and a remote server. |
| **Frame** | A unit of data at the data-link layer. An Ethernet frame includes link-layer addressing information. | An Ethernet frame carrying an IP packet. | A laptop sends Ethernet frames to a switch over a wired LAN. |
| **Bandwidth** | The data-carrying capacity of a connection per unit of time, commonly expressed in bits per second. | A connection rated at 100 Mbps. | Available bandwidth affects how much data a household can transfer at once. |
| **Latency** | The time taken for data to travel from one point to another. | A delay measured in milliseconds. | High latency can make online games or video calls feel delayed. |
| **Ping** | A diagnostic utility that commonly uses ICMP Echo Request and Echo Reply messages to test reachability and measure round-trip time. | `ping 192.168.0.1` | An administrator checks whether a gateway or server responds over the network. |

### 2.6 Other important concepts

| Term | Definition | Simple example | Real-world example |
|---|---|---|---|
| **Loopback address** | A special IP address used by a device to communicate with itself without sending traffic through a physical network. | IPv4: `127.0.0.1`; commonly called localhost. | A developer tests a locally running web application using `localhost`. |
| **TCP/IP** | A suite of communication protocols used to connect devices and transfer data across interconnected networks. | TCP and IP working together during a web connection. | Everyday internet communication relies on protocols in the TCP/IP suite. |
| **Wi-Fi** | A wireless networking technology based on IEEE 802.11 standards that allows devices to communicate over a WLAN. | Connecting a phone to a wireless router. | Employees connect laptops wirelessly to an office WLAN. |

## 3. How the concepts work together — opening a website

Consider a user typing `youtube.com` into a browser:

1. The browser on the laptop acts as a **client** and needs to contact the requested service.
2. The device uses **DNS** to look up the domain name and obtain address information.
3. The laptop uses its **IP configuration** to communicate with the destination.
4. If the destination is outside the local network, the laptop sends traffic towards its **default gateway**.
5. The **router** forwards traffic towards the ISP and other networks.
6. YouTube's infrastructure receives the request and sends the requested content.
7. Network data travels back to the client, and the browser displays the page or video.

This is a simplified overview. Real web communication involves additional protocols, routing decisions, encryption, load balancing and content-delivery infrastructure. A website may also use multiple servers and IP addresses.

## 4. Important differences to remember

| Compare | Main difference |
|---|---|
| **Router vs Switch** | A router connects IP networks; a switch connects devices within a LAN. |
| **IP address vs MAC address** | An IP address is a logical network-layer address; a MAC address is a link-layer address. |
| **DNS vs DHCP** | DNS resolves names; DHCP provides network configuration. |
| **LAN vs WAN** | A LAN covers a limited area; a WAN connects networks across larger geographical areas. |
| **Packet vs Frame** | A packet is a network-layer unit; a frame is a data-link-layer unit. |
| **Bandwidth vs Latency** | Bandwidth describes data-carrying capacity; latency describes delay. |

## 5. Practical lab 1 — Inspect network configuration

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

## 6. Practical lab 2 — Test the local networking stack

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

## 7. Practical lab 3 — Test default gateway connectivity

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

## 8. Practical lab 4 — Inspect detailed network configuration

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
- **DHCP:** Automatically supplies network configuration, such as an IP address, subnet mask, gateway and DNS server.
- **DNS:** Resolves domain names into IP addresses.
- **Default gateway:** The next-hop device a host generally uses to reach destinations outside its local IP network.

### DHCP process — DORA

The common four-step DHCP address allocation process is:

1. **Discover** — the client looks for a DHCP server.
2. **Offer** — a DHCP server offers configuration.
3. **Request** — the client requests the offered configuration.
4. **Acknowledge** — the server confirms the lease.

In this configuration, the Wi-Fi adapter lists `192.168.0.1` as its DHCP server.

## 9. Practical lab 5 — Perform a DNS lookup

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

## 10. Virtual networking observations

The computer also showed these virtual adapters:

| Adapter | Observed address | General purpose |
|---|---|---|
| VirtualBox Host-Only Ethernet Adapter #2 | `192.168.96.1` | Host-only communication between the host and virtual machines on that virtual network. |
| VMware VMnet1 | `192.168.29.1` | VMware host-only virtual network. |
| VMware VMnet8 | `192.168.31.1` | VMware NAT virtual network. |

These adapters use separate address ranges from the active Wi-Fi network. Their presence is consistent with virtualisation software being installed. The exact VM connectivity should be verified in the virtualisation settings and with later practical tests.

## 11. Commands practised

| Command | Purpose |
|---|---|
| `ipconfig` | Displays basic IP configuration. |
| `ipconfig /all` | Displays detailed network adapter configuration. |
| `ping 127.0.0.1` | Tests the local IPv4 loopback path and TCP/IP stack response. |
| `ping 192.168.0.1` | Tests reachability to the configured local gateway. |
| `nslookup youtube.com` | Queries DNS for domain information. |

## 12. Key takeaways

1. A network allows connected devices to communicate and share resources.
2. Clients request services; servers provide them.
3. Routers connect different IP networks; switches connect devices within a LAN.
4. LAN, WAN and WLAN describe different network scopes or connection methods.
5. IP addresses and MAC addresses serve different roles in network communication.
6. DHCP can automatically provide a host's network configuration.
7. DNS helps resolve domain names into IP addresses.
8. A successful loopback ping tests the local networking stack; it does not prove internet connectivity.
9. A successful gateway ping confirms reachability to the local gateway at the time of testing.
10. Virtualisation software can create additional virtual network adapters.

## 13. Questions to revisit

- How is an IPv4 address structured?
- What does each part of a subnet mask represent?
- What is the difference between private and public IP addresses?
- What does CIDR notation such as `/24` mean?
- How does a DHCP client obtain a lease in more detail?
- How does DNS resolution work beyond a basic lookup?
- What is the practical difference between VirtualBox host-only and VMware NAT networking?
- How do packets and frames relate as data moves through a network?

## 14. Conclusion

Day 01 introduced the fundamentals of computer networking through definitions, everyday examples and Windows command-line exercises. I learned the roles of common network devices, explored basic network types and communication concepts, inspected my active Wi-Fi configuration, tested the local TCP/IP stack, checked connectivity to my default gateway and performed a DNS lookup.

The exercises connected introductory networking concepts with observable behaviour on my own computer. The next step is to understand IPv4 addressing in detail.

**Next lesson:** Day 02 — IPv4 Addressing Fundamentals.

---

**Learn → Understand → Practice → Document → Share**  
*The Blue Notebook — Building cybersecurity knowledge one practical exercise at a time.*
