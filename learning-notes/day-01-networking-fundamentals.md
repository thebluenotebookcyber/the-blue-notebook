# 📓 Day 01 — Networking Fundamentals

> Building the networking foundation for SOC / Blue Team work.

## What I worked on

Today I started Networking Fundamentals from the basics and connected the concepts to my existing Ubuntu lab.

The goal was not to memorize networking terms, but to understand how a device communicates locally, how traffic reaches other networks, and how common network information appears from a security perspective.

## What I learned

### 1. Network

A network allows connected devices to communicate and exchange data.

### 2. IP address

An IP address is a logical network address used to identify a destination for IP communication.

In my lab:

- Ubuntu: `192.168.96.101`
- Windows host-only adapter: `192.168.96.1`

### 3. IPv4

IPv4 uses 32 bits and is written as four octets.

Example:

`192.168.96.101`

Each octet can range from 0 to 255.

### 4. Private IP addresses

Private IPv4 ranges are used inside private/local networks.

The ranges I learned are:

- `10.0.0.0/8`
- `172.16.0.0/12`
- `192.168.0.0/16`

### 5. Subnet / CIDR

I learned that `/24` means the first 24 bits represent the network portion.

For example:

`192.168.96.101/24`

belongs to:

`192.168.96.0/24`

This helped me understand why `192.168.96.101` and `192.168.96.1` are on the same network.

### 6. MAC address

A MAC address identifies a network interface at the local network level.

Mental model:

- IP → where?
- MAC → which local network interface?

### 7. ARP

ARP (Address Resolution Protocol) is used in IPv4 local-network communication to resolve a known IP address to the corresponding MAC address.

Basic flow:

`Known IP → ARP → MAC address → local Ethernet communication`

### 8. Switch

A switch connects devices within a local network and uses MAC addresses to forward Ethernet frames toward the appropriate port.

### 9. Router

A router forwards traffic between different networks.

This corrected an early misunderstanding I had: a switch is mainly for local network connectivity, while a router handles traffic between networks.

### 10. Default Gateway

The default gateway is the router address a host uses when the destination is outside its local network.

In my Ubuntu lab, I verified:

`default via 10.0.2.2 dev enp0s3`

So `10.0.2.2` is the default gateway used through `enp0s3`.

### 11. DNS

DNS (Domain Name System) is used to find the IP address associated with a domain name.

I tested this using:

`nslookup google.com`

The Ubuntu resolver was shown as:

`127.0.0.53:53`

The lookup returned multiple IPv4 addresses and an IPv6 address for `google.com`.

This also helped me understand that network connectivity and DNS resolution are separate things.

### 12. TCP, UDP and ports

I learned that a port identifies a network service/application endpoint on a host.

Examples covered:

- TCP 22 → commonly SSH
- Port 53 → DNS
- Port 80 → HTTP
- Port 443 → HTTPS

I also learned the basic difference between TCP and UDP:

- TCP is connection-oriented and provides reliable, ordered delivery.
- UDP is connectionless and has less transport overhead, without TCP-style delivery guarantees.

## 🧪 What I actually practiced

### Routing and connectivity

I checked the routing table:

`ip route`

I verified local connectivity:

`ping -c 4 192.168.96.1`

I verified connectivity to an external IP:

`ping -c 4 8.8.8.8`

This helped me observe:

- Local destination → direct/local communication
- External destination → traffic uses the default gateway

### DNS resolution

I ran:

`nslookup google.com`

and observed DNS resolution through the local resolver at `127.0.0.53`.

### Listening ports

I ran:

`ss -tuln`

and observed:

`tcp LISTEN 0.0.0.0:22`

This showed that the Ubuntu machine was listening for TCP connections on port 22, commonly associated with SSH.

I also observed local DNS listeners on port 53.

## 🔎 What confused me

I initially described a router as something that connects devices within the same network.

I corrected this after testing the routing concept:

- Switch → connects/forwards within the local network
- Router → forwards traffic between different networks
- Default gateway → local router address used to reach destinations outside the local network

I also initially thought a destination such as `192.168.96.1` would need the default gateway. I corrected this after understanding that `192.168.96.1` and `192.168.96.101/24` are on the same local network.

## 🛡️ Why this matters for SOC work

These fundamentals are important because security alerts and logs often contain information such as:

`source IP → destination IP → protocol → destination port`

Understanding the network path helps me reason about:

- local vs external communication
- gateways and routing
- DNS activity
- listening services
- TCP/UDP traffic
- potentially suspicious network connections

This is the foundation I need before going deeper into SOC investigations and SIEM analysis.

## 📌 Evidence / Commands

Commands used during this session:

```bash
ip route
ping -c 4 192.168.96.1
ping -c 4 8.8.8.8
nslookup google.com
ss -tuln
```

The practical observations were made in my own Ubuntu lab environment.

## 🧠 What I understand now

I can now follow the basic path:

```
Domain name
    ↓
   DNS
    ↓
IP address
    ↓
Is destination local?
   ↙       ↘
 YES        NO
 ↓           ↓
Direct    Default Gateway
             ↓
           Router
             ↓
        Other Network
```

For local communication, ARP helps resolve the destination IP to a MAC address, and a switch forwards the Ethernet frame locally.

For a service, the destination is also associated with a port and transport protocol, for example:

`192.168.96.50:22/TCP`

which means a host at that IP, TCP destination port 22, commonly associated with SSH.

## ➡️ Next step

Continue Networking Fundamentals with the next concepts needed for SOC analysis, while keeping the learning practical and connected to the lab.

---

**Learn → Understand → Practice → Document → Share**

**Learn. Lab. Document. Defend. 🔵**
