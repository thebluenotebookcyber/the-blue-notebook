# 03 — Network Attacks

> The Blue Notebook | Cybersecurity Foundations  
> Learning approach: Learn → Understand → Investigate → Practise → Build → Document → Defend

## Learning status

- **Learning module:** Network Attacks
- **Coverage documented:** DoS, MITM, malware, password attacks, eavesdropping and ransomware
- **Knowledge checks:** Completed
- **Internshala lesson quiz:** 5/5 — all answers confirmed correct, including the corrected MITM/eavesdropping selection
- **Practical work:** No live network or third-party system was tested as part of this lesson; examples are educational.

This note explains the attacks from both offensive and defensive perspectives. Any practical testing must stay inside an owned lab or an environment where explicit authorization exists.

---

## 1. What is a network attack?

A **network attack** is an attempt to misuse, disrupt, intercept or gain unauthorized access to systems or data through network-connected devices, services or communications.

Network attacks can target different security goals:

- **Confidentiality:** Prevent unauthorized people from reading information.
- **Integrity:** Prevent unauthorized changes to information.
- **Availability:** Keep systems and services accessible to legitimate users.

An attack may affect more than one goal. For example, ransomware can affect availability by making files inaccessible and integrity if data is altered.

## 2. Denial of Service (DoS) and Distributed Denial of Service (DDoS)

### Definition

A **Denial of Service (DoS)** attack attempts to make a system, application or network service unavailable to legitimate users, commonly by overwhelming a resource or exploiting a weakness.

A **Distributed Denial of Service (DDoS)** attack comes from multiple sources or compromised devices, making the traffic distributed rather than originating from a single source.

### Analogy

Imagine a venue entrance designed for a limited number of visitors. A huge crowd blocks the entrance, so genuine visitors cannot get inside. A DoS attack creates a similar availability problem for a digital service.

### DoS vs DDoS

| DoS | DDoS |
|---|---|
| Attack activity comes from a single source in the basic model. | Attack traffic comes from multiple sources. |
| May be easier to trace to its source. | Multiple distributed sources can make mitigation and attribution more difficult. |
| Attempts to exhaust or disrupt a target resource. | Has the same broad goal, using distributed traffic or requests. |

### Red Team perspective

Understand which service or resource is exposed and how availability could be affected. Any simulation must be explicitly authorized, carefully scoped and designed not to disrupt real users.

### Blue Team perspective

Monitor traffic volume, request rates, connection patterns, resource utilization and service health. Look for unusual spikes, traffic from many sources, and changes in latency or error rates.

### Defensive measures

- Rate limiting and traffic filtering.
- DDoS protection services and upstream mitigation.
- Network segmentation and resilient architecture.
- Capacity planning, health monitoring and incident procedures.

**Important:** A sudden traffic spike is not automatically an attack. Legitimate demand, software problems and configuration errors can also cause service degradation. Investigate the context.

## 3. Man-in-the-Middle (MITM)

### Definition

A **Man-in-the-Middle (MITM)** attack occurs when an attacker positions themselves between two communicating parties and intercepts their communication. Depending on the technique and circumstances, the attacker may also alter, inject or relay information.

### Simple example

A user believes they are communicating directly with a legitimate service. An attacker interferes with the communication path and may observe or manipulate information exchanged between them.

### Red Team perspective

Understand where trust in a communication path can be abused, such as weak network protections, unsafe configurations or users accepting invalid security warnings. Testing must be authorized.

### Blue Team perspective

Look for suspicious network changes, unexpected certificates or certificate warnings, unusual gateway or DNS behaviour, and signs that communication is not reaching the intended service securely.

### Defensive measures

- Use correctly configured HTTPS/TLS.
- Validate certificates and do not ignore certificate warnings.
- Secure Wi-Fi and network infrastructure.
- Use trusted networks and VPNs where appropriate.
- Apply secure DNS and endpoint protections.

**Key point:** Encryption and certificate validation help protect communication, but they do not make every endpoint or application automatically trustworthy.

## 4. Eavesdropping

### Definition

**Eavesdropping** is the unauthorized observation or capture of communication to obtain information. It is generally passive: the attacker listens or monitors rather than changing the communication.

Network packet capture is one way communication may be observed. Captured traffic can expose sensitive information if it is not adequately protected.

### MITM vs Eavesdropping

| Man-in-the-Middle | Eavesdropping |
|---|---|
| Attacker interferes with the communication path. | Attacker observes or captures communication. |
| May intercept, relay or modify data. | Usually does not modify the communication. |
| Can affect integrity and confidentiality. | Primarily threatens confidentiality. |

The two concepts can overlap: a MITM position may also allow an attacker to eavesdrop. The important distinction is whether the attacker is interfering with the communication path and potentially modifying it.

### Defensive measures

- Encrypt data in transit using correctly configured TLS.
- Avoid sending credentials or sensitive information over untrusted, unprotected connections.
- Secure wireless networks.
- Monitor for unauthorized devices and suspicious network access.

## 5. Malware

### Definition

**Malware** means malicious software designed to perform harmful or unauthorized actions, such as stealing information, disrupting systems, spying on users or providing unauthorized access.

Malware is a broad category, not one specific attack technique.

### Common malware categories

| Type | Basic explanation |
|---|---|
| Virus | Attaches to a file or program and spreads when the infected host is executed or shared. |
| Worm | Can self-propagate across systems or networks without needing to attach to another host file. |
| Trojan | Disguises itself as legitimate or useful software to trick a user into running it. |
| Spyware | Secretly collects information about a user or system. |
| Rootkit | Attempts to hide malicious activity or maintain privileged access. |
| Ransomware | Makes data or systems inaccessible, commonly through encryption, and demands payment. |

These categories describe different behaviours. A single malware family may combine several capabilities.

### Red Team perspective

Study malware behaviour, delivery concepts and indicators in a controlled training environment. Do not deploy malware against real users or systems.

### Blue Team perspective

Investigate endpoint alerts, suspicious process activity, unexpected file changes, persistence indicators, unusual network connections and security-tool detections.

### Defensive measures

- Keep operating systems and applications updated.
- Use reputable endpoint protection and EDR.
- Restrict unnecessary privileges.
- Control application execution where practical.
- Maintain tested offline or protected backups.
- Train users to recognize suspicious attachments and downloads.

## 6. Password attacks

Password attacks attempt to obtain or misuse account credentials. Common methods include:

| Technique | Explanation |
|---|---|
| Brute force | Repeatedly tries possible password combinations against an account or authentication point. |
| Dictionary attack | Tries passwords from a prepared list of likely words and passwords. |
| Credential stuffing | Tests username/password pairs exposed in previous breaches against other services. |
| Password spraying | Tries a small number of commonly used passwords across many accounts to reduce repeated failures against one account. |

### Important distinctions

- **Brute force:** Many password guesses against a target account.
- **Password spraying:** A small set of password guesses across many accounts.
- **Credential stuffing:** Reuses credentials obtained from another breach.
- **Dictionary attack:** Uses a list of likely passwords rather than every possible combination.

### Blue Team evidence

Authentication logs can show repeated failed logins, unusual source IP addresses, attempts across many accounts, unfamiliar locations, and successful logins following suspicious failures.

For Windows environments, examples include:

| Windows Event ID | Meaning |
|---|---|
| 4624 | Successful logon |
| 4625 | Failed logon |
| 4740 | A user account was locked out |

Event availability and detail depend on the system, audit policy and log collection configuration.

### Defensive measures

- Use long, unique passwords and a password manager.
- Enable multi-factor authentication (MFA).
- Apply rate limits, lockout or risk-based authentication controls carefully.
- Monitor unusual authentication patterns.
- Prevent password reuse and check exposed credentials through approved security processes.

## 7. Ransomware

### Definition

**Ransomware** is malware that makes data or systems inaccessible and demands payment for restoration or decryption. Encryption of files is common, but ransomware incidents may also involve data theft, extortion or disruption.

### Typical impact

- Users may lose access to important files.
- Business operations can be interrupted.
- Sensitive data may be stolen and threatened with disclosure.
- Recovery can require rebuilding systems and restoring clean backups.

**Paying a ransom does not guarantee that files will be recovered or stolen data will be deleted.**

### Red Team perspective

Understand ransomware behaviour and the security weaknesses that can enable an incident. Use benign simulations and approved training labs rather than real ransomware.

### Blue Team perspective

Investigate unusual file modification patterns, unexpected encryption-like activity, suspicious process execution, endpoint alerts, unusual remote access and possible data exfiltration.

### Defensive and recovery measures

- Maintain regular, protected and tested backups.
- Use endpoint detection and response.
- Patch exposed systems and secure remote access.
- Apply least privilege and network segmentation.
- Prepare an incident response and recovery plan.
- Isolate affected systems when appropriate and follow the organization's incident procedures.

## 8. Attack comparison

| Attack | Main action | Primary security impact |
|---|---|---|
| DoS / DDoS | Overwhelms or disrupts a service | Availability |
| MITM | Intercepts and may modify communication | Confidentiality and integrity |
| Eavesdropping | Secretly observes communication | Confidentiality |
| Malware | Executes malicious software behaviour | Depends on the malware; may affect all three |
| Password attacks | Attempts to compromise credentials | Confidentiality and access control; may lead to further impact |
| Ransomware | Makes data or systems inaccessible and demands payment | Availability; potentially integrity and confidentiality |

## 9. Red Team, Blue Team and Purple Team workflow

Use the three perspectives to turn theory into defensive understanding:

1. **Red Team — Understand the attack:** Learn the objective, prerequisites and likely behaviour of the technique.
2. **Blue Team — Identify evidence:** Determine what network, endpoint, authentication or application telemetry may be generated.
3. **Detection — Build a hypothesis:** Define what suspicious behaviour should be monitored and what context is needed.
4. **Purple Team — Validate safely:** Use a benign, authorized lab simulation to check whether the telemetry and detection work.
5. **Improve — Retest:** Tune the detection, document gaps and validate the improvement.

A detection should be based on telemetry actually available in the environment. Do not assume that a log or alert exists unless the relevant auditing and collection are configured.

## 10. SOC investigation perspective

A SOC analyst should not classify an event as malicious based on one indicator alone. The analyst gathers context, correlates evidence and follows the organization's escalation process.

| Scenario | Useful evidence to review |
|---|---|
| Possible DoS / DDoS | Traffic volume, request rate, source distribution, firewall or load-balancer logs, CPU/memory use, latency and service health |
| Possible MITM | Certificate warnings, DNS or gateway changes, network anomalies, endpoint alerts and user reports |
| Possible eavesdropping | Unexpected network devices, unusual access to network segments, insecure protocols and network monitoring findings |
| Possible malware | EDR alerts, process trees, file changes, persistence indicators, hashes and outbound connections |
| Password attack | Failed and successful logons, source IPs, targeted accounts, lockouts, MFA events and sign-in context |
| Possible ransomware | File modification spikes, suspicious processes, ransom notes, endpoint alerts, affected hosts and backup status |

### Basic investigation sequence

1. Validate the alert and identify the affected asset or account.
2. Establish the time range and gather relevant logs.
3. Correlate endpoint, network and authentication evidence.
4. Determine scope, impact and whether activity is continuing.
5. Follow approved containment and escalation procedures.
6. Document evidence, actions, decisions and outstanding questions.

## 11. Knowledge-check and Internshala quiz results

The lesson's knowledge checks and five-question Internshala quiz were completed.

| Topic checked | Key point |
|---|---|
| DoS | The objective is to prevent legitimate users from accessing a service by disrupting availability. |
| MITM vs eavesdropping | MITM interferes with the communication path and may modify data; eavesdropping observes communication. |
| Ransomware | Locks or encrypts data and demands payment. |
| DoS analogy | A huge crowd blocking a venue entrance represents legitimate users being unable to access a service. |
| Script kiddies | Often use ready-made tools or scripts with limited understanding of how they work. |

**Quiz result:** 5/5 correct. The MITM/eavesdropping answer was initially mistyped in chat and then explicitly corrected to option A before the result was counted.

## 12. Interview preparation — questions with answers

### Q1. What is a network attack?

**Answer:** A network attack is an attempt to misuse, disrupt, intercept or gain unauthorized access to systems or data through network-connected devices, services or communications.

### Q2. What is the difference between DoS and DDoS?

**Answer:** A DoS attack attempts to make a service unavailable and, in the basic model, originates from one source. A DDoS attack uses multiple distributed sources to overwhelm or disrupt the target.

### Q3. What is the main goal of a DoS attack?

**Answer:** Its main goal is to affect availability by preventing legitimate users from accessing a service or network resource.

### Q4. What is a Man-in-the-Middle attack?

**Answer:** A MITM attack occurs when an attacker positions themselves between communicating parties and intercepts their communication. The attacker may also modify or relay the data.

### Q5. How is MITM different from eavesdropping?

**Answer:** MITM involves interference with the communication path and may allow the attacker to modify data. Eavesdropping generally means passively observing or capturing communication without changing it. A MITM attack can also include eavesdropping.

### Q6. What is malware?

**Answer:** Malware is malicious software designed to perform harmful or unauthorized actions, such as stealing information, disrupting systems, spying on users or providing unauthorized access.

### Q7. What is the difference between a virus and a worm?

**Answer:** A virus attaches to a host file or program and spreads when that host is executed or shared. A worm can self-propagate across systems or networks without needing to attach to another host file.

### Q8. What is a Trojan?

**Answer:** A Trojan is malicious software disguised as legitimate or useful software to trick a user into running it. Unlike a worm, it does not inherently self-propagate.

### Q9. What is the difference between brute force and password spraying?

**Answer:** Brute force tries many possible passwords against a target account. Password spraying tries a small number of common passwords across many accounts.

### Q10. What is credential stuffing?

**Answer:** Credential stuffing is the automated testing of username and password combinations exposed in previous breaches against other services. It succeeds when users reuse passwords.

### Q11. What is ransomware?

**Answer:** Ransomware is malware that makes data or systems inaccessible, commonly by encrypting files, and demands payment for restoration or decryption. Payment does not guarantee recovery.

### Q12. What should an organization do to reduce ransomware risk?

**Answer:** It should maintain tested protected backups, patch systems, secure remote access, apply least privilege, use endpoint protection and prepare an incident response and recovery plan.

### Q13. What evidence might a SOC analyst review during a suspected password attack?

**Answer:** The analyst may review failed and successful logons, source IP addresses, targeted accounts, account lockouts, MFA events, sign-in locations and the timing or pattern of authentication attempts.

### Q14. Why should a SOC analyst correlate multiple sources of evidence?

**Answer:** One event by itself may be benign or misleading. Correlating network, endpoint, authentication and application evidence provides context, helps determine scope and supports a more accurate decision.

### Q15. What is the Purple Team approach to validating a detection?

**Answer:** The Red Team perspective identifies and safely simulates an authorized technique. The Blue Team identifies the expected telemetry and detection. Both perspectives review the result, fix gaps and retest to confirm the improvement.

## 13. Key takeaways

- DoS and DDoS primarily threaten availability.
- MITM interferes with communication and may modify data.
- Eavesdropping observes communication and primarily threatens confidentiality.
- Malware is a broad category that includes viruses, worms, Trojans, spyware, rootkits and ransomware.
- Password attacks use different methods; brute force, spraying and credential stuffing are not interchangeable.
- Ransomware can disrupt operations and may involve data theft as well as encryption.
- SOC investigations rely on evidence and context, not assumptions from one alert.
- Purple Team validation helps confirm whether defensive telemetry and detections work.
- All practical testing must remain within explicit authorization and scope.

---

*This document records concepts studied and knowledge checks completed. It does not claim that I have conducted a real-world penetration test, deployed malware, performed a SOC investigation or responded to a live ransomware incident.*
