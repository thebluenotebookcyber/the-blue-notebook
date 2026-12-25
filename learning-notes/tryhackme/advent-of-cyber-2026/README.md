# Advent of Cyber 2026 — Learning Recap

> 24 challenges. A wider view of cybersecurity. One step forward in my learning journey.

This page records my participation in TryHackMe Advent of Cyber 2026. I used the event to explore different areas of cybersecurity, practise beginner-level tasks, and connect concepts across domains.

I am documenting this as a learner. Completing a room introduces concepts and provides practice; it does not by itself demonstrate mastery.

## Navigate this collection

- [Topic index](topics/README.md) — browse the concepts explored and find related subject areas.
- [TryHackMe learning notes](../README.md) — return to the wider TryHackMe library.

## Areas explored

| Area | Topics encountered |
|---|---|
| Security fundamentals | Windows user-account auditing, password security, phishing awareness, Linux command-line fundamentals, OSINT |
| Web security | HTTP requests, web directory enumeration, Broken Access Control and IDOR, SQL injection, race conditions |
| AI security | Large language model fundamentals, prompt injection, indirect prompt injection |
| Blue Team and investigations | SOC fundamentals, alert triage, infostealer awareness, network traffic analysis, authentication-log analysis, digital forensics, Windows telemetry and LOLBins |
| Offensive security | Authorisation and scope, Nmap reconnaissance, TCP and UDP scanning, Linux privilege-escalation concepts |
| Cloud security | AWS fundamentals, IAM, identity permissions, least privilege |
| Capstone | A final practical scenario bringing together concepts from the event |

The [topic index](topics/README.md) records these areas in more detail and identifies where deeper notes still need to be written.

## Tools and technologies encountered

- Linux command line
- Wireshark and PCAP files
- Windows event logs and Sysmon
- Nmap and Netcat
- AWS CLI
- Log filtering and investigation commands such as `grep`
- File-analysis utilities such as `file`, `xxd`, `strings`, `exiftool`, and `binwalk`

These are tools and technologies encountered during the rooms. My familiarity varies, and I will continue practising them in dedicated, authorised labs.

## Key lessons

1. Investigate events using evidence and context rather than assumptions.
2. Network traffic and system logs can help reconstruct suspicious activity.
3. Legitimate tools and services can be misused by attackers.
4. Access should be limited to what a user or service actually needs.
5. Authorisation, scope, and safe testing matter in offensive security.
6. AI systems can be exposed to malicious instructions in external content.
7. Cybersecurity requires connecting knowledge across systems, networks, applications, and cloud environments.

## What I want to practise next

- Strengthen networking, Linux, and Windows fundamentals.
- Practise analysing authentication and system logs.
- Build confidence with Wireshark and Nmap in authorised labs.
- Continue developing hands-on SOC investigation skills.
- Explore cloud IAM and AI security in more depth.
- Revisit topics and write practical notes with commands, observations, and evidence.

## Documentation status

This page is an event-level recap. The topic index is a navigation aid, not a claim that every topic already has a complete standalone write-up. Individual notes will be added as I revisit and document the concepts properly.

**Learning approach:** Learn → Understand → Practice → Document → Share.

---

[TryHackMe Advent of Cyber](https://tryhackme.com/adventofcyber26)

**The Blue Notebook** — learning cybersecurity from the fundamentals, one page at a time.
