# 04 — Physical Attacks & Wireless Attacks

> The Blue Notebook | Cybersecurity Foundations  
> Learn → Understand → Investigate → Practise → Document → Defend

## Learning status

- Physical security and physical attacks: studied and documented.
- Physical attack scenarios: completed as a coaching exercise.
- Windows USB investigation: completed as a read-only device inventory and registry review.
- Wireless attacks: pending study; this document will be expanded after that section is studied.
- Lab scope: personal Windows 11 system. No malicious USB device, payload or third-party system was tested.

## 1. Physical security fundamentals

Physical security protects people, facilities, devices, infrastructure and information against physical threats, damage, theft and unauthorised access. Examples include unauthorised server-room entry, laptop theft, access to unattended workstations, unauthorised device connections, cable disconnection and equipment tampering.

| Area | Purpose | Examples |
|---|---|---|
| Physical access control | Restrict unauthorised entry | Access cards, biometric locks, guards |
| Physical monitoring | Identify suspicious activity | CCTV, alarms, access logs, visitor records |
| Equipment protection | Protect infrastructure | Locked racks, cable protection, restricted ports |

## 2. Types of security controls

- **Preventive:** Stop an incident before it happens. Examples: biometric locks, access cards, locked server rooms, security guards and automatic workstation locking.
- **Detective:** Identify suspicious activity or an incident. Examples: CCTV, motion sensors, door-access logs, alarms and environmental monitoring.
- **Corrective:** Fix damage or address an incident's effects. Examples: replacing a damaged switch, repairing cables and resetting compromised credentials.
- **Recovery:** Restore normal operations after disruption. Examples: restoring backups, recovering services and rebuilding affected systems.

**Quick revision:** Preventive = Stop it. Detective = Spot it. Corrective = Fix it. Recovery = Restore it.

Classify a control by what it does in the scenario, not merely by its name.

## 3. Common physical attacks

### 3.1 Tailgating

Tailgating occurs when an unauthorised person follows an authorised person into a restricted area without the authorised person's knowledge. Example: an employee scans an access card to enter a server room and an unknown person follows without presenting their own credential.

| Tailgating | Piggybacking |
|---|---|
| The unauthorised person follows without the employee's knowledge. | The authorised person knowingly allows the other person to enter. |

Some materials use these terms interchangeably.

- **Red Team:** Assess access-control procedures with explicit permission.
- **Blue Team:** Review access logs, CCTV, door sensors, visitor records and security reports. One credential entry while two people appear on CCTV is an indicator, not proof by itself.
- **Purple Team:** Validate door controls, alerting, logging, investigation and escalation.

Defences include anti-tailgating systems, turnstiles, mantraps, guards, CCTV, visitor verification and employee awareness.

### 3.2 Shoulder surfing

Shoulder surfing is observing another person's screen, keyboard or activity to obtain sensitive information such as passwords, PINs, OTPs, banking details or confidential documents.

Defences include privacy filters, careful screen positioning, avoiding sensitive work in public and employee awareness. MFA adds an authentication layer but does not prevent someone observing information on a screen or keyboard.

### 3.3 Dumpster diving

Dumpster diving involves searching discarded materials to obtain confidential or useful information. Examples include employee records, invoices, password notes, network diagrams, customer information and discarded storage media.

Information found this way may support targeted phishing, social engineering or reconnaissance. It does not automatically prove that a later attack originated from that material; evidence must be correlated.

Defences include cross-cut shredding, locked disposal bins, secure media destruction, data sanitisation and documented retention/disposal policies.

### 3.4 Device theft and physical tampering

Device theft involves stealing laptops, smartphones, external drives, USB storage or networking equipment. Physical tampering involves unauthorised interference with hardware, connections or device security mechanisms.

Risks include confidential data exposure, credential theft, session compromise and service disruption.

Defences include full-disk encryption, device tracking and MDM, remote locking/wiping, strong authentication, physical locks and asset inventory.

**Important:** Full-disk encryption protects data at rest. It does not automatically protect an already-unlocked session. If a device is stolen while logged in, active sessions, tokens and accessible files may remain at risk.

### 3.5 Evil Maid attack

An Evil Maid attack involves temporary unauthorised physical access to an unattended device and secret tampering with its security mechanisms, potentially compromising the startup process or weakening device protections.

| Control | Purpose |
|---|---|
| Secure Boot | Helps ensure trusted boot software is used |
| TPM | Helps protect cryptographic keys and support platform integrity |
| Full-disk encryption | Protects stored data when the device is powered off or otherwise locked as designed |
| Firmware protection | Helps restrict unauthorised firmware configuration changes |
| Physical security | Restricts unauthorised access |
| Tamper-evident measures | Can help reveal physical interference |

Secure Boot, TPM and full-disk encryption serve different purposes; they are complementary, not interchangeable.

### 3.6 Malicious USB attacks and USB baiting

USB baiting is a social-engineering technique in which an attacker leaves USB devices where people may find them, hoping curiosity leads someone to connect one.

Common risks:
1. **Malicious files:** Executables, scripts or documents that attempt to run harmful content.
2. **BadUSB:** A device impersonates another type of hardware, such as a keyboard, and may send unauthorised input.
3. **Data theft:** Files may be copied if device and data-access controls are weak.

USB baiting describes the social-engineering lure. BadUSB describes a technical device-behaviour technique.

Defences include USB device control, EDR, application control, antivirus, device logging and employee awareness.

## 4. Red Team, Blue Team and Purple Team

- **Red Team:** In an authorised assessment, evaluate physical access procedures, unattended devices, removable-media controls and equipment protection. Stay within the approved scope.
- **Blue Team:** Monitor access-control logs, CCTV, door sensors, visitor records, endpoint/EDR telemetry, USB device records, Windows Event Logs, authentication/cloud logs and asset inventory.
- **Purple Team:** Validate access restrictions, USB policies, endpoint alerts, logging, investigation and escalation. Record gaps and improve controls.

## 5. SOC investigation examples

| Incident | Evidence to examine |
|---|---|
| Suspected tailgating | CCTV, access logs, door sensors, visitor records |
| Suspected shoulder surfing | Authentication history, unusual logins, session activity, user report |
| Suspected dumpster diving | Disposal records, CCTV, suspicious phishing messages and related telemetry |
| Stolen device | MDM/EDR status, authentication, VPN, SSO and cloud-access logs |
| Suspected Evil Maid activity | Device-integrity warnings, Secure Boot/firmware records, physical access reports |
| Suspicious USB activity | Device records, relevant event logs, process execution, file activity and endpoint alerts |

### Example: stolen company laptop

1. Report and classify the incident.
2. Coordinate containment with IT/security.
3. Revoke active sessions and relevant tokens.
4. Use MDM to lock or wipe the device when appropriate.
5. Reset potentially exposed credentials.
6. Investigate authentication and cloud-access activity.
7. Preserve evidence and follow the incident procedure.

Do not automatically wipe or shut down a device without considering forensic evidence preservation and the response plan.

## 6. Practical lab — Windows USB device monitoring

**Lab type:** Defensive investigation  
**System:** Personal Windows 11 computer  
**Tools:** PowerShell, Event Viewer and Windows Registry  
**Purpose:** Learn how Windows identifies USB devices and how an analyst can inspect available device records.

**Safety and scope:** This was a read-only inventory and registry-review exercise. No malicious USB device or payload was used. No external USB storage device was available for a controlled connection test.

### Step 1 — enumerate currently present USB devices

~~~powershell
Get-PnpDevice -PresentOnly |
Where-Object { $_.InstanceId -like "USB*" } |
Format-Table Status, Class, FriendlyName, InstanceId -AutoSize
~~~

Observed descriptions included USB Root Hub (USB 3.0), USB Composite Device, Realtek Bluetooth Adapter and USB2.0 HD UVC WebCam. No obvious USB flash drive appeared in this snapshot.

**Interpretation:** PresentOnly limits the query to devices Windows currently reports as present. This snapshot does not prove that no removable storage device was ever connected.

### Step 2 — inspect present disk devices and USBSTOR identifiers

~~~powershell
Get-PnpDevice -PresentOnly |
Where-Object {
    $_.InstanceId -like "USBSTOR*" -or
    $_.Class -eq "DiskDrive"
} |
Format-Table Status, Class, FriendlyName, InstanceId -AutoSize
~~~

Observed result: Windows listed the internal Western Digital NVMe SSD.

**Interpretation:** This was the computer's internal drive, not a USB flash drive. A SCSI\DISK instance path is a Windows device-instance naming format and does not by itself mean the physical drive is an external SCSI device.

### Step 3 — inspect DriverFrameworks-UserMode Operational log

Event Viewer location: Applications and Services Logs → Microsoft → Windows → DriverFrameworks-UserMode → Operational.

The log was initially disabled. It was enabled and checked:

~~~powershell
Get-WinEvent -ListLog "Microsoft-Windows-DriverFrameworks-UserMode/Operational" |
Format-List LogName, IsEnabled, RecordCount
~~~

Observed result:

~~~text
LogName     : Microsoft-Windows-DriverFrameworks-UserMode/Operational
IsEnabled   : True
RecordCount : 0
~~~

An attempt to retrieve recent events returned no events:

~~~powershell
Get-WinEvent -LogName "Microsoft-Windows-DriverFrameworks-UserMode/Operational" -MaxEvents 10 |
Format-Table TimeCreated, Id, LevelDisplayName, Message -Wrap
~~~

**Interpretation:** The log was enabled but empty. Enabling a log does not recreate historical events. This particular log is not a complete record of every possible USB mass-storage activity.

### Step 4 — inspect USB storage registry records

~~~powershell
Get-ItemProperty "HKLM:\SYSTEM\CurrentControlSet\Enum\USBSTOR\*" -ErrorAction SilentlyContinue |
Select-Object FriendlyName, PSChildName
~~~

Observed result: No matching output was returned by this query.

**Interpretation:** No matching values were returned at this path by this query. This alone does not prove that no USB storage device had ever been connected.

### Step 5 — enumerate USB registry identifiers

~~~powershell
Get-ChildItem "HKLM:\SYSTEM\CurrentControlSet\Enum\USB" |
Select-Object -ExpandProperty PSChildName
~~~

Observed identifiers included ROOT_HUB30, VID_001F&PID_0B21, VID_13D3&PID_3571, VID_2B7E&PID_B888 and VID_31B2&PID_1132.

- ROOT_HUB30 refers to a USB 3.0 root hub.
- VID is a Vendor ID.
- PID is a Product ID.
- MI_00 and MI_03 identify interfaces on a composite device.

These identifiers are device-enumeration information, not proof of malicious activity.

### Step 6 — inspect two device identifiers

~~~powershell
Get-PnpDevice |
Where-Object {
    $_.InstanceId -like "*VID_001F&PID_0B21*" -or
    $_.InstanceId -like "*VID_31B2&PID_1132*"
} |
Format-List Status, Class, FriendlyName, InstanceId
~~~

Windows returned descriptions including AB13X USB Audio, Audio hs 2.0 headset, USB Input Device, HID-compliant consumer control device and USB Composite Device.

The records represented two USB composite audio/headset devices with multiple interfaces. Some entries had Unknown status.

**Interpretation:** Because this query did not use PresentOnly, it could include devices Windows remembers but does not currently report as present. Unknown does not mean malicious, broken or currently connected. Friendly names and classes are Windows' recorded descriptions; they do not independently establish full device provenance.

### Practical findings

1. PowerShell can enumerate devices Windows currently reports as present.
2. A disk-device query may return the internal drive as well as removable storage.
3. Composite USB devices can expose multiple interfaces.
4. Windows maintains USB device-enumeration information in the registry.
5. Event Viewer can provide useful evidence when relevant events have been recorded.
6. An enabled but empty event log does not prove that no activity occurred.
7. Device identifiers and Unknown status do not establish malicious behaviour or data copying.

### Lab limitations

- No external USB storage device was available for a controlled connection test.
- No malicious USB device or payload was used.
- No USB insertion event was generated or observed during this exercise.
- The registry review did not establish who connected a device, exactly when it was connected, or whether files were copied.
- This was a basic device-inventory and registry review, not a complete USB forensic investigation.

## 7. Physical-attack scenario assessment

Five scenarios were discussed and reviewed. This was a coaching exercise, not a certification exam.

| Scenario | Main concept | Key investigation or defence |
|---|---|---|
| Unauthorised person follows an employee into a restricted area | Tailgating | Correlate CCTV, access logs and door sensors |
| Sensitive information observed on a screen | Shoulder surfing | Review authentication/session activity if exposure is suspected; use privacy controls |
| Discarded company information is collected | Dumpster diving | Secure disposal and correlate later phishing or reconnaissance evidence |
| Company laptop is stolen while logged in | Device theft | Contain, revoke sessions, assess MDM/EDR and preserve evidence |
| Employee connects a found USB device | USB baiting | Report it; investigate endpoint/device telemetry; do not connect unknown media |

**Assessment takeaway:** Strong investigation answers identify the attack, explain the risk, name relevant controls and evidence, and avoid treating an indicator as proof.

## 8. Knowledge-check revision

| Topic | Correct concept |
|---|---|
| Unauthorised person follows an employee into a restricted area | Tailgating |
| Observing an ATM PIN or password | Shoulder surfing |
| Searching discarded company documents | Dumpster diving |
| Secretly tampering with an unattended laptop | Evil Maid attack |
| Leaving USB devices to tempt people to connect them | USB baiting |
| USB device impersonates a keyboard | BadUSB |
| CCTV and motion alerts | Detective control |
| Biometric door lock denying unauthorised entry | Preventive control |
| Replacing damaged equipment | Corrective control |
| Restoring systems from backups | Recovery control |
| Previously enumerated device with Unknown status and no supporting event records | Insufficient evidence to establish malicious activity or data copying |

**Evidence-based investigation principle:** Evidence tells us what we can establish, not what we assume. A SOC Analyst should distinguish observed facts, potential indicators, unverified assumptions and confirmed findings supported by corroborated evidence.

## 9. Interview preparation

### Q1. What is physical security?
Physical security protects people, facilities, devices and infrastructure from unauthorised physical access, damage and theft.

### Q2. What is tailgating?
Tailgating occurs when an unauthorised person follows an authorised person into a restricted area without the authorised person's knowledge.

### Q3. What is shoulder surfing?
Shoulder surfing is observing someone's screen, keyboard or activity to obtain sensitive information such as passwords or PINs.

### Q4. What is dumpster diving?
Dumpster diving is searching discarded materials to obtain confidential or useful information that could support further attacks.

### Q5. Why is full-disk encryption important?
Full-disk encryption protects data at rest by making stored information unreadable without the required authentication or decryption key. It does not automatically protect an already-unlocked session.

### Q6. What is an Evil Maid attack?
It is a physical attack involving secret tampering with an unattended device, potentially compromising its startup process or security mechanisms.

### Q7. What is USB baiting?
USB baiting is a social-engineering technique where an attacker leaves USB devices in accessible locations to encourage people to connect them.

### Q8. What is BadUSB?
BadUSB refers to malicious USB device behaviour, such as impersonating a keyboard to send unauthorised input.

### Q9. How would a SOC Analyst investigate a suspicious USB device?
I would review available USB device records, relevant Windows event logs, EDR telemetry, process execution and file activity. I would correlate timestamps, user and endpoint context, and any suspicious network activity before deciding whether the device was malicious. I would preserve evidence and follow the incident-response procedure.

### Q10. What is the difference between preventive and detective controls?
Preventive controls attempt to stop incidents before they occur. Detective controls identify suspicious activity or incidents so they can be investigated.

### Q11. Does an Unknown USB device status mean the device is malicious?
No. Windows may retain a record of a device that is not currently present or whose status is not currently resolved. The status alone does not prove malicious activity. Additional evidence is required.

## 10. Completion summary and next steps

### Completed
- Physical security fundamentals.
- Preventive, detective, corrective and recovery controls.
- Tailgating and piggybacking.
- Shoulder surfing.
- Dumpster diving.
- Device theft and physical tampering.
- Evil Maid attacks.
- Malicious USB attacks and USB baiting.
- Red Team, Blue Team and Purple Team perspectives.
- Five physical-attack scenario discussions.
- Windows USB device enumeration and registry review.
- Interview preparation.

### Pending — wireless attacks

Planned topics: wireless network architecture and terminology; rogue access points and Evil Twin attacks; Man-in-the-Middle attacks; packet sniffing and Wireshark; wireless security protocols; Denial of Service and wireless availability; wireless monitoring and defensive investigation.

No wireless practical is claimed as completed yet.

## Final reflection

This section helped me understand that cybersecurity does not begin and end with software. Physical access, human behaviour, device security and endpoint monitoring are connected.

Finding an unfamiliar device or registry record is not enough to declare a compromise. An analyst must collect, correlate and interpret evidence before reaching a conclusion.

**Learn → Understand → Practice → Document → Share.**

*The Blue Notebook — Ethical Hacking & Cybersecurity*
