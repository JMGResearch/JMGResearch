<p align="center"><a href="https://github.com/JMGResearch?tab=repositories"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner-light.svg" width="824" alt="JMGResearch"></picture></a></p>

Security research and tooling: breach triage, mobile forensics, firewall forensics, and drive sanitization and deployment. Every toolkit is free, works on its own, and has its own instructions and tests.

## What is in front of you?

<!-- cards -->

<p align="center"><a href="https://github.com/JMGResearch/thor-triage"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-thor-triage-dark.svg"><img src="assets/card-thor-triage-light.svg" width="412" alt="A PC: thor-triage 2.4.1 (Linux, Windows). Looks for signs of a break-in on Windows and Linux PCs."></picture></a><!--
--><a href="https://github.com/JMGResearch/mobile-forensics"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-mobile-forensics-dark.svg"><img src="assets/card-mobile-forensics-light.svg" width="412" alt="A phone: mobile-forensics 2.0.1 (Linux). Collects evidence from Android phones and iPhones and ranks what looks like spyware."></picture></a><!--
--><a href="https://github.com/JMGResearch/sophos-xgs-forensics"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-sophos-xgs-forensics-dark.svg"><img src="assets/card-sophos-xgs-forensics-light.svg" width="412" alt="A Sophos firewall: sophos-xgs-forensics 1.2.4 (Linux). Collects evidence from XGS firewalls and ranks what looks like a backdoor or a rootkit."></picture></a><!--
--><a href="https://github.com/JMGResearch/Wipedeploy"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-wipedeploy-dark.svg"><img src="assets/card-wipedeploy-light.svg" width="412" alt="A drive: WipeDeploy 2.1.1 (starts from a USB stick). Images, scans and wipes drives to NIST 800-88 with a certificate, then installs Windows."></picture></a></p>

<!-- /cards -->

> [!IMPORTANT]
> Use the toolkits only on devices you own or are explicitly authorized to examine.

## Start

<details>
<summary><b>Check a PC</b> with thor-triage</summary>

<br>

**Linux.** Install it once. From then on, one command checks the PC and opens the report:

```bash
sudo git clone https://github.com/JMGResearch/thor-triage /opt/thor-triage
sudo ln -s /opt/thor-triage/thor-triage.sh /usr/local/bin/thor-triage
thor-triage
```

**Windows.** [Download the ZIP](https://github.com/JMGResearch/thor-triage/archive/refs/heads/main.zip) and unpack it. Open PowerShell as administrator, go to the unpacked folder with `cd`, then:

```powershell
powershell -ExecutionPolicy Bypass -File .\Invoke-ThorTriage.ps1
```

This is what you get, here with made-up data:

<a href="https://github.com/JMGResearch/thor-triage#read-the-report"><img src="https://raw.githubusercontent.com/JMGResearch/thor-triage/main/docs/report.png" width="640" alt="Example report with made-up data: findings ranked High, Medium and Low, each with its place, the reason and its MITRE ATT&amp;CK number"></a>

[All instructions](https://github.com/JMGResearch/thor-triage#readme)

</details>

<details>
<summary><b>Check a phone</b> with mobile-forensics</summary>

<br>

You need a Linux PC and a USB cable. The scripts offer to install what is missing.

```bash
git clone https://github.com/JMGResearch/mobile-forensics
cd mobile-forensics
```

**Android.** Switch on USB debugging on the phone, then:

```bash
./android_forensic.sh -c CASE1 -e "Your name"
```

**iPhone.** Unlock it and trust the computer, then:

```bash
./ios_forensic.sh -c CASE1 -e "Your name"
```

[All instructions](https://github.com/JMGResearch/mobile-forensics#readme)

</details>

<details>
<summary><b>Check a Sophos firewall</b> with sophos-xgs-forensics</summary>

<br>

You need a Linux PC. Leave the firewall switched on: turning it off destroys evidence.

**Over the network.** Put the firewall's address in place of `192.0.2.1`:

```bash
git clone https://github.com/JMGResearch/sophos-xgs-forensics
cd sophos-xgs-forensics
./xgs_forensic.sh --host 192.0.2.1 -c CASE1 -e "Your name"
```

**Over a console cable.** You type the password, the script does the rest and logs out at the end. Expect 30 to 45 minutes:

```bash
sudo ./xgs_forensic.sh --console /dev/ttyUSB0 -c CASE1 -e "Your name"
```

**From a copy of its disks.** Make the boot stick, start the firewall from it, then plug the stick into the PC:

```bash
sudo ./xgs_forensic.sh --usb -c CASE1_disk -e "Your name"
```

[All instructions](https://github.com/JMGResearch/sophos-xgs-forensics#readme), also for [making the boot stick](https://github.com/JMGResearch/sophos-xgs-forensics#boot-stick)

</details>

<details>
<summary><b>Wipe a drive</b> with WipeDeploy</summary>

<br>

You need a 64-bit PC with Debian, Ubuntu or Kali to make the stick. The last command asks which USB stick to use, and erases it:

```bash
git clone https://github.com/JMGResearch/wipedeploy
cd wipedeploy
sudo bash build_iso.sh
sudo bash build_usb.sh
```

Then start the PC with the drive from the stick. The practice mode in the start menu shows everything and erases nothing.

<a href="https://github.com/JMGResearch/wipedeploy#readme"><img src="https://raw.githubusercontent.com/JMGResearch/Wipedeploy/main/docs/main_menu.png" width="400" alt="Main menu of WipeDeploy: forensic tools, wipe and deploy, reports"></a>

[All instructions](https://github.com/JMGResearch/wipedeploy#readme)

</details>

## Status

<!-- status -->

| Toolkit | Tests&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Version | Last change |
|:--|:--|:--|:--|
| [thor-triage](https://github.com/JMGResearch/thor-triage) | [![Tests of thor-triage](https://github.com/JMGResearch/thor-triage/actions/workflows/thor-triage.yml/badge.svg?branch=main)](https://github.com/JMGResearch/thor-triage/actions/workflows/thor-triage.yml) | 2.4.1 | 2027-01-01 |
| [mobile-forensics](https://github.com/JMGResearch/mobile-forensics) | [![Tests of mobile-forensics](https://github.com/JMGResearch/mobile-forensics/actions/workflows/mobile-forensics.yml/badge.svg?branch=main)](https://github.com/JMGResearch/mobile-forensics/actions/workflows/mobile-forensics.yml) | 2.0.1 | 2027-01-01 |
| [sophos-xgs-forensics](https://github.com/JMGResearch/sophos-xgs-forensics) | [![Tests of sophos-xgs-forensics](https://github.com/JMGResearch/sophos-xgs-forensics/actions/workflows/xgs-forensics.yml/badge.svg?branch=main)](https://github.com/JMGResearch/sophos-xgs-forensics/actions/workflows/xgs-forensics.yml) | 1.2.4 | 2027-01-01 |
| [WipeDeploy](https://github.com/JMGResearch/Wipedeploy) | [![Tests of WipeDeploy](https://github.com/JMGResearch/Wipedeploy/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/JMGResearch/Wipedeploy/actions/workflows/tests.yml) | 2.1.1 | 2027-01-01 |

<!-- /status -->

<!-- numbers -->

<p align="center"><a href="https://github.com/JMGResearch/JMGResearch/blob/main/homepage/build.py"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/numbers-dark.svg"><img src="assets/numbers-light.svg" width="412" alt="Counted in the code: 548 automatic tests, 48 YARA rules, 14,973 indicators of compromise."></picture></a><!--
--><a href="https://github.com/JMGResearch?tab=repositories"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/languages-dark.svg"><img src="assets/languages-light.svg" width="412" alt="Written in Python 65%, Shell 23%, PowerShell 11%, YARA 1%."></picture></a></p>

<!-- /numbers -->

## What is new

<!-- news -->

- 2027-01-01 **[XGS toolkit 1.2.4](https://github.com/JMGResearch/sophos-xgs-forensics/commit/39f1a30cbdd4f8b453a7f729bc0ebc591b61cb41)**: verify does not follow symbolic links
- 2027-01-01 **[Thor Triage 2.4.1](https://github.com/JMGResearch/thor-triage/commit/36d91b3b9891ab24f8b3aa61d4d5c253c1c855e1)**: the report says if the toolkit is an earlier version
- 2027-01-01 **[Mobile forensics 2.0.1](https://github.com/JMGResearch/mobile-forensics/commit/299d75605500769bece0d4342b562bdf32a434ec)**: verify does not follow symbolic links
- 2027-01-01 **[WipeDeploy 2.1.1](https://github.com/JMGResearch/Wipedeploy/commit/24746f9e62227d57278b6b97feab6bf867b7a37cd0c2e375db33840cf3716e1a)**: Stop works before the erase, and drives are no longer mixed up
- 2027-01-01 **[XGS toolkit 1.2.3](https://github.com/JMGResearch/sophos-xgs-forensics/commit/41e378c31ddd9348b7f3c4deaa52d445346dde0c)**: goes on after the console cable lost contact
- 2026-12-31 **[Thor Triage 2.4.0](https://github.com/JMGResearch/thor-triage/commit/4450f273cba1dfab2e706c2e2cb6bd9d43d5f27d)**: nothing is taken on trust

<!-- /news -->

## Good to know

- Nothing found does not mean clean. It only means that the checks that ran found nothing.
- The toolkits for PCs, phones and firewalls look and report. They do not remove anything.
- WipeDeploy write-protects a drive as soon as you select it. Only typing `WIPE` or `INSTALL` lifts that.
- Found a mistake or a false alarm? Open an issue: [thor-triage](https://github.com/JMGResearch/thor-triage/issues), [mobile-forensics](https://github.com/JMGResearch/mobile-forensics/issues), [sophos-xgs-forensics](https://github.com/JMGResearch/sophos-xgs-forensics/issues), [WipeDeploy](https://github.com/JMGResearch/wipedeploy/issues).

## Disclaimer

<details>
<summary>Authorized and defensive use only, check indicators yourself, no warranty</summary>

<br>

**Authorized & Defensive Use Only**
The scripts, Indicators of Compromise (IOCs), threat models, and research materials in this repository are provided strictly for **educational, research, defensive security, and authorized incident response/testing purposes**. Do not run these scripts or apply these materials against any system, network, or data without explicit prior authorization from the owner.

**IOCs & Threat Intelligence Accuracy**
IOCs (such as IP addresses, domains, URLs, and file hashes) and threat intelligence are provided for informational and defensive tracking purposes only. Because threat infrastructure changes rapidly, legitimate services may be compromised or reassigned over time. **Always verify and validate IOCs in your own environment** before using them for automated blocking, alerting, or incident response to avoid false positives or service disruptions.

**No Warranty & Limitation of Liability**
All content and code are provided **"as-is"** without any express or implied warranties. The author makes no guarantees regarding the accuracy, completeness, or safety of the materials and assumes no liability for any damages, service outages, data loss, false positives, or unlawful actions resulting from the use or misuse of this repository. You are solely responsible for complying with all applicable local, state, federal, and international laws.

</details>

## License

Original scripts and documentation in this repository are licensed under the [MIT License](LICENSE) — © 2026 JMGResearch.
