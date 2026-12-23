# Day 06 — DHCP Fundamentals

## Learning Objectives

By the end of this lesson, you should be able to:

- Explain why networks use DHCP.
- Describe the DHCPv4 DORA process and its UDP ports.
- Explain DHCP leases, renewal, T1 and T2.
- Distinguish dynamic, automatic and manual DHCP allocation.
- Explain DHCP relay agents and why they are needed across subnets.
- Recognize common DHCP attacks and their protections.
- Identify APIPA addresses and troubleshoot basic DHCP problems.
- Use Windows command-line tools to inspect and renew DHCP configuration.

---

## 1. What is DHCP?

**DHCP (Dynamic Host Configuration Protocol)** automatically provides network configuration to devices so they can communicate on an IP network.

A DHCP server can provide:

| Setting | Purpose |
|---|---|
| IP address | Identifies the device on the IP network |
| Subnet mask | Identifies the network and host portions of the address |
| Default gateway | Provides a route to other networks |
| DNS server | Resolves domain names to IP addresses |
| Lease duration | Defines how long the client may use the assigned address |

### Why do we need DHCP?

Without DHCP, an administrator would need to configure each device manually. DHCP reduces repetitive work, configuration mistakes and the risk of assigning the same IP address to multiple devices.

**Real-world example:** When a laptop joins home Wi-Fi, the router's DHCP service can automatically provide the laptop with an IP address, subnet mask, gateway and DNS server.

---

## 2. DHCP DORA Process

DORA describes the four main steps used by a DHCPv4 client to obtain an IPv4 configuration.

| Step | Message | What happens |
|---|---|---|
| 1 | Discover | Client broadcasts to find a DHCP server. |
| 2 | Offer | Server offers an available IP address and configuration. |
| 3 | Request | Client requests the offered configuration. |
| 4 | Acknowledgement (ACK) | Server confirms the assignment. |

### DORA communication flow

```text
DHCP Client                         DHCP Server
     |                                   |
     |---------- DISCOVER -------------->|
     |                                   |
     |<------------- OFFER --------------|
     |                                   |
     |---------- REQUEST --------------->|
     |                                   |
     |<-------------- ACK ---------------|
     |                                   |
     |       Client configures IP        |
```

**Remember:** Discover → Offer → Request → Acknowledgement.

The initial Discover is normally broadcast because the client does not yet know the DHCP server's address.

---

## 3. DHCPv4 Ports and Transport Protocol

DHCPv4 uses **UDP**.

| Component | UDP port | Role |
|---|---:|---|
| DHCP Server | 67 | Receives client requests |
| DHCP Client | 68 | Receives server responses |

**Memory tip:** Server 67 → Client 68.

UDP is used so the client can begin DHCP communication before it has a normal configured IP address and without establishing a TCP connection.

---

## 4. DHCP Lease, Renewal, T1 and T2

A **DHCP lease** is the period for which a client is allowed to use an address assigned by the DHCP server. The client needs to renew the lease to continue using it.

### Common renewal timers

| Timer | Typical point in lease | Meaning |
|---|---:|---|
| T1 | 50% | Client normally tries to renew with the original DHCP server. |
| T2 | 87.5% | If renewal has not succeeded, client enters rebinding and can contact any available DHCP server. |
| Expiry | 100% | Lease ends if it has not been renewed. |

**Example: 24-hour lease**

- T1: approximately 12 hours.
- T2: approximately 21 hours.
- Expiry: 24 hours.

These are typical default timer values; actual DHCP configuration can vary.

### Renewal vs receiving a new address

A successful renewal does **not** require a new IP address. The server may extend the lease while keeping the same address assigned to the client.

---

## 5. DHCP Allocation Methods

| Method | How it works |
|---|---|
| Dynamic allocation | Server temporarily assigns an available address for a lease period. The address can be reused after the lease ends. |
| Automatic allocation | Server automatically assigns an address and generally keeps that address associated with the client. |
| Manual allocation / reservation | Administrator configures the DHCP server to offer a particular address to a particular client. |

### DHCP reservation vs static IP

- **DHCP reservation:** The DHCP server manages the assignment but reserves a specific address for a client, commonly identified by its MAC address or DHCP client identifier.
- **Static IP:** The address is configured directly on the device rather than dynamically supplied by DHCP.

A reservation may need updating if the device changes its network interface or client identity.

---

## 6. DHCP Relay Agent

DHCP clients initially use broadcasts to discover a DHCP server. Routers normally do not forward local broadcasts between subnets.

A **DHCP Relay Agent** forwards DHCP messages between clients in one subnet and a DHCP server in another subnet. It is commonly configured on a router or Layer 3 switch.

### Example

A company has separate HR, Finance and IT VLANs, but only one central DHCP server. A relay agent allows clients in the other VLANs to reach that central server.

### Important points

- The relay forwards DHCP messages across subnet boundaries.
- It allows multiple subnets to use a central DHCP server.
- The `giaddr` (gateway IP address) field helps the DHCP server identify the client subnet and select the appropriate address scope.
- The relay forwards messages; it does not itself assign the client's IP address.

---

## 7. DHCP Security

DHCP can be abused to disrupt connectivity or provide clients with malicious network settings.

### Common threats

| Threat | Description | Possible impact |
|---|---|---|
| Rogue DHCP server | Unauthorized server sends DHCP configuration to clients. | Clients may receive a malicious gateway or DNS server. |
| DHCP starvation | Attacker sends many DHCP requests to exhaust the available address pool. | Legitimate clients may be unable to obtain an address. |
| DHCP spoofing | Attacker sends false DHCP messages or configuration. | Traffic may be redirected through an attacker-controlled gateway or DNS server. |

### Security protections

| Protection | Purpose |
|---|---|
| DHCP Snooping | Switch feature that helps block unauthorized DHCP server messages on untrusted ports. |
| Port Security | Restricts which devices or MAC addresses can use a switch port. |
| Network Access Control (NAC) | Applies access policies to connecting devices. |
| Network monitoring | Helps identify unusual DHCP activity and address-pool exhaustion. |

### DHCP Snooping: trusted and untrusted ports

- **Trusted port:** A port or approved path through which legitimate DHCP server messages are allowed.
- **Untrusted port:** A port where server messages such as unauthorized DHCP Offers are blocked.

DHCP Snooping is commonly used to help protect a switched network from rogue DHCP servers.

---

## 8. APIPA

**APIPA (Automatic Private IP Addressing)** allows a device to assign itself a link-local IPv4 address when it cannot obtain an address from a DHCP server.

- APIPA range: `169.254.0.0/16`
- Example address: `169.254.12.25`
- Subnet mask: commonly `255.255.0.0`
- It normally does not provide a default gateway.
- It may allow communication with compatible devices on the same local link, but it does not provide normal routed internet connectivity.

### What APIPA can indicate

If Windows shows an IPv4 address beginning with `169.254`, investigate why DHCP configuration was not obtained. The network adapter is not necessarily physically broken.

```text
Device connects to network
          |
          v
   DHCP Discover sent
          |
          v
   No DHCP configuration obtained
          |
          v
   APIPA address assigned
          |
          v
 Limited same-link communication
```

---

## 9. Windows DHCP Practicals

The following exercises were performed on Windows Command Prompt.

### Practical 1 — Inspect configuration

Command:

```cmd
ipconfig /all
```

This displays detailed adapter configuration, including DHCP status, DHCP server, IPv4 address, subnet mask, gateway, DNS servers and lease timestamps.

**Our observation:**

- Wi-Fi showed **DHCP Enabled: Yes**.
- The active Wi-Fi adapter had an IPv4 address of `192.168.0.107`.
- Subnet mask: `255.255.255.0`.
- DHCP server: `192.168.0.1`.
- Default gateway: `192.168.0.1`.

This confirmed that the Wi-Fi adapter was receiving its IPv4 configuration through DHCP.

### Practical 2 — Renew the DHCP lease

Command:

```cmd
ipconfig /renew
```

This asks Windows to renew DHCP configuration for applicable adapters.

**Our observation:**

- Wi-Fi retained the same IPv4 address: `192.168.0.107`.
- The DHCP server remained the same.
- The lease expiration time was extended.

**Learning:** A lease renewal can succeed without changing the client's IP address.

### Practical 3 — Release DHCP configuration

Command:

```cmd
ipconfig /release
```

This releases DHCP-assigned IPv4 configuration for applicable adapters.

**Our observation:**

- The Wi-Fi adapter no longer showed its DHCP-assigned IPv4 address and default gateway.
- Link-local IPv6 information could still remain.
- The manually configured VirtualBox host-only adapter retained its address.

**Learning:** Releasing a DHCP IPv4 lease does not necessarily disconnect the Wi-Fi radio from the wireless network. It removes the DHCP-assigned IPv4 configuration.

### Practical 4 — Reacquire configuration

Commands:

```cmd
ipconfig /renew
ipconfig /all
```

**Our observation:**

- Wi-Fi reacquired IPv4 address `192.168.0.107`.
- DHCP server: `192.168.0.1`.
- Default gateway: `192.168.0.1`.
- A new lease start and expiry time appeared.

**Learning:** The DHCP server can assign the same address again after a release and renewal. A different address is not guaranteed.

### Privacy note

Device hostnames, MAC addresses, DHCP client identifiers, DUIDs and IAIDs were intentionally excluded from this public learning document.

---

## 10. DHCP Troubleshooting Guide

Use the symptom to decide what to inspect next. Do not assume every connectivity issue is caused by DHCP.

| Symptom | Possible causes | What to check |
|---|---|---|
| IPv4 address begins with `169.254` | DHCP server unreachable, relay issue, exhausted scope or connectivity problem | Check adapter status, DHCP server reachability and relay/scope configuration. |
| No default gateway appears | DHCP option missing or lease/configuration problem | Inspect `ipconfig /all` and DHCP scope options. |
| Device gets an unexpected gateway or DNS server | Incorrect scope settings or rogue DHCP server | Verify DHCP server identity and inspect switch DHCP Snooping configuration. |
| Some VLANs cannot obtain addresses | Missing or incorrect DHCP relay configuration, or wrong scope | Check relay configuration, `giaddr` and the matching DHCP scope. |
| New devices cannot obtain addresses | DHCP scope may be exhausted | Check available addresses and lease usage on the DHCP server. |
| Client retains an old address | Lease may still be valid or renewal may have succeeded with the same address | Inspect lease timestamps and DHCP server records. |

### Useful Windows commands

| Command | Use |
|---|---|
| `ipconfig` | View basic IP configuration. |
| `ipconfig /all` | Inspect detailed adapter and DHCP information. |
| `ipconfig /release` | Release DHCP-assigned IPv4 configuration. |
| `ipconfig /renew` | Request DHCP configuration or renewal. |
| `ping <gateway-ip>` | Test basic reachability to the configured gateway. |

**Troubleshooting caution:** On a remote computer, releasing an IP address can interrupt your connection. Do not run `ipconfig /release` remotely unless you have another way to regain access.

---

## 11. Interview Preparation — Questions with Answers

### Q1. What is DHCP?

**Answer:** DHCP stands for Dynamic Host Configuration Protocol. It automatically provides clients with IP configuration such as an IP address, subnet mask, default gateway and DNS server. It reduces manual configuration and helps prevent address conflicts.

### Q2. Explain the DHCP DORA process.

**Answer:** DORA stands for Discover, Offer, Request and Acknowledgement. The client discovers a DHCP server, the server offers configuration, the client requests the offered configuration, and the server acknowledges the assignment.

### Q3. Which ports does DHCPv4 use?

**Answer:** DHCPv4 uses UDP port 67 on the server side and UDP port 68 on the client side.

### Q4. What is a DHCP lease?

**Answer:** A DHCP lease is the period for which a client is allowed to use an address assigned by the DHCP server. The client renews the lease to continue using the address.

### Q5. What are T1 and T2?

**Answer:** T1 is typically 50% of the lease duration, when the client tries to renew with its original DHCP server. T2 is typically 87.5%, when the client enters rebinding and can contact any available DHCP server.

### Q6. What is the difference between a DHCP reservation and a static IP?

**Answer:** A DHCP reservation is configured on the DHCP server so a particular client receives a reserved address automatically. A static IP is configured manually on the device itself.

### Q7. Why is a DHCP Relay Agent needed?

**Answer:** DHCP clients use broadcasts to discover servers, and routers normally do not forward local broadcasts between subnets. A relay agent forwards DHCP messages to a server on another subnet, allowing multiple VLANs to use a central DHCP server.

### Q8. What is a rogue DHCP server?

**Answer:** A rogue DHCP server is an unauthorized server that provides network configuration to clients. It may give clients an incorrect gateway or DNS server, potentially redirecting their traffic.

### Q9. What is DHCP Snooping?

**Answer:** DHCP Snooping is a switch security feature that helps prevent rogue DHCP servers. It uses trusted and untrusted ports and blocks unauthorized DHCP server messages received on untrusted ports.

### Q10. What is APIPA?

**Answer:** APIPA stands for Automatic Private IP Addressing. If a device cannot obtain an IPv4 configuration through DHCP, it may assign itself an address from `169.254.0.0/16`. This generally allows only limited local-link communication.

### Q11. Does a successful DHCP renewal always change the IP address?

**Answer:** No. The DHCP server can renew the lease while keeping the same IP address. In our practical, the Wi-Fi adapter retained its address after renewal.

### Q12. How would you begin troubleshooting a Windows DHCP issue?

**Answer:** I would run `ipconfig /all` to inspect the IPv4 address, subnet mask, gateway, DHCP Enabled status, DHCP server and lease details. If the address is APIPA, I would investigate DHCP server availability, network connectivity, relay configuration and address-pool availability. I would use `ipconfig /renew` when appropriate and verify the result.

---

## 12. Key Takeaways

- DHCP automatically provides IP network configuration.
- DORA = Discover, Offer, Request, Acknowledgement.
- DHCPv4 uses UDP 67 (server) and UDP 68 (client).
- A lease is temporary; T1 and T2 are renewal and rebinding timers.
- DHCP reservations provide predictable addresses through server-side configuration.
- DHCP Relay enables DHCP across different subnets.
- DHCP Snooping helps defend against rogue DHCP servers.
- APIPA uses `169.254.0.0/16` and is a useful troubleshooting clue.
- `ipconfig /all`, `/release` and `/renew` are useful Windows DHCP commands.

**Day 06 complete:** Learned → Understood → Practised → Documented.

**The Blue Notebook**  
*Learn → Understand → Practice → Document → Share*
