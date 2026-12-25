# 02 — Phases of Hacking

> The Blue Notebook | Cybersecurity Foundations  
> Learning approach: Learn → Understand → Investigate → Practise → Build → Document → Defend

## Learning status

- **Learning module:** Phases of Hacking
- **Coverage documented:** All five commonly taught phases
- **Knowledge checks:** Completed for all five concepts
- **Final concept quiz:** 4/5
- **Practical work:** No live target was tested as part of this lesson; examples are educational.

This note expands the introductory lesson into Red Team, Blue Team and Purple Team perspectives. Hands-on testing must be limited to systems owned by me or environments where explicit authorization exists.

---

## 1. Overview

The five commonly taught phases of hacking are:

1. Reconnaissance
2. Scanning
3. Gaining Access
4. Maintaining Access
5. Clearing Tracks

This is a simplified learning model. Real-world security assessments are not always linear, and authorized testing must follow a defined scope and Rules of Engagement.

## 2. Phase One — Reconnaissance

### Definition

Reconnaissance is the process of collecting information about a target before conducting further security testing.

### Types of reconnaissance

| Passive reconnaissance | Active reconnaissance |
|---|---|
| Uses publicly available information | Directly interacts with the target |
| May not contact target systems | Can generate detectable network activity |
| Examples: public websites, search engines and public DNS records | Examples: authorized probes and direct information requests |

### Red Team perspective

Understand the target's publicly exposed information, technologies and potential attack surface.

### Blue Team perspective

Look for unusual external requests, suspicious DNS activity and repeated information-gathering patterns. Passive reconnaissance can be difficult to detect because it may rely entirely on public information.

### Key distinction

Reconnaissance is broad information gathering. Scanning is a more focused examination of hosts, ports, services and potential weaknesses. Active reconnaissance and scanning can overlap.

---

## 3. Phase Two — Scanning

### Definition

Scanning involves examining systems, networks, ports, services and potential vulnerabilities to identify possible weaknesses.

### Common port states

| State | Meaning |
|---|---|
| Open | A service is accepting connections |
| Closed | The host is reachable, but no service is listening on that port |
| Filtered | A firewall or other network control prevents a clear determination |

### Common network ports

| Port | Service |
|---|---|
| 21 | FTP |
| 22 | SSH |
| 25 | SMTP |
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 3389 | RDP |

### Common tools

- **Nmap:** Network discovery and port scanning.
- **Nessus:** Vulnerability assessment.
- **OpenVAS:** Vulnerability scanning.

### Red Team perspective

Identify exposed services, outdated software and potential weaknesses within the authorized scope.

### Blue Team perspective

Monitor firewall records, network traffic, connection patterns and repeated requests to multiple ports.

**Important:** Scanning is not automatically malicious. Administrators and security teams also perform legitimate scans.

---

## 4. Phase Three — Gaining Access

### Definition

Gaining access means attempting to obtain access to a system by exploiting a weakness or using compromised credentials.

### Common attack categories

| Technique | Explanation |
|---|---|
| Brute force | Repeatedly trying possible passwords |
| Dictionary attack | Trying passwords from a prepared wordlist |
| Password spraying | Trying a small number of common passwords against multiple accounts |
| Credential stuffing | Reusing previously exposed username-password combinations |
| SQL injection | Manipulating database queries through unsafe application input |
| Phishing | Tricking users into revealing information or performing an action |

### Important Windows Event IDs

| Event ID | Meaning |
|---|---|
| 4624 | Successful logon |
| 4625 | Failed logon |
| 4672 | Special privileges assigned to a new logon |
| 4720 | User account created |
| 4728 | Member added to a security-enabled global group |

### Red Team perspective

Understand how weaknesses in authentication, applications and configurations can lead to unauthorized access.

### Blue Team perspective

Investigate failed and successful logons, source IP addresses, unusual account activity and unexpected privilege changes.

### Purple Team perspective

In an authorized lab, generate controlled authentication events, collect the logs, build a detection and validate whether the alert works.

---

## 5. Phase Four — Maintaining Access

### Definition

Maintaining access means establishing persistence so that access can continue across events such as system restarts or user logouts.

### Common persistence categories

- Scheduled tasks
- Startup programs
- Services
- Registry modifications
- Backdoors

### MITRE ATT&CK references

| Technique ID | Technique |
|---|---|
| T1053 | Scheduled Task/Job |
| T1547 | Boot or Logon Autostart Execution |
| T1543 | Create or Modify System Process |

### Important Windows Event IDs

| Event ID | Meaning |
|---|---|
| 4697 | Service installed (Security log) |
| 7045 | New service installed (System log) |
| 4698 | Scheduled task created |
| 4702 | Scheduled task updated |
| 4657 | Registry value modified, when appropriate auditing is enabled |

### Red Team perspective

Understand how persistence mechanisms can be abused during an authorized assessment.

### Blue Team perspective

Monitor unexpected scheduled tasks, services, startup entries, registry changes and unusual processes.

### Purple Team perspective

Simulate a benign persistence-related event in an isolated lab, verify the generated telemetry, create a detection and test it again.

---

## 6. Phase Five — Clearing Tracks

### Definition

Clearing tracks refers to attempts to conceal evidence of malicious activity and make investigation more difficult.

### Common anti-forensics categories

- Log deletion or manipulation
- Timestamp manipulation (timestomping)
- Disabling or impairing security tools
- Hiding files or processes
- Removing forensic evidence

### Important Windows Event IDs

| Event ID | Meaning |
|---|---|
| 1102 | Security audit log cleared |
| 104 | Event log cleared |
| 4719 | System audit policy changed |
| 4688 | Process creation, when process auditing is enabled |
| 4624 | Successful logon |
| 4625 | Failed logon |

### MITRE ATT&CK references

| Technique ID | Technique |
|---|---|
| T1070 | Indicator Removal |
| T1070.001 | Clear Windows Event Logs |
| T1070.006 | Timestomp |
| T1562 | Impair Defenses |

### Red Team perspective

Understand anti-forensics techniques and how attackers may attempt to conceal their activity.

### Blue Team perspective

Look for log-clearing events, unexpected audit-policy changes, gaps in telemetry and suspicious changes to security controls.

### Purple Team perspective

In an isolated, authorized lab, validate whether log-clearing activity is detected and whether events are successfully forwarded to centralized logging.

**Important:** Centralized logging helps preserve collected records outside individual endpoints. The absence of Event ID 1102 does not prove that logs were never manipulated. Event availability also depends on auditing, collection and retention configuration.

---

## 7. Five-phase comparison

| Phase | Main purpose | Defensive focus |
|---|---|---|
| Reconnaissance | Gather information | External activity and exposure |
| Scanning | Discover systems and weaknesses | Network and firewall monitoring |
| Gaining Access | Obtain access | Authentication and exploitation alerts |
| Maintaining Access | Establish persistence | Tasks, services and startup entries |
| Clearing Tracks | Conceal activity | Log integrity and security monitoring |

## 8. Purple Team validation workflow

For each relevant technique, follow this sequence:

1. **Red Team:** Understand the technique and its purpose.
2. **Blue Team:** Identify what evidence the activity generates.
3. **Detection:** Build a rule or monitoring approach.
4. **Purple Team:** Validate the detection using authorized lab activity.
5. **Improvement:** Fix gaps and repeat the test.

This turns theoretical knowledge into practical security skills. A detection should be tested against the telemetry actually available in the lab; do not assume that an event will exist unless the relevant auditing and collection are configured.

---

## 9. Interview preparation — questions with answers

### Q1. What are the five phases of hacking?

**Answer:** The five commonly taught phases are reconnaissance, scanning, gaining access, maintaining access and clearing tracks. They describe a simplified model of how an attacker may approach a target.

### Q2. What is the difference between passive and active reconnaissance?

**Answer:** Passive reconnaissance uses publicly available information and may not directly interact with the target. Active reconnaissance involves direct interaction with target systems and can generate detectable activity.

### Q3. What is the difference between reconnaissance and scanning?

**Answer:** Reconnaissance is broad information gathering. Scanning is a more focused examination of systems, ports, services and potential vulnerabilities.

### Q4. What is the difference between brute force and password spraying?

**Answer:** Brute force repeatedly attempts different passwords against an account. Password spraying tries a small number of common passwords against multiple accounts.

### Q5. What is persistence in cybersecurity?

**Answer:** Persistence refers to techniques used to maintain access to a system across events such as restarts or logouts.

### Q6. What is anti-forensics?

**Answer:** Anti-forensics refers to techniques intended to hide, alter or destroy digital evidence and make security investigations more difficult.

### Q7. Which Windows Event ID indicates that the Security audit log was cleared?

**Answer:** Event ID 1102 indicates that the Security audit log was cleared.

### Q8. Why is centralized logging important?

**Answer:** It helps preserve collected event records outside individual endpoints, making investigations more resilient if an endpoint's local logs are modified or deleted.

### Q9. What is the difference between Event ID 1102 and MITRE ATT&CK T1070.001?

**Answer:** Event ID 1102 is a Windows event identifier indicating that the Security audit log was cleared. T1070.001 is a MITRE ATT&CK sub-technique describing the behavior of clearing Windows Event Logs.

### Q10. What does a Purple Team do?

**Answer:** A Purple Team approach combines offensive and defensive security perspectives to validate detection capabilities, identify gaps, improve security controls and retest them.

---

## 10. Knowledge-check results

All five concepts included a knowledge check.

| Concept | Result |
|---|---|
| Reconnaissance | Completed |
| Scanning | Completed |
| Gaining Access | Completed; two incorrect answers were reviewed |
| Maintaining Access | Completed |
| Clearing Tracks | 4/5 |

### Final quiz correction

The incorrect answer was the MITRE ATT&CK technique for clearing Windows Event Logs.

- **Correct answer:** T1070.001 — Clear Windows Event Logs.
- **T1070:** The broader Indicator Removal technique.
- **1102:** A Windows Event ID indicating that the Security audit log was cleared.

Do not confuse a Windows Event ID with a MITRE ATT&CK technique ID; they identify different things.

---

## 11. Key takeaways

- Reconnaissance gathers information.
- Scanning discovers systems, services and potential weaknesses.
- Gaining access involves exploiting weaknesses or using compromised credentials.
- Maintaining access involves persistence.
- Clearing tracks involves concealing evidence.
- Windows Event Logs provide valuable investigation evidence.
- Centralized logging improves evidence preservation.
- MITRE ATT&CK provides a common framework for describing adversary techniques.
- Purple Team exercises validate whether defensive controls actually work.
- All practical testing must remain within authorization and scope.

**Learning principle:** Understand the attack, identify the evidence, build the detection, validate it and improve it.

---

*This document records concepts studied and knowledge checks completed. It does not claim that I have conducted a real-world penetration test, Red Team assessment, SOC investigation or incident response.*
