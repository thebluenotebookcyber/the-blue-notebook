# 01 — Introduction to Ethical Hacking & Cybersecurity

> The Blue Notebook | Cybersecurity Foundations  
> Learning approach: Learn → Understand → Investigate → Practise → Build → Document → Defend

## Learning status

- **Learning module:** Introduction to Ethical Hacking & Cybersecurity
- **Coverage documented:** Concepts studied so far from the first lesson
- **Current progress:** Hacking, hacker types, authorization and scope, vulnerabilities, remediation, threats, threat actors and risk
- **Not yet covered here:** Remaining lesson topics and practical exercises will be added as the course progresses.

This page records concepts covered during structured study, alongside additional explanations and examples developed through independent learning. It records what I have studied so far; it does not claim that I have completed a full penetration test or a real-world security assessment.

---

## 1. What is hacking?

Hacking is the use of technical knowledge and methods to examine, interact with, manipulate or gain access to computer systems, applications, networks or devices.

Hacking is not automatically criminal. The context matters, especially:

- **Authorization:** Do I have permission from the system owner?
- **Scope:** Which systems and activities am I allowed to test?
- **Conduct:** Am I following the agreed rules and avoiding harm or unauthorized access to data?

### Library analogy

Imagine a library with a restricted section:

- The restricted section represents a protected system or resource.
- A library card or explicit permission represents authorization.
- The library's entry rules represent scope and rules of engagement.
- Entering without permission is different from conducting an approved security check.

The analogy is useful for understanding access and permission, but real cybersecurity also includes actions such as disrupting services, stealing data, deploying malware or damaging systems.

### Key takeaway

The word *hacking* describes technical activity. Whether that activity is ethical or lawful depends on permission, scope, applicable law and what the person actually does.

---

## 2. Who is a hacker?

A hacker is a person who uses technical knowledge to understand, examine, access or manipulate computer systems and technology.

A person's label alone does not tell us whether a particular action is authorized. Always examine the permission, scope and behaviour involved.

## 3. White Hat, Black Hat and Grey Hat hackers

| Type | General meaning | Important distinction |
|---|---|---|
| White Hat | Works with authorization to identify and help fix security weaknesses. | Must stay within the approved scope and rules. |
| Black Hat | Uses hacking techniques for malicious or unauthorized purposes. | May steal information, cause damage, commit fraud or disrupt services. |
| Grey Hat | May investigate or discover weaknesses without prior authorization, often without an intended malicious purpose. | Good intentions do not make unauthorized testing automatically ethical or lawful. |

### Important nuance

- A person does not become a White Hat merely by reporting a vulnerability after testing without permission.
- Responsible disclosure can reduce harm, but it does not retroactively grant authorization.
- A Grey Hat researcher may report a weakness without exploiting it further. The term does not mean every such person behaves in exactly the same way.
- Bug bounty programs provide authorization only under their published rules, eligible targets and permitted testing methods.

### Career connection

Ethical cybersecurity includes both offensive and defensive work.

- **Offensive security examples:** penetration tester, application security tester and red team operator.
- **Defensive security examples:** SOC analyst, security operations analyst, incident responder and threat hunter.

---

## 4. Authorization, scope and Rules of Engagement

These three ideas are related, but they are not interchangeable.

### Authorization

Authorization is permission from the system owner or an authorized representative to perform specified security activities.

### Scope

Scope defines what the permission covers. It can specify:

- Systems, applications, domains, IP ranges or accounts that may be tested.
- Activities and testing methods that are permitted.
- Activities and assets that are excluded.
- Testing dates and time windows.
- Data-handling and safety restrictions.

### Rules of Engagement (RoE)

Rules of Engagement describe how the assessment must be conducted. They can cover testing windows, permitted techniques, communication contacts, escalation procedures, safety limits and evidence handling.

### Simple distinction

- **Authorization =** permission to test.
- **Scope =** what may be tested.
- **RoE =** how the testing must be conducted.

### Illustrative SecureCorp example

The following is a fictional example for learning, not a real authorization:

- Approved targets: `shop.securecorp.test` and `api.securecorp.test`
- Permitted work: agreed website security, authentication and access-control checks.
- Testing window: a specified period documented in the agreement.
- Exclusions: employee personal accounts, production customer databases, third-party payment systems and denial-of-service testing.

Permission to test one website does not automatically authorize testing another website, its database, employee accounts or a third-party service.

### Safe response when something is out of scope

If testing reveals a path to an excluded database or another unapproved asset:

1. Stop the activity that would cross the boundary.
2. Do not access, download or collect data from the excluded asset.
3. Record only the minimum information needed to describe the observation safely.
4. Report it through the agreed contact or escalation channel.
5. Wait for explicit authorization before doing any further testing.

Authorization should also be current. If the approved testing window expires, obtain an extension before continuing.

---

## 5. What is a vulnerability?

A **vulnerability** is a weakness in a system, application, network, device or security configuration that could be exploited or otherwise affect security.

Examples include:

| Area | Example |
|---|---|
| Web application | Broken access control |
| Software | A known security flaw in an unpatched version |
| Network | An incorrectly configured firewall |
| Authentication | A weak password policy |
| Server | An unnecessary service exposed to a network |

### Outdated software: warning sign vs vulnerability

Outdated software is not automatically vulnerable. The actual vulnerability is the specific security weakness that affects the software or its configuration.

Likewise, new software can contain vulnerabilities. Age alone does not establish whether a system is vulnerable.

### Example: access control

A website may authenticate a user correctly but fail to check whether that user is authorized to view a particular record. The missing or incorrect authorization check is a vulnerability.

A working login page does not guarantee that every action after login is properly protected.

---

## 6. Remediation and verification

**Remediation** means fixing a vulnerability or reducing the associated exposure. A patch is one possible remediation; configuration changes, removing an unnecessary service or changing access permissions may also be appropriate.

**Verification** means checking that the remediation worked.

A basic vulnerability-management sequence is:

1. Identify and document the weakness.
2. Assess its severity and potential impact.
3. Apply an appropriate remediation.
4. Verify the result using an approved, safe test.
5. Record evidence and update the finding's status.

Installing a patch is not, by itself, proof that the issue is resolved. The affected version, configuration and relevant behaviour should be checked. Fixing one vulnerability also does not prove that the whole system is secure; other weaknesses may remain.

---

## 7. What is a threat?

A **threat** is a potential cause of harm to a system, organization or person. A threat may exploit a vulnerability, but threats can also arise from accidents, failures or environmental events.

Examples include:

- A cybercriminal attempting to exploit a server.
- Malware that could disrupt or compromise a system.
- An employee accidentally deleting important data.
- A hardware failure that interrupts a critical service.
- A natural event that damages infrastructure.

### Threat actor

A **threat actor** is a person, group or other entity that can carry out or contribute to a threat. In the example of a cybercriminal attempting to exploit an unpatched server, the cybercriminal is the threat actor.

Do not confuse these terms:

- Vulnerability = the weakness.
- Threat actor = who or what may carry out the activity.
- Threat = the potential source or event of harm.

A vulnerability can exist even when nobody is currently trying to exploit it.

---

## 8. What is risk?

**Risk** is the possibility of loss or harm, considered in terms of factors such as likelihood and impact.

A simple conceptual model is:

`Risk ≈ Likelihood × Impact`

This is a teaching model, not a universal risk-scoring formula. Organizations may use more detailed methods and scoring systems.

### Example: two companies, same vulnerability

Assume two companies have the same server weakness and similar likelihood of exploitation:

- Company A stores only public information on the affected server.
- Company B stores sensitive customer and financial information on the affected server.

Company B could face a greater impact if the server is compromised, and therefore potentially greater risk. In a real assessment, likelihood, existing controls, exposure, recovery capability and other factors also matter.

### Quick comparison

| Term | Question it helps answer | Example |
|---|---|---|
| Vulnerability | What is the weakness? | Unpatched server flaw |
| Threat actor | Who may act? | Cybercriminal |
| Threat | What could cause harm? | Attempt to exploit the server |
| Risk | How likely and harmful could the outcome be? | Potential exposure of sensitive customer records |

---

## 9. Concept checks completed

These are learning checks completed during the lesson. They are not evidence of a real-world assessment.

- [x] Recognized that hacking is not automatically criminal; authorization and conduct matter.
- [x] Distinguished White Hat, Black Hat and Grey Hat at an introductory level.
- [x] Explained why good intentions do not replace authorization.
- [x] Identified that permission for one website does not authorize testing other assets.
- [x] Explained the difference between authorization, scope and Rules of Engagement.
- [x] Identified a security weakness as a vulnerability.
- [x] Explained why outdated software can be a warning sign without automatically proving a vulnerability.
- [x] Distinguished remediation from verification.
- [x] Identified a cybercriminal as a threat actor in the example.
- [x] Explained that a vulnerability can exist without an active attack.
- [x] Compared potential risk using likelihood and impact.

### One correction worth remembering

In the final three-question check, the correct mapping was:

1. Unpatched server's security weakness → **Vulnerability**
2. Cybercriminal attempting exploitation → **Threat actor**
3. Potential harm from customer data exposure → **Risk**

I initially selected *Threat actor* for the third question, then reviewed the distinction and corrected it.

---

## 10. Interview preparation — questions with answers

### Q1. What is hacking?

**Answer:** Hacking is the use of technical knowledge and methods to examine, interact with or gain access to computer systems, applications, networks or devices. It is not automatically criminal; authorization, scope, conduct and applicable law determine whether an activity is acceptable.

### Q2. What is the difference between White Hat, Black Hat and Grey Hat hackers?

**Answer:** White Hat hackers conduct security testing with authorization and within an agreed scope. Black Hat hackers use hacking techniques for malicious or unauthorized purposes. Grey Hat hackers may discover or investigate weaknesses without prior authorization, even if they do not intend harm. Good intentions do not automatically make unauthorized testing ethical or lawful.

### Q3. What is authorization in penetration testing?

**Answer:** Authorization is formal permission from the system owner or an authorized representative to perform specified security testing. A tester should confirm that permission is valid before starting.

### Q4. What is scope?

**Answer:** Scope defines the assets, systems, activities, methods, time periods and limitations covered by an assessment's authorization. Testing outside the approved scope is not permitted without further authorization.

### Q5. What are Rules of Engagement?

**Answer:** Rules of Engagement are the agreed instructions for conducting a security assessment. They can define permitted techniques, testing windows, communication, escalation, safety limits and evidence handling.

### Q6. What is a vulnerability?

**Answer:** A vulnerability is a weakness in a system, application, network, device or configuration that could affect security. Examples include broken access control, weak authentication and known unpatched software flaws.

### Q7. Is outdated software always vulnerable?

**Answer:** No. Outdated software can be a warning sign because it may lack security fixes, but age alone does not prove that a specific vulnerability exists. The actual software version, configuration and applicable security advisories need to be checked.

### Q8. What is the difference between remediation and verification?

**Answer:** Remediation is the action taken to fix or reduce a vulnerability. Verification is the process of checking that the fix worked. A finding should not be treated as resolved solely because someone says a patch was installed.

### Q9. What is the difference between a vulnerability and a threat?

**Answer:** A vulnerability is a weakness that could affect security. A threat is a potential cause or event of harm that may exploit a weakness or affect a system in another way.

### Q10. What is a threat actor?

**Answer:** A threat actor is a person, group or entity that can carry out or contribute to a threat. For example, a cybercriminal attempting to exploit a vulnerable server is a threat actor.

### Q11. Can a vulnerability exist if nobody has exploited it?

**Answer:** Yes. A vulnerability exists because a weakness is present. An active attack is not required for the weakness to exist.

### Q12. What is risk in cybersecurity?

**Answer:** Risk is the possibility of loss or harm, considering factors such as the likelihood of an event and its impact. The same vulnerability can create different levels of risk depending on the affected system, data, exposure and existing controls.

### Q13. What should a tester do after discovering an out-of-scope asset?

**Answer:** The tester should stop before accessing or testing the excluded asset, avoid collecting its data, document the observation safely and report it through the agreed channel. Further testing requires explicit authorization.

---

## 11. Practical work and evidence

No live target was tested as part of the concepts documented on this page. The examples above are educational scenarios.

Practical work will be added only when it is actually performed in an owned lab or an explicitly authorized training environment. Future evidence may include:

- Lab setup and target details.
- Commands or tools used, with their purpose explained.
- Sanitized screenshots and observations.
- Findings, remediation steps and verification results.
- Lessons learned and remaining questions.

## 12. What I need to revise

- A report after unauthorized testing does not retroactively grant permission.
- Authorization, scope and Rules of Engagement are related but different.
- Outdated software is a warning sign; identify the actual security flaw.
- A patch must be verified.
- Vulnerability, threat actor, threat and risk describe different parts of a security scenario.
- A vulnerability can exist even when no attack is happening.

---

*This document is a living learning note. I will update it as I continue the Internshala module, investigate additional concepts and complete safe practical exercises.*
