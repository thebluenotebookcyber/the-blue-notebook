# Day 03 — Subnetting Fundamentals

**Learning path:** Networking Fundamentals  
**Project:** The Blue Notebook  
**Learning approach:** Learn → Understand → Practice → Document → Share

## Learning objectives

By the end of this session, I learned how to:

- Explain subnetting, network segmentation, and broadcast domains.
- Understand how borrowing host bits creates smaller subnets.
- Calculate subnet sizes, usable host counts, subnet masks, and block sizes.
- Identify network, first usable, last usable, and broadcast addresses.
- Explain and perform Variable Length Subnet Masking (VLSM).
- Distinguish Fixed Length Subnet Masking (FLSM) from VLSM.

---

## 1. What is subnetting?

Subnetting is the process of dividing a larger IP network into smaller logical networks called **subnets**.

For example, an organisation may divide one network into separate subnets for IT, HR, Finance, and Management.

### Why do networks use subnetting?

- **Organisation:** Separate departments or network functions.
- **Efficient address allocation:** Give each subnet an appropriately sized address block.
- **Traffic management:** Reduce the scope of local broadcast traffic.
- **Security:** Apply different access-control rules between network segments.
- **Scalability:** Make it easier to expand and manage a network.

A router normally separates IPv4 broadcast domains. Broadcast traffic in one routed subnet is not normally forwarded into another subnet.

## 2. Network segmentation

Network segmentation means dividing a larger network into smaller logical or physical sections.

For example, a company may place employee devices, servers, guest Wi-Fi, and security cameras into separate network segments. This helps limit unnecessary communication and allows different security policies to be applied.

Subnetting is one common way to create IP-based network segments.

## 3. Broadcast domain

A broadcast domain is the part of a Layer 2 network in which a broadcast frame can be received by devices in that domain.

- Switches normally forward Layer 2 broadcasts within the same VLAN.
- Routers separate broadcast domains.
- VLANs can create separate Layer 2 broadcast domains on switching infrastructure.

**Real-world example:** A broadcast sent in the office employee VLAN should not automatically be forwarded into the guest Wi-Fi VLAN.

---

## 4. Borrowing bits

An IPv4 address contains 32 bits. The CIDR prefix identifies how many leading bits belong to the network portion. The remaining bits are available for host addressing within that subnet.

When we create smaller subnets from a larger network, we borrow bits from the host portion and use them as additional network bits.

### Example: Dividing a /24 into /25 subnets

Starting network: `192.168.1.0/24`

- A /24 has 24 network bits and 8 host bits.
- Changing /24 to /25 borrows 1 host bit.
- One borrowed bit creates `2^1 = 2` equal-sized subnets.
- Each /25 has 7 host bits, or 128 total addresses.
- Each ordinary /25 subnet has 126 traditionally usable host addresses.

| Subnet | Network address | Usable range | Broadcast |
|---|---|---|---|
| 1 | 192.168.1.0/25 | 192.168.1.1–192.168.1.126 | 192.168.1.127 |
| 2 | 192.168.1.128/25 | 192.168.1.129–192.168.1.254 | 192.168.1.255 |

### Important formulas

- Number of equal-sized subnets created by borrowing bits: `2^n`, where `n` is the number of borrowed bits.
- Total addresses per subnet: `2^h`, where `h` is the number of host bits.
- Traditionally usable host addresses in an ordinary IPv4 subnet: `2^h - 2`.

The usual subtraction of two excludes the network and broadcast addresses. Special cases such as /31 point-to-point links and /32 host routes have different rules.

## 5. Subnet sizes: /24 through /28

The following examples divide the same `192.168.1.0/24` network into equal-sized subnets at each prefix length.

| Prefix | Subnet mask | Borrowed bits from /24 | Host bits | Total addresses per subnet | Traditionally usable hosts |
|---|---|---:|---:|---:|---:|
| /24 | 255.255.255.0 | 0 | 8 | 256 | 254 |
| /25 | 255.255.255.128 | 1 | 7 | 128 | 126 |
| /26 | 255.255.255.192 | 2 | 6 | 64 | 62 |
| /27 | 255.255.255.224 | 3 | 5 | 32 | 30 |
| /28 | 255.255.255.240 | 4 | 4 | 16 | 14 |

### /26 example

Dividing `192.168.1.0/24` into /26 subnets gives four blocks:

| Network | Usable host range | Broadcast |
|---|---|---|
| 192.168.1.0/26 | .1–.62 | .63 |
| 192.168.1.64/26 | .65–.126 | .127 |
| 192.168.1.128/26 | .129–.190 | .191 |
| 192.168.1.192/26 | .193–.254 | .255 |

### /27 example

A /27 has 32 total addresses and 30 traditionally usable hosts. The block size is 32, so the network addresses increase by 32:

`192.168.1.0, .32, .64, .96, .128, .160, .192, .224`

| Network | Usable host range | Broadcast |
|---|---|---|
| 192.168.1.0/27 | .1–.30 | .31 |
| 192.168.1.32/27 | .33–.62 | .63 |
| 192.168.1.64/27 | .65–.94 | .95 |
| 192.168.1.96/27 | .97–.126 | .127 |
| 192.168.1.128/27 | .129–.158 | .159 |
| 192.168.1.160/27 | .161–.190 | .191 |
| 192.168.1.192/27 | .193–.222 | .223 |
| 192.168.1.224/27 | .225–.254 | .255 |

### /28 example

A /28 has 16 total addresses and 14 traditionally usable hosts. Its block size is 16.

For `192.168.10.0/24`, the /28 network addresses are:

`192.168.10.0, .16, .32, .48, .64, .80, .96, .112, .128, .144, .160, .176, .192, .208, .224, .240`

For example, `192.168.10.32/28` has:
- Network: `192.168.10.32`
- First usable: `192.168.10.33`
- Last usable: `192.168.10.46`
- Broadcast: `192.168.10.47`

---

## 6. Subnet mask and block size

A subnet mask identifies the network portion and host portion of an IPv4 address.

The CIDR prefix and subnet mask describe the same network boundary in different formats.

### Common masks and block sizes

| CIDR | Subnet mask | Block size in the final octet |
|---|---|---:|
| /25 | 255.255.255.128 | 128 |
| /26 | 255.255.255.192 | 64 |
| /27 | 255.255.255.224 | 32 |
| /28 | 255.255.255.240 | 16 |
| /29 | 255.255.255.248 | 8 |

For these examples, the block size can be calculated as:

`256 - value` of the interesting mask octet.

The interesting octet is the mask octet that is neither 255 nor 0.

**Example:** For `255.255.255.224`, the block size is `256 - 224 = 32`.

This method is useful for finding subnet boundaries quickly when the subnetting occurs in the final octet.

## 7. VLSM — Variable Length Subnet Masking

VLSM allows different subnets within the same larger address block to use different subnet masks and sizes.

This means each department can receive an address block suited to its actual host requirement instead of every department receiving an identical-sized subnet.

### Why use VLSM?

- Reduces unnecessary IP address waste.
- Supports departments or network segments of different sizes.
- Makes more efficient use of an allocated address block.
- Allows room for future network planning when address space is available.

**Real-world example:** A company may need 60 addresses for IT, 25 for HR, 10 for Finance, and 5 for Management. VLSM can assign a different subnet size to each department.

### VLSM allocation rule

A common allocation approach is to:

1. List all host requirements.
2. Sort them from largest to smallest.
3. Find the smallest subnet that can support each requirement.
4. Allocate correctly aligned, non-overlapping address blocks.
5. Verify each network address, usable range, and broadcast address.

For an ordinary IPv4 subnet, choose enough host bits so that `2^h - 2` is at least the required number of hosts.

### Worked VLSM example

A company owns `192.168.50.0/24` and needs:

| Department | Required hosts |
|---|---:|
| IT | 50 |
| HR | 20 |
| Finance | 10 |

First, calculate the smallest suitable subnet for each department:

| Department | Required hosts | Host bits | Prefix | Total addresses | Usable hosts |
|---|---:|---:|---:|---:|---:|
| IT | 50 | 6 | /26 | 64 | 62 |
| HR | 20 | 5 | /27 | 32 | 30 |
| Finance | 10 | 4 | /28 | 16 | 14 |

Allocate the largest subnet first:

| Department | Network/prefix | First usable | Last usable | Broadcast |
|---|---|---|---|---|
| IT | 192.168.50.0/26 | 192.168.50.1 | 192.168.50.62 | 192.168.50.63 |
| HR | 192.168.50.64/27 | 192.168.50.65 | 192.168.50.94 | 192.168.50.95 |
| Finance | 192.168.50.96/28 | 192.168.50.97 | 192.168.50.110 | 192.168.50.111 |

The remaining address space is `192.168.50.112–192.168.50.255`. It is unallocated space that can be planned for future subnets; it should not automatically be treated as one single subnet.

### Independent VLSM exercise

Address block: `192.168.100.0/24`

Requirements:
- Department A: 100 hosts
- Department B: 40 hosts
- Department C: 12 hosts

The correct allocation, from largest to smallest, is:

| Department | Required hosts | Prefix | Subnet mask | Network | First usable | Last usable | Broadcast |
|---|---:|---|---|---|---|---|---|
| A | 100 | /25 | 255.255.255.128 | 192.168.100.0 | 192.168.100.1 | 192.168.100.126 | 192.168.100.127 |
| B | 40 | /26 | 255.255.255.192 | 192.168.100.128 | 192.168.100.129 | 192.168.100.190 | 192.168.100.191 |
| C | 12 | /28 | 255.255.255.240 | 192.168.100.192 | 192.168.100.193 | 192.168.100.206 | 192.168.100.207 |

Verification:
- All three departments have enough traditionally usable host addresses.
- The subnet ranges do not overlap.
- The network addresses follow valid subnet boundaries.
- The remaining unallocated address space is `192.168.100.208–192.168.100.255` (48 addresses).

## 8. FLSM vs VLSM

| FLSM — Fixed Length Subnet Masking | VLSM — Variable Length Subnet Masking |
|---|---|
| All subnets use the same prefix length. | Subnets can use different prefix lengths. |
| All subnets have the same size. | Subnet sizes vary according to requirements. |
| Easier to plan in simple equal-sized networks. | More efficient when network segments have different host requirements. |
| Example: splitting a /24 into four /26 subnets. | Example: allocating /25, /26, and /28 subnets from a /24 block. |

---

## Practical work and observations

This session's practical work was performed through manual subnetting calculations and verification of address ranges. It was a calculation-based exercise; no router or switch configuration was performed.

### Practical exercise 1 — VLSM allocation

For `192.168.50.0/24`, I calculated suitable subnets for:
- IT: 50 hosts → /26
- HR: 20 hosts → /27
- Finance: 10 hosts → /28

I verified each network address, usable host range, broadcast address, and non-overlapping allocation.

### Practical exercise 2 — Independent VLSM allocation

For `192.168.100.0/24`, I independently calculated:
- Department A: 100 hosts → /25
- Department B: 40 hosts → /26
- Department C: 12 hosts → /28

All three subnet calculations were correct. The ranges were sequential, correctly aligned, and non-overlapping.

### Connection to my network configuration

In an earlier Windows networking exercise, my active Wi-Fi adapter showed:
- IPv4 address: `10.168.245.97`
- Subnet mask: `255.255.255.0` (`/24`)
- Default gateway: `10.168.245.229`

This is an example of an address configured within a /24 network. The subnetting calculations in this session helped me understand the network boundary and address range represented by that mask.

---

## Key takeaways

- Subnetting divides a larger IP network into smaller logical networks.
- Borrowing host bits increases the number of subnets while reducing the number of host bits in each subnet.
- The CIDR prefix determines the network/host boundary.
- The subnet mask and block size help identify subnet boundaries.
- The network address identifies the subnet; the broadcast address is used to reach all hosts in that IPv4 subnet.
- VLSM supports different subnet sizes within the same larger address block.
- VLSM allocation is commonly planned from the largest host requirement to the smallest.
- Every allocated subnet must be correctly aligned and must not overlap another subnet.

## Revision questions

1. What is subnetting, and why is it used?
2. What is a broadcast domain?
3. What happens when we borrow one host bit from a /24 network?
4. How many traditionally usable host addresses are available in a /26?
5. What is the block size of a /27 subnet mask?
6. What is the difference between a network address and a broadcast address?
7. What does VLSM stand for?
8. Why are VLSM subnets normally allocated from largest to smallest?
9. What is the difference between FLSM and VLSM?
10. Why must subnet ranges be aligned and non-overlapping?

## Day 03 completion

I completed the introductory subnetting theory and the two VLSM calculation exercises. I can now calculate basic subnet sizes, identify address ranges, and allocate different-sized subnets for different host requirements.

**Next learning direction:** Continue with the next networking fundamentals topic after revising subnet masks, CIDR, and VLSM.
