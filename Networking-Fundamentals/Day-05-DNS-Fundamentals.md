# Day 05 — DNS Fundamentals

**Track:** Networking Fundamentals  
**Project:** The Blue Notebook  
**Learning approach:** Learn → Understand → Practice → Document → Share

## 1. Learning objectives

By the end of this session, I learned how to:

- Explain what DNS does and why networks use it.
- Describe the DNS resolution process and the DNS hierarchy.
- Identify common DNS record types.
- Understand DNS over UDP/TCP port 53.
- Inspect DNS configuration, query records, and view the Windows DNS cache.
- Recognise common DNS threats and defensive technologies.

## 2. What is DNS?

DNS stands for **Domain Name System**. It translates human-readable domain names into information such as IP addresses so that devices can locate services on a network.

For example, instead of remembering a server's IP address, a user can enter `www.example.com`. DNS helps the device find the address associated with that name.

**Key point:** Forward DNS resolution commonly maps a domain name to an IP address. Reverse DNS uses a PTR record to map an IP address to a hostname.

## 3. DNS resolution process

A typical lookup can work like this:

1. The device checks its local DNS cache for a valid record.
2. If it does not have a usable answer, it sends the query to its configured recursive resolver.
3. The resolver checks its own cache.
4. If needed, the resolver follows DNS referrals: the Root DNS system points it towards the relevant TLD servers, and the TLD servers point it towards the domain's authoritative name servers.
5. The authoritative server provides the requested record.
6. The resolver returns the answer to the client and may cache it for the record's TTL.

**Important:** A resolver may already have a cached answer. Therefore, every lookup does not necessarily contact the Root, TLD, and authoritative servers.

### DNS hierarchy

| Component | Main responsibility |
|---|---|
| Recursive resolver | Looks up answers on behalf of the client; checks its cache and queries other DNS servers when needed |
| Root DNS server | Refers the resolver to the appropriate TLD name servers |
| TLD DNS server | Refers the resolver to the domain's authoritative name servers |
| Authoritative DNS server | Provides DNS records for the zone it serves |

Simplified path when the resolver needs to perform the full lookup:

`Client → Recursive Resolver → Root → TLD → Authoritative Server`

## 4. Common DNS record types

| Record | Purpose |
|---|---|
| A | Maps a name to an IPv4 address |
| AAAA | Maps a name to an IPv6 address |
| CNAME | Makes a name an alias of another domain name |
| MX | Identifies mail servers for a domain |
| NS | Identifies name servers for a DNS zone |
| TXT | Stores text data; commonly used for domain verification and email-security policies such as SPF, DKIM and DMARC |
| PTR | Provides reverse DNS information (IP address to hostname) |
| SOA | Stores administrative information about a DNS zone, including its serial number and timers |

### Useful record type numbers

- A = 1
- MX = 15
- TXT = 16
- AAAA = 28

## 5. DNS protocols and port

DNS commonly uses **port 53** over both UDP and TCP.

- **UDP 53:** Commonly used for ordinary DNS queries because it has low overhead.
- **TCP 53:** Used for DNS zone transfers and can also be used for responses that require TCP, such as when a UDP response is truncated.

UDP is connectionless. TCP provides a reliable, ordered connection.

## 6. DNS cache and TTL

A DNS cache temporarily stores previously obtained DNS records so that repeated lookups can be answered more quickly.

**TTL (Time To Live)** tells a caching resolver how long a DNS record may be cached. The remaining TTL generally decreases as time passes. When it expires, the cached record is no longer valid for use as a fresh cached answer and may need to be queried again.

### Windows DNS cache practical

Command used:

```cmd
ipconfig /displaydns
```

Observed entry:

| Field | Observed value |
|---|---|
| Record name | dns.msftncsi.com |
| Record type | 28 (AAAA) |
| First TTL observed | 2602 seconds |
| Second TTL observed | 2525 seconds |
| Data length | 16 bytes |
| Section | Answer |
| AAAA record | fd3e:4f5a:5b81::1 |

The TTL decreased by **77 seconds** between the two observations, while the displayed record and IPv6 address remained the same.

**What I learned:** I was able to inspect a cached DNS record and observe its TTL decreasing over time. The output I captured showed this Microsoft connectivity-check domain; it did not show an `example.com` cache entry at that time.

## 7. Windows DNS practicals

### Practical 1 — Inspect network configuration

Command:

```cmd
ipconfig /all
```

What I checked:

- The active Wi-Fi adapter.
- Whether DHCP was enabled.
- The IPv4 address and subnet mask.
- The default gateway.
- The configured DNS server.

**Observation:** The active Wi-Fi adapter had DHCP enabled. Its configured DNS server was the local gateway address (`192.168.0.1`). The output also showed an additional `0.0.0.0` DNS entry. I recorded this as an unusual configuration value rather than assuming it was a working resolver.

I did not include hostnames, MAC addresses, DUID/IAID values, or other device identifiers in this public documentation.

### Practical 2 — Query a domain

Command:

```cmd
nslookup example.com
```

**Observation:** The query succeeded and returned both IPv4 and IPv6 addresses. The DNS server was shown as `192.168.0.1`. Windows displayed the server name as `UnKnown`; this did not mean the DNS query had failed.

The response was labelled **Non-authoritative answer**. This is normal when an answer is returned by a recursive resolver or cache rather than directly by the domain's authoritative server.

### Practical 3 — Query specific record types

IPv4 lookup:

```cmd
nslookup -type=A example.com
```

**Observation:** The query returned IPv4 addresses.

IPv6 lookup:

```cmd
nslookup -type=AAAA example.com
```

**Observation:** The query returned IPv6 addresses.

These two commands helped me see the difference between A and AAAA records in actual DNS responses.

### Practical 4 — Inspect the DNS cache

Command:

```cmd
ipconfig /displaydns
```

The first attempt in a normal Command Prompt returned an elevation-required message. I reopened Command Prompt with administrator privileges and ran the command successfully.

I then ran it again and compared the TTL values. The observed TTL changed from 2602 to 2525 seconds.

### Other useful commands

| Command | Purpose |
|---|---|
| `ipconfig /all` | Displays detailed network configuration, including DNS servers |
| `nslookup example.com` | Queries DNS for a domain |
| `nslookup -type=A example.com` | Requests A records |
| `nslookup -type=AAAA example.com` | Requests AAAA records |
| `ipconfig /displaydns` | Displays the Windows DNS resolver cache |
| `ipconfig /flushdns` | Clears the Windows DNS resolver cache |

## 8. DNS security

| Term or technology | Meaning |
|---|---|
| DNS spoofing | Supplying false DNS information |
| DNS cache poisoning | Inserting false DNS data into a cache, potentially redirecting users |
| DNS hijacking | Redirecting DNS requests by changing DNS settings or controlling DNS infrastructure |
| DNS tunnelling | Carrying data through DNS queries and responses, sometimes as a covert communication channel |
| DNSSEC | Uses digital signatures to help verify DNS data authenticity and integrity |
| DoH | DNS over HTTPS; protects DNS queries using HTTPS encryption |
| DoT | DNS over TLS; protects DNS queries using TLS encryption |
| DNS filtering | Blocks or redirects queries for known malicious or unwanted domains |

**Important distinctions:**

- DNSSEC helps validate DNS data; it does not encrypt DNS queries.
- DoH and DoT encrypt the connection between a client and its DNS resolver.
- Flushing the local DNS cache removes local cached entries. It does not automatically clear a poisoned record on an upstream resolver.
- DNS filtering can help reduce exposure to known malicious domains, but it is not a complete security solution.

## 9. Key takeaways

- DNS helps devices find services by translating domain names into IP addresses.
- A recursive resolver performs lookups on behalf of a client and may answer from its cache.
- Root and TLD servers provide referrals; authoritative servers provide records for their zones.
- A records are for IPv4; AAAA records are for IPv6.
- DNS commonly uses UDP and TCP port 53.
- TTL controls how long a DNS record may remain in a cache.
- Windows provides `nslookup`, `ipconfig /all`, and `ipconfig /displaydns` for DNS-related troubleshooting.
- DNSSEC, DoH, DoT, and DNS filtering address different security needs.

## 10. Final revision quiz

**Result: 10/10**

I answered all ten questions correctly.

Topics tested:

1. Purpose of DNS.
2. Recursive DNS resolver.
3. A record.
4. MX record.
5. DNS port 53.
6. TTL.
7. Windows DNS cache command.
8. DNS cache poisoning.
9. DNSSEC.
10. DNS tunnelling.

## 11. Personal learning reflection

Today I learned how DNS works beyond simply translating a domain name into an IP address. I followed the DNS hierarchy, studied common record types, and practised DNS lookups using Windows Command Prompt. I also inspected the Windows DNS cache and observed a TTL value decreasing between two checks.

The practicals helped me connect the theory to real command output. I also learned the differences between DNS cache poisoning, DNS hijacking, DNSSEC, encrypted DNS, and DNS tunnelling.

---

**The Blue Notebook**  
*Learn → Understand → Practice → Document → Share*
