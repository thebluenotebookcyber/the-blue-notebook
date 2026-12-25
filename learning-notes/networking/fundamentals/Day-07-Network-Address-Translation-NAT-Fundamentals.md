# Day 07 – Network Address Translation (NAT) Fundamentals

**Learning path:** The Blue Notebook – Networking Fundamentals  
**Day:** 07  
**Status:** Completed  
**Learning approach:** Learn → Understand → Practice → Document → Share

---

## 1. Learning Objectives

By the end of this lesson, I should be able to:

- Explain Network Address Translation (NAT) and why it is used.
- Identify private and public IPv4 addresses.
- Explain Static NAT, Dynamic NAT and Port Address Translation (PAT).
- Understand Inside Local, Inside Global and Outside Global terminology.
- Interpret basic Windows network commands related to routing and NAT.
- Explain NAT's limitations and its relevance to SOC investigations.

## 2. What is NAT?

**Network Address Translation (NAT)** is a process in which a network device, commonly a router or firewall, translates IP address information as packets move between networks.

A common use is allowing devices with private IPv4 addresses on a local network to communicate with the public internet.

### Why is NAT used?

Private IPv4 addresses are not directly routable across the public internet. NAT allows internal devices to communicate with external networks using public address space.

Example:

- Internal device: `192.168.1.10`
- Public address used for internet communication: `203.0.113.5`

The router or another upstream device may translate the source address as traffic leaves the internal network.

**Important:** The example public address belongs to a documentation-only range. It is not a real assigned public address.

## 3. Private and Public IPv4 Addresses

Private IPv4 ranges are reserved for use inside private networks.

| Private range | CIDR |
|---|---|
| `10.0.0.0` – `10.255.255.255` | `10.0.0.0/8` |
| `172.16.0.0` – `172.31.255.255` | `172.16.0.0/12` |
| `192.168.0.0` – `192.168.255.255` | `192.168.0.0/16` |

A public IPv4 address is globally routable, subject to routing and allocation policies.

**Remember:** A private IP identifies a device within its private network. A public IP can represent that network or device to external networks.

## 4. Types of NAT

### 4.1 Static NAT

Static NAT creates a fixed one-to-one mapping between an internal private IP address and a public IP address.

Example:

`192.168.1.10` ↔ `203.0.113.10`

Common use: an internal server that needs a consistent public address mapping.

### 4.2 Dynamic NAT

Dynamic NAT maps private addresses to public addresses selected from a configured public IP pool.

- A mapping is allocated when needed.
- The mapping is not necessarily permanent.
- If all public addresses in the pool are in use, additional devices may not obtain a translation until one becomes available.

### 4.3 PAT – Port Address Translation

PAT is also commonly called NAT Overload.

It allows multiple internal devices to share one public IPv4 address by distinguishing their connections using transport-layer port numbers.

Example:

| Internal endpoint | Translated public endpoint |
|---|---|
| `192.168.1.10:5000` | `203.0.113.5:6001` |
| `192.168.1.11:5000` | `203.0.113.5:6002` |

Both devices use the same public IP, but different translated source ports.

**Home-network connection:** PAT is commonly used by home routers to let multiple devices share an internet-facing IPv4 address.

### Comparison

| Feature | Static NAT | Dynamic NAT | PAT |
|---|---|---|---|
| Mapping | Fixed one-to-one | Temporary one-to-one from a pool | Many-to-one or many-to-few |
| Uses port translation to distinguish sessions | Not inherently | Not inherently | Yes |
| Public IP requirement | One per fixed mapping | Pool of public IPs | Can share one public IP |
| Common example | Server with fixed mapping | Enterprise address pool | Home/office internet access |

## 5. NAT Terminology

Consider an internal device connecting to an external website.

| Term | Meaning | Example |
|---|---|---|
| Inside Local | Internal address of the device on the local network | `192.168.1.10:51500` |
| Inside Global | Address representing the internal device to the outside network | `203.0.113.5:62001` |
| Outside Global | Actual address of the external destination | `93.184.216.34:443` |

These terms describe addresses from the perspective of the NAT device.

**Easy way to remember:**
- Inside Local = internal device's local address.
- Inside Global = translated address representing the internal device externally.
- Outside Global = external destination's address.

## 6. How PAT Works

A simplified outbound connection:

1. A device sends traffic from its private IP and source port.
2. The router or NAT device receives the packet.
3. It creates or uses a translation mapping.
4. It changes the source IP and, when required, the source port.
5. The packet travels towards the external destination.
6. Return traffic is matched to the translation entry and forwarded to the correct internal device.

Example:

```text
Internal endpoint:
192.168.1.10:51500

        |
        | NAT/PAT translation
        v

Public endpoint:
203.0.113.5:62001

        |
        v

External destination:
93.184.216.34:443
```

The translation table keeps track of the mapping so that return traffic can be delivered to the correct internal endpoint.

## 7. Practical Lab – Windows Network Commands

The practicals below were performed on a Windows computer. Personal IP addresses and network identifiers are intentionally redacted in this public documentation.

### Practical 1 – View local IP configuration

**Command:**

```cmd
ipconfig
```

**What it shows:**
- IPv4 address
- Subnet mask
- Default gateway
- Network adapter status

**Lab observation:**
- The active Wi-Fi adapter had a private IPv4 address in the `192.168.0.0/24` network.
- Its default gateway was the local router in the same subnet.
- VirtualBox and VMware adapters showed separate virtual networks.
- Some virtual adapters did not have a default gateway, which is normal for host-only networks.

**What I learned:** The computer uses its private address for local network communication and sends traffic for remote destinations through its default gateway when no more-specific route applies.

### Practical 2 – Find the public IP observed by an external DNS service

**Command:**

```cmd
nslookup myip.opendns.com resolver1.opendns.com
```

**What it does:**
This asks the OpenDNS resolver to return the public source IPv4 address it observes for the DNS query.

**Lab observation:**
- The query used the OpenDNS resolver.
- The response returned an externally observed public IPv4 address.
- The same address appeared as the second hop in the traceroute practical.

**What I learned:** A device's private IP and the public IP observed by an external service can be different.

**Important limitation:** This result alone does not prove that the observed public IP is directly assigned to the home router's WAN interface. An ISP may use upstream NAT or Carrier-Grade NAT (CGNAT). Comparing the router's WAN IP with the externally observed IP would help investigate this.

### Practical 3 – Inspect the IPv4 routing table

**Command:**

```cmd
route print -4
```

**Important route observed (addresses generalized):**

```text
Network Destination    Netmask       Gateway
0.0.0.0                0.0.0.0       <local-router>
```

**What it means:**
- `0.0.0.0` as the destination and `0.0.0.0` as the mask represent the default route.
- The gateway is the local router.
- The computer uses this route for destinations without a more-specific matching route.

The routing table also showed separate routes for virtual networks created by VirtualBox and VMware.

**What I learned:** A routing table tells us where traffic should be forwarded. It does not show NAT translation mappings.

### Practical 4 – Trace the route to Google DNS

**Command:**

```cmd
tracert -d 8.8.8.8
```

**What it does:**
- Displays the routers (hops) along the path to a destination.
- The `-d` option prevents reverse DNS lookups for hop addresses.
- Windows sends probes with increasing TTL values to discover each hop.

**Lab observation:**
- The first hop was the local router.
- The second hop matched the public IP previously observed by OpenDNS.
- Further hops showed upstream routers.
- The destination `8.8.8.8` was reached in seven hops.
- One probe timed out, but other probes received responses and the trace completed.

**What I learned:** Traceroute helps understand the path traffic takes through a network. A timeout (`*`) for an individual probe does not necessarily mean the destination is unreachable.

**Important limitation:** Traceroute does not display the NAT translation table. The matching address at hop two is an observation, not proof of exactly where NAT occurs.

## 8. Routing Table vs NAT Translation Table

These two concepts are different and should not be confused.

| Routing table | NAT translation table |
|---|---|
| Determines where packets should go | Tracks address and/or port translations |
| Contains destinations, masks, gateways and interfaces | Contains original and translated endpoint information |
| Helps select the next hop | Helps forward translated traffic and match return traffic |

**Memory tip:**
- Routing = Where should the packet go?
- NAT = Which address/port should represent this connection?

## 9. NAT and Security

NAT is not a firewall and does not provide complete protection against cyberattacks.

NAT may reduce unsolicited inbound reachability when no matching translation or port-forwarding rule exists. However, security still depends on firewall rules, secure configurations, endpoint protection, patching and monitoring.

### Security considerations

- Incorrect port forwarding can expose internal services.
- Misconfigured NAT rules can create unintended access paths.
- NAT does not prevent phishing, malware execution or attacks initiated from inside a network.
- Shared public IP addresses can make attribution difficult without translation logs.

## 10. Why NAT Matters in SOC Operations

Imagine a SOC analyst investigating suspicious activity from a public IP address shared by many internal devices.

The public IP alone may not identify the originating computer.

Useful NAT log fields include:

- Original private source IP and port.
- Translated public source IP and port.
- Destination IP and port.
- Protocol (TCP/UDP, where applicable).
- Accurate timestamp and timezone.
- Relevant device or session identifiers, when available.

### Example investigation

An alert reports suspicious outbound activity from a shared public IP.

A SOC analyst can:

1. Record the alert's timestamp, destination and source port.
2. Search firewall or NAT translation logs for the matching public endpoint and time.
3. Identify the original private source IP.
4. Correlate the private IP with DHCP, endpoint and asset records.
5. Investigate the endpoint's logs and activity.
6. Document findings and escalate or respond according to procedure.

**Key lesson:** Accurate timestamps, port information and synchronized logs are important for tracing shared-public-IP activity back to an internal device.

## 11. Troubleshooting Notes

| Symptom | What to investigate |
|---|---|
| Device has no internet access | IP configuration, default gateway, routing and connectivity |
| Private IP works locally but not externally | Gateway, firewall, NAT configuration and ISP connectivity |
| Inbound service is unreachable | Port forwarding, firewall policy, service status and upstream NAT |
| Dynamic NAT pool is exhausted | Available public addresses and active translations |
| Traceroute shows `*` | ICMP filtering, rate limiting or probe timeouts; test destination connectivity separately |
| Public IP differs from router WAN IP | Possible upstream NAT or CGNAT; verify with ISP if needed |

Useful commands:

```cmd
ipconfig
nslookup myip.opendns.com resolver1.opendns.com
route print -4
tracert -d 8.8.8.8
ping 8.8.8.8
```

## 12. Interview Questions and Answers

### Q1. What is NAT?
**Answer:** NAT stands for Network Address Translation. It translates IP address information as packets move between networks. A common use is allowing private-network devices to communicate with the public internet.

### Q2. Why is NAT commonly used in IPv4 networks?
**Answer:** NAT allows multiple devices using private IPv4 addresses to communicate externally through public IPv4 address space. PAT can allow many devices to share one public IPv4 address.

### Q3. What are the three common NAT types?
**Answer:** Static NAT, Dynamic NAT and PAT. Static NAT uses a fixed one-to-one mapping, Dynamic NAT allocates mappings from a public address pool, and PAT uses port translation to allow multiple internal connections to share public address space.

### Q4. What is the difference between Static NAT and Dynamic NAT?
**Answer:** Static NAT uses a fixed mapping between an internal and external address. Dynamic NAT selects an external address from a configured pool when a translation is needed.

### Q5. What is PAT?
**Answer:** Port Address Translation allows multiple internal devices to share a public IP address by using transport-layer port numbers to distinguish connections. It is commonly used in home networks.

### Q6. What is Inside Local?
**Answer:** Inside Local is the address assigned to an internal device from the perspective of the internal network, usually its private IP address.

### Q7. What is Inside Global?
**Answer:** Inside Global is the address representing the internal device to the outside network after translation. It is commonly a public IP address.

### Q8. Does NAT replace a firewall?
**Answer:** No. NAT translates addresses and ports. A firewall enforces security policies by allowing or blocking traffic. NAT alone does not provide complete protection.

### Q9. Why are NAT logs important for a SOC analyst?
**Answer:** Multiple devices may share one public IP through PAT. NAT logs can help map an external connection back to the internal private IP using the translated port and accurate timestamp.

### Q10. What does `route print -4` show?
**Answer:** It displays the Windows IPv4 routing table, including destination networks, subnet masks, gateways and interfaces. It does not show NAT translation entries.

### Q11. What does `tracert -d 8.8.8.8` do?
**Answer:** It identifies responding network hops along the path to 8.8.8.8. The `-d` option disables reverse DNS lookups. It does not show the NAT table.

### Q12. What is CGNAT?
**Answer:** Carrier-Grade NAT is a technique used by an ISP to share public IPv4 address space among multiple customers. A customer's router may receive a private or shared WAN address while the ISP performs another translation upstream.

## 13. Revision – Day 07 Quiz

**Score: 9/10**

Topics answered correctly:
- Purpose of NAT.
- Private IPv4 address ranges.
- PAT and port translation.
- Static NAT.
- Inside Global.
- Router as a common home NAT device.
- NAT is not a replacement for a firewall.
- NAT logs in SOC investigations.
- Traceroute and network hops.

**Topic to revise:** Routing table vs NAT translation table.

Remember:
- Routing table = where traffic should go.
- NAT table = how an address/port is translated.

## 14. Key Takeaways

- NAT translates IP address information between networks.
- Private IPv4 addresses are used inside private networks.
- PAT allows multiple devices to share public IPv4 address space using ports.
- Static NAT, Dynamic NAT and PAT serve different mapping requirements.
- Routing tables and NAT translation tables have different purposes.
- NAT is not a firewall.
- NAT logs are valuable during SOC investigations involving shared public IP addresses.
- Windows commands such as `ipconfig`, `nslookup`, `route print` and `tracert` help understand network configuration and traffic paths, but do not expose a home router's NAT table.

---

**Day 07 completed.**

**Next lesson:** Day 08 – Network Protocols and Common Ports.

**The Blue Notebook:** Learn → Understand → Practice → Document → Share.
