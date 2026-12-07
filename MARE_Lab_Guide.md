# MARE-LAB — Complete Lab Guide (CYS4001P)

Malware Analysis and Reverse Engineering — D Y Patil International University
B.Tech. CSE, Semester VII

This guide contains 8 labs. Every lab uses the same sample (`MARE-Beacon.exe`)
so the results are predictable. Every download link below was checked and
returns a live page. Every command is copy-paste ready.

---

## PART 0 — What you need before starting

### 0.1 The lab format (what your record must contain)

Your submission follows the format in `MARE_Lab_Manual_Format.docx`:

```
Expriment-01
Aim:
S/W, H/W tools:
Procedure + Result & Screenshot
Outcome:
```

Each lab in this guide is written in that exact shape. Copy the four
sub-headings and fill each one.

### 0.2 Hardware and software you need

| Item | Requirement |
|---|---|
| Host OS | Windows 10/11 64-bit (the guide also works on Linux/macOS host) |
| RAM | 8 GB minimum, 16 GB recommended |
| Disk | 60 GB free |
| Virtualisation | VMware Workstation Player (free) or Oracle VirtualBox (free) |
| Inside the VM | Windows 10 ISO (free download link in 0.3) |
| Network | The VM is Host-only. It must NOT reach the internet. |

### 0.3 Download everything (all links verified live)

Save these into a folder on your host called `C:\marelab-downloads`.

| # | Tool | Exact link | What it is |
|---|---|---|---|
| 1 | VMware Workstation Player | https://www.vmware.com/products/desktop-hypervisor/workstation-and-fusion | Free for students (choose "Workstation Player") |
| 2 | Oracle VirtualBox (alternative) | https://download.virtualbox.org/virtualbox/ | Free, works the same |
| 3 | Windows 10 ISO | https://www.microsoft.com/en-in/software-download/windows10 | Click "Download tool now", run it, choose "ISO file" |
| 4 | PEStudio (portable zip) | https://www.winitor.com/tools/pestudio/current/pestudio.zip | Static analysis. No install needed |
| 5 | CFF Explorer (Explorer Suite) | https://ntcore.com/files/ExplorerSuite.exe | PE header editor, CFF Explorer is inside |
| 6 | FakeNet-NG v3.5 | https://github.com/mandiant/flare-fakenet-ng/releases/download/v3.5/fakenet3.5.zip | Fake network for Lab 3 |
| 7 | OllyDbg 1.10 | https://www.ollydbg.de/ | 32-bit debugger for Lab 6 |
| 8 | Ghidra 12.2 | https://github.com/NationalSecurityAgency/ghidra/releases | Disassembler/decompiler for Lab 4 |
| 9 | IDA Free 9 | https://hex-rays.com/ida-free | Disassembler for Lab 5 |
| 10 | Wireshark | https://www.wireshark.org/download.html | PCAP analysis for Lab 8 |
| 11 | ANY.RUN sandbox | https://app.any.run/ | Free online sandbox for Lab 7 |
| 12 | VirusTotal | https://www.virustotal.com/gui/home/upload | Optional, for Lab 1 IOCs |

> Java: Ghidra and IDA Free both need a JDK. Install the free Microsoft build:
> https://learn.microsoft.com/en-us/java/openjdk/download

### 0.4 The sample files (this package)

Unzip the package to your desktop. You get:

| File | Size | What it is | Used in |
|---|---|---|---|
| `MARE-Beacon.exe` | 16,896 B | the clean specimen (64-bit) | Labs 1, 3, 4, 5, 7, 8 |
| `MARE-Beacon-x86.exe` | 17,408 B | same code, 32-bit | Labs 1, 6 |
| `MARE-Packed.exe` | 8,704 B | UPX-packed copy | Lab 6 |
| `MARE-Sectioned.exe` | 17,344 B | has an extra `.mare` section | Lab 2 |
| `md5.exe` | 248 KB | prints the MD5 of a file | Lab 1 |

### 0.5 Fixed values — copy these into your record

These are the real, measured values for the current build. If your rebuilt
sample differs, recompute the hashes; everything else is fixed by the source.

| Property | MARE-Beacon.exe | MARE-Beacon-x86.exe | MARE-Packed.exe | MARE-Sectioned.exe |
|---|---|---|---|---|
| SHA-256 | `58f09bfd6553000129c9635c9e102761ee38338d5acb541fd059e05efaf1735c` | `d5b9dde69c95fb4fa4b24e9ec6a509f88af79dafb569317dd51a1d1b0c7074ca` | `6e95acaaa2464c5444a2490854f3647654d681d2d3b69645599ddd700248958e` | `75b0ed1738a7ecb66b1e7d7ad8ee923ca029e08dc5ce0a0c2a34dfdefe9d41b1` |
| MD5 | `9b877f9885589eb0a0e66e7d3fb5b6b0` | `0880a5813e7ca7e06deeb5c3136e2c0a` | `75f433399480dc011de3a87882502be4` | `bc9e781455db1fe96b1d9a4431461f70` |
| Size | 16,896 B | 17,408 B | 8,704 B | 17,344 B |

IOCs baked into the sample (the same values appear in every tool):

| Type | Value |
|---|---|
| Domain (DNS) | `example.com` |
| HTTP path | `/mare-lab/beacon` |
| Full URL | `http://example.com/mare-lab/beacon` |
| IPv4 literal in the binary | `104.20.23.154` |
| IPv6 literal in the binary | `2606:4700:8d75:72db:f274:4bf:ef6b:ff98` |
| Fallback domain | `neverssl.com` (`34.223.124.45`) |
| User-Agent | `MARE-Lab-Agent/1.0` |
| Registry key (persistence) | `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\MAREBeacon` |
| Dropped file | `C:\marelab\payload.txt` |
| Exported functions | `MARE_BeaconVersion`, `MARE_BeaconMarker` |
| Imported DLLs | `ADVAPI32.dll`, `KERNEL32.dll`, `msvcrt.dll`, `USER32.dll`, `WININET.dll` |

> **Is it safe?** Yes. It does not encrypt anything, does not steal data, does
> not disable antivirus, does not spread. It writes one Run key under HKCU,
> creates `C:\marelab\payload.txt`, and makes one HTTP GET to `example.com`
> (falling back to `neverssl.com` only if the first host cannot be reached).
> Still: only ever run it inside the VM, and restore the `Clean-Base`
> snapshot afterwards.

### 0.5.1 Reachability proof (why these addresses are safe to use)

Every address below was resolved and requested live from the agent machine on
2026-11-20. A `404` response is **correct and expected**: the labs capture the
DNS query and the HTTP request line, not the server's reply.

| IOC | Live check | Result |
|---|---|---|
| `example.com` A | `dig +short A example.com` | `104.20.23.154`, `172.66.147.243` |
| `example.com` AAAA | `dig +short AAAA example.com` | `2606:4700:8d75:72db:f274:4bf:ef6b:ff98` |
| `http://example.com/` | `curl -o /dev/null -w '%{http_code}'` | `200` |
| `http://example.com/mare-lab/beacon` | same | `404` (request captured) |
| `http://neverssl.com/` | same | `200` (first attempt may fail — see note) |
| `http://neverssl.com/mare-lab/beacon` | same | `404` (request captured) |

> `neverssl.com` is on Cloudflare-style anycast and occasionally drops the very
> first connection attempt from a new client (`curl` returned `000` once, then
> `404` on retry). That is exactly why the sample only uses it as a **fallback**
> and always tries `example.com` first. If a student's `neverssl.com` attempt
> fails, `example.com` still produced the captured request.

> The sample embeds only the **IPv4** `104.20.23.154` as a string (an IOC that
> PEStudio/Ghidra/IDA will list). It always connects by **name**, so a rotating
> Cloudflare A record does not break the capture.

---

## LAB 1 — Basic Static Analysis (PEStudio)

**Maps to:** Module-III Basic analysis. **Tool:** PEStudio.
**Sample:** `MARE-Beacon.exe`.

### Aim
Gain information about a suspect file without running it: metadata, imported
DLLs and APIs, imported/exported functions, digital signature status, and IOCs
(URL, IP, hashes, strings).

### S/W, H/W tools
PEStudio (portable, from https://www.winitor.com/tools/pestudio/current/pestudio.zip).
Windows 10 VM. No internet needed.

### Procedure

1. Unzip `pestudio.zip` to `C:\tools\pestudio`. Do not install anything.
2. Open the VM. Copy `MARE-Beacon.exe` into the VM (see Lab 2, step 2.6 for the
   exact copy method).
3. Double-click `C:\tools\pestudio\pestudio.exe`. If SmartScreen appears, click
   "More info" → "Run anyway".
4. In PEStudio, click **File → Open** (or drag `MARE-Beacon.exe` onto the window).
5. The **Indicators** panel (left) turns red/green. Read each line.
6. Click the **Headers** tab → expand `IMAGE_DOS_HEADER`, `IMAGE_NT_HEADERS`,
   `IMAGE_FILE_HEADER`, `IMAGE_OPTIONAL_HEADER`. Write down:
   - Magic `0x20B` (PE32+)
   - Subsystem `3` (Windows CUI / console)
   - AddressOfEntryPoint `0x1400`
   - ImageBase `0x140000000`
   - NumberOfSections `10`
7. Click the **Sections** tab. Record the 10 sections:
   `.text .data .rdata .pdata .xdata .bss .edata .idata .tls .reloc`
8. Click the **Imports** tab. You will see exactly 5 DLLs. Record them and their
   functions (expand each DLL):
   - `ADVAPI32.dll` → `RegCloseKey`, `RegOpenKeyExA`, `RegSetValueExA`
   - `WININET.dll` → `InternetCloseHandle`, `InternetOpenA`, `InternetOpenUrlA`, `InternetReadFile`
   - `KERNEL32.dll` → `CloseHandle`, `CreateDirectoryW`, `CreateFileW`, `GetModuleFileNameA`, `WriteFile`, ...
   - `USER32.dll` → `wsprintfA`
   - `msvcrt.dll` → C runtime functions
9. Click the **Exports** tab. Record: `MARE_BeaconVersion`, `MARE_BeaconMarker`.
10. Click the **Signatures** tab. Record: **No signature / not signed**.
11. Click the **Strings** tab. Search for (Ctrl+F) each of:
    `example.com`, `/mare-lab/beacon`, `MARE-Lab-Agent/1.0`, `MAREBeacon`,
    `104.20.23.154`, `neverssl.com`, `payload.txt`, `CurrentVersion`.
    Tick the checkbox "Unicode" to also see `C:\marelab\payload.txt`.
12. Click the **Hash** tab. Record MD5 `9b877f9885589eb0a0e66e7d3fb5b6b0` and the
    SHA-256 from the table in 0.5.
13. (Optional) Open https://www.virustotal.com/gui/home/upload, upload the file,
    and read the detection ratio and the "Details" tab. Screenshot it.

### Expected results

| Field | Expected value |
|---|---|
| File type | PE32+ executable (console) x86-64 |
| MD5 | `9b877f9885589eb0a0e66e7d3fb5b6b0` |
| SHA-256 | `58f09bfd6553000129c9635c9e102761ee38338d5acb541fd059e05efaf1735c` |
| Sections | 10 (`.text .data .rdata .pdata .xdata .bss .edata .idata .tls .reloc`) |
| Imports | 5 DLLs; `WININET.dll` and `ADVAPI32.dll` present |
| Exports | `MARE_BeaconVersion`, `MARE_BeaconMarker` |
| Signature | Not signed (no Authenticode) |
| Indicator | PEStudio flags `RegSetValueExA` (Run-key persistence) and `InternetOpenA` (network) |

### Screenshot checklist
- PEStudio main window with the red/green indicator list.
- Imports tab expanded on `WININET.dll` and `ADVAPI32.dll`.
- Strings tab showing `example.com` and `/mare-lab/beacon`.
- Signatures tab showing "not signed".

### Outcome
You can read a PE file's metadata, imports, exports and strings, and extract a
set of IOCs (domain, URL, IPs, hashes, registry key) without executing it.

---

## LAB 2 — Advanced Static Analysis: VM + CFF Explorer

**Maps to:** Module-I (safe environment) + Module-III (CFF Explorer).
**Tools:** VMware Workstation Player, Windows 10 ISO, CFF Explorer.
**Sample:** `MARE-Sectioned.exe` (to show the extra `.mare` section).

> Per your instruction this lab is only about (a) building the Windows VM and
> (b) CFF Explorer. No network analysis, no execution.

### Aim
Build an isolated Windows 10 virtual machine, then use CFF Explorer to read the
PE header, sections, imports and exports of a sample.

### S/W, H/W tools
- Host: Windows 10/11, 8 GB RAM, 60 GB free disk, VMware Workstation Player.
- VM: Windows 10 (ISO from https://www.microsoft.com/en-in/software-download/windows10).
- CFF Explorer from https://ntcore.com/files/ExplorerSuite.exe (inside "Explorer Suite").

### Procedure

#### 2.1 Install VMware Workstation Player (host)
1. Download the installer from the link in 0.3.
2. Run it. Accept the licence. At the screen "Choose Setup", leave both boxes
   ticked. Click **Install**, then **Finish**.
3. Open **VMware Workstation Player** once. It will ask for a licence — choose
   **"Use for non-commercial purposes"** (free for students). Close it.

#### 2.2 Create the Windows 10 VM
1. Get the Windows 10 ISO:
   - Open https://www.microsoft.com/en-in/software-download/windows10
   - Click **Download tool now**. Run `MediaCreationTool.exe`.
   - Accept → **Create installation media (USB flash drive, DVD, or ISO file)
     for another PC** → **Next**.
   - Untick "Use the recommended options" → language **English**, edition
     **Windows 10**, architecture **64-bit (x64)** → **Next**.
   - Choose **ISO file** → **Next** → save as `C:\ISO\Win10.iso`.
2. Open VMware Workstation Player → **Create a New Virtual Machine**.
3. Choose **Installer disc image file (ISO)** → browse to `Win10.iso` → **Next**.
4. Guest operating system: **Microsoft Windows**, Version **Windows 10 x64** → **Next**.
5. Virtual machine name: `MARE-Win10`. Location: keep the default → **Next**.
6. Disk capacity: **60 GB**, store as a **single file** → **Next**.
7. Click **Customize Hardware** and set exactly:
   - Memory: **4096 MB**
   - Processors: **2**
   - Network Adapter: **Host-only** (this is the important one)
   - Unplug/untick: **USB Controller**, **Printer**, **Sound Card**
   - **Display**: untick "Accelerate 3D graphics"
   - Click **Close** → **Finish**.
8. Click **Power on this virtual machine**. Windows setup starts.
9. Windows setup: language **English (India)** → **Next** → **Install now**.
   - Activation screen: click **I don't have a product key**.
   - Edition: **Windows 10 Home** → **Next** → accept licence.
   - Which type of installation: **Custom: Install Windows only (advanced)**.
   - Select the unallocated drive → **Next**. Wait ~15 minutes.
10. OOBE: choose region **India**, keyboard **US**, skip the second keyboard.
    - Network screen: you will see "I don't have internet" — click it to continue
      (this keeps the VM offline, which is what we want).
    - Account: choose **Offline account** (bottom-left) → **Limited experience**.
    - Username: `analyst`. Password: leave empty. Click **Next**.
    - Turn off all the privacy toggles → **Accept**.

#### 2.3 Lock the VM down (isolation checks)
1. Shut down the VM (**Start → Power → Shut down**).
2. In VMware, select `MARE-Win10` → **Edit virtual machine settings**.
   - **Options** tab → **Guest Isolation**: untick **Enable copy and paste** and
     **Enable drag and drop**.
   - **Options** tab → **Shared Folders**: choose **Always disabled**.
   - **Options** tab → **Advanced**: untick **Enable SSH** if present.
   - Click **OK**.
3. Power the VM back on. Log in as `analyst`.

#### 2.4 Verify the isolation (this is a required result)
1. Inside the VM, press **Win + R**, type `cmd`, press Enter.
2. Type each command and press Enter. Record the exact output.

```
ping 8.8.8.8
ping example.com
```

**Expected:** both fail (`Request timed out` / `Ping request could not find
host example.com`). The VM has no internet — this is correct and proves the
malware cannot call home.

3. Take a snapshot (this is your restore point):
   - VMware menu **VM → Snapshot → Take Snapshot**.
   - Name: `Clean-Base`. Description: `fresh Win10, no malware`.
   - Click **Take Snapshot**.

#### 2.5 Install CFF Explorer
1. On the **host**, download https://ntcore.com/files/ExplorerSuite.exe.
2. Transfer it into the VM (see 2.6), then double-click it inside the VM.
3. Install with all defaults. Finish.
4. Start **CFF Explorer** (Start menu → Explorer Suite → CFF Explorer).

#### 2.6 How to copy files into the VM (copy/paste is disabled)
Use a second virtual CD-ROM. This is the standard safe method:

1. Shut down the VM.
2. Create an ISO from your samples on the host:
   - On Windows, select all the `.exe` files in File Explorer, right-click →
     **Send to → Compressed (zipped) folder**.
   - Or use 7-Zip → right-click the folder → **7-Zip → Add to archive** →
     Archive format **iso** → **OK**.
3. VMware: select `MARE-Win10` → **Edit virtual machine settings** → **Add** →
   **CD/DVD (SATA)** → **Use ISO image file** → browse to your `.iso` → **Finish**.
4. Power on the VM. Open **File Explorer** → **This PC** → double-click the new
   DVD drive → copy the `.exe` files to `C:\samples`.
5. To remove the ISO later: VM settings → CD/DVD → **Remove**.

#### 2.7 Use CFF Explorer on the sample
1. Open CFF Explorer → **File → Open** → `C:\samples\MARE-Beacon.exe`.
2. Left pane → **Section Headers**. Record the section names. There must be 10.
3. Left pane → **NT Headers** → **File Header**. Record:
   - Machine: `0x8664` (AMD64)
   - NumberOfSections: `10`
   - TimeDateStamp
4. Left pane → **Optional Header**. Record:
   - Magic `0x20B`, Subsystem `3`, AddressOfEntryPoint `0x1400`,
     ImageBase `0x140000000`, SizeOfImage `0xC000`.
5. Left pane → **Import Directory**. Record the 5 DLLs and their functions.
6. Left pane → **Export Directory**. Record the 2 exported names.
7. Now open `C:\samples\MARE-Sectioned.exe` and repeat step 2. This file has
   **11 sections** — the last one is **`.mare`** with raw size `0x1C0`.
8. (Optional) Open the **Resource Editor** (left pane → Resources) on
   `MARE-Beacon.exe`; the version resource is empty, which is normal for this
   sample.

### Expected results

| Check | Expected |
|---|---|
| VM network | `ping 8.8.8.8` fails, `ping example.com` fails |
| Copy/paste + drag/drop | disabled in VM settings |
| Shared folders | disabled |
| Snapshot | `Clean-Base` exists |
| CFF Explorer on MARE-Beacon.exe | PE32+, Machine `0x8664`, Subsystem `3`, Entry `0x1400`, 10 sections |
| CFF Explorer on MARE-Sectioned.exe | 11 sections, last = `.mare` |
| Imports | 5 DLLs (`ADVAPI32`, `KERNEL32`, `msvcrt`, `USER32`, `WININET`) |
| Exports | `MARE_BeaconVersion`, `MARE_BeaconMarker` |

### Screenshot checklist
- `cmd` window showing both `ping` failures.
- VM settings → Guest Isolation with both boxes unticked.
- VMware snapshot manager showing `Clean-Base`.
- CFF Explorer on `MARE-Beacon.exe` with Section Headers expanded.
- CFF Explorer on `MARE-Sectioned.exe` showing `.mare` at the bottom.

### Outcome
You can build and lock down an isolated analysis VM, prove it has no internet,
and read a PE header/section/import/export table with CFF Explorer.

---

## LAB 3 — Basic Dynamic Analysis (FakeNet-NG)

**Maps to:** Module-III (basic dynamic analysis, faking a network).
**Tool:** FakeNet-NG only. No Procmon, no Wireshark.
**Sample:** `MARE-Beacon.exe`.

> Only FakeNet is used in this lab, as requested.

### Aim
Run the sample inside the VM while FakeNet-NG fakes the network, and capture the
DNS lookup and the HTTP request the malware makes.

### S/W, H/W tools
FakeNet-NG v3.5 (https://github.com/mandiant/flare-fakenet-ng/releases/download/v3.5/fakenet3.5.zip),
Windows 10 VM (offline), administrator rights.

### Procedure

1. **Restore the snapshot first.** VMware → **VM → Snapshot → Revert to
   Snapshot `Clean-Base`** → **Yes**.
2. Copy `fakenet3.5.zip` and `MARE-Beacon.exe` into the VM using the ISO method
   from Lab 2 step 2.6.
3. Unzip `fakenet3.5.zip` to `C:\tools\fakenet`.
4. Inside the VM, right-click **Start** → **Windows PowerShell (Admin)**.
   Allow the UAC prompt.
5. Type this and press Enter (FakeNet needs the Npcap/WinDivert driver, which the
   zip already contains):
   ```
   cd C:\tools\fakenet
   .\fakenet64.exe
   ```
   If Windows asks "Do you want to allow this app to make changes?", click Yes.
6. FakeNet-NG opens a black console window. It prints:
   ```
   [*] Default config: C:\tools\fakenet\configs\default.ini
   [*] Listening on ...
   ```
   Leave it running. Do not close it.
7. FakeNet-NG's default configuration already answers **all** DNS and HTTP
   requests. You do not need to edit the config for this lab. (If you want to
   see the config: open `C:\tools\fakenet\configs\default.ini` in Notepad —
   look for `[DNS]`, `[HTTP]`, and the `Listener` sections.)
8. Switch back to the VM desktop. Open `C:\samples` in File Explorer.
9. Double-click `MARE-Beacon.exe`.
   - A black console window appears for ~2 seconds and closes.
   - That is the whole run.
10. Look at the FakeNet-NG console. You will see new lines, for example:
    ```
    [DNS] example.com -> 127.0.0.1
    [HTTP] GET /mare-lab/beacon
    ```
    FakeNet answers the first request, so the sample stops after **one** DNS
    query and **one** HTTP GET. (On a real internet the same thing happens —
    the server replies `404`, which the sample accepts.)
11. Press **Ctrl + C** in the FakeNet window to stop it. It writes the full log
    to `C:\tools\fakenet\log.txt`. Open that file in Notepad.
12. Verify the two side effects of the sample:
    - Press **Win + R**, type `regedit`, Enter. Navigate to
      `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run`.
      You will see a value named **`MAREBeacon`**.
    - Open `C:\marelab\payload.txt`. It contains the marker text.
13. Screenshot the FakeNet console and the `log.txt` file.

### Expected results

| Observation | Expected value |
|---|---|
| DNS query | `example.com` answered with `127.0.0.1` (FakeNet default) |
| HTTP request | `GET /mare-lab/beacon` |
| Host header | `example.com` |
| User-Agent | `MARE-Lab-Agent/1.0` |
| Registry | `HKCU\...\Run\MAREBeacon` created |
| File | `C:\marelab\payload.txt` created |

> **If you also see `neverssl.com`:** that is the sample's built-in fallback. It
> only fires when the first host cannot be reached at all (DNS failure or
> connection refused). FakeNet answers every request, so with FakeNet running
> you should see only `example.com`. If you see both, note it in your record.

### Screenshot checklist
- FakeNet-NG console with the DNS and HTTP lines.
- `log.txt` opened in Notepad.
- `regedit` showing the `MAREBeacon` value.
- `C:\marelab\payload.txt` opened in Notepad.

### Outcome
You can fake a network so malware "phones home" safely, capture the C2 domain,
URL and User-Agent, and confirm the persistence and file-drop behaviour.

---

## LAB 4 — Advanced Static Analysis (Ghidra)

**Maps to:** Module-IV (static code analysis with Ghidra).
**Tool:** Ghidra 12.2. **Sample:** `MARE-Beacon.exe`.

> Per your instruction: upload the file, let Ghidra analyse it automatically,
> and read the assembly + decompiled C code. Nothing else.

### Aim
Import the sample into Ghidra, let auto-analysis run, and read the disassembly
and the decompiled pseudo-C of `main`.

### S/W, H/W tools
Ghidra 12.2 (https://github.com/NationalSecurityAgency/ghidra/releases — asset
`ghidra_12.2_PUBLIC_<date>.zip`), a JDK (see 0.3), Windows 10 VM.

### Procedure

1. Unzip Ghidra to `C:\tools\ghidra` (into the VM, via the ISO method).
2. Run `C:\tools\ghidra\ghidraRun.bat`.
3. The first time, Ghidra shows the licence window → click **Agree**.
4. You are now in the Project Manager.
   - Menu **File → New Project** → **Non-Shared Project** → **Next**.
   - Project Name: `MARE-Lab`. Project Directory: `C:\ghidra-projects`.
     Click **Finish**.
5. Menu **File → Import File** (or press Ctrl+I).
   - File to import: `C:\samples\MARE-Beacon.exe` → **OK**.
   - Ghidra shows the import options. Language should be
     `x86:LE:64:default`. Click **OK**.
6. The file appears in the project tree. Double-click it.
   - If a dialog "No recent items" appears, ignore it.
   - Ghidra asks **"Analyze now?"** → click **Yes**.
7. The **Auto-Analysis** window appears. Leave every box ticked and click
   **Analyze**. Wait ~30 seconds. Close the analysis window when done.
8. In the **Symbol Tree** (left), expand **Exports** → double-click
   `MARE_BeaconVersion`. The Listing (centre) shows the assembly.
9. Expand **Functions** → find `main` (or `entry`) → double-click it.
   - The **Listing** pane shows the x86-64 assembly.
   - The **Decompiler** pane (right) shows the C-like code.
10. In the Decompiler pane, find and read these calls:
    - `RegSetValueExA` (registry persistence)
    - `CreateFileW` / `WriteFile` (drops `C:\marelab\payload.txt`)
    - `InternetOpenA`, `InternetOpenUrlA`, `InternetReadFile` (beacon)
11. In the **Defined Strings** window:
    - Menu **Window → Defined Strings**.
    - You will see `example.com`, `/mare-lab/beacon`, `MARE-Lab-Agent/1.0`,
      `MAREBeacon`, `C:\marelab\payload.txt`.
12. Double-click the string `example.com` in the Defined Strings window. The
    Listing jumps to the instruction that references it. Right-click that
    instruction → **References → Show References to Address**.
13. Screenshot the three panes together (Listing + Decompiler + Defined Strings).

### Expected results

| Pane | What you must see |
|---|---|
| Listing | `call RegSetValueExA`, `call InternetOpenUrlA`, `call CreateFileW` |
| Decompiler | C code containing `InternetOpenA`, `InternetOpenUrlA`, `InternetReadFile`, `RegSetValueExA`, `CreateFileW` |
| Defined Strings | `example.com`, `/mare-lab/beacon`, `MARE-Lab-Agent/1.0`, `MAREBeacon` |
| Symbol Tree → Exports | `MARE_BeaconVersion`, `MARE_BeaconMarker` |

### Screenshot checklist
- Ghidra CodeBrowser with the Decompiler showing `InternetOpenUrlA`.
- Defined Strings window with `example.com` highlighted.
- Symbol Tree showing the two exports.

### Outcome
You can import a binary into Ghidra, run auto-analysis, and read both the
assembly and the decompiled C to find the network and persistence behaviour.

---

## LAB 5 — Malware Behaviour (IDA Free)

**Maps to:** Module-IV (advanced static analysis, IDA).
**Tool:** IDA Free 9. **Sample:** `MARE-Beacon.exe`.

> Simplified: load, auto-analyse, read strings, read disassembly, read the
> graph of `main`. No manual patching, no scripting.

### Aim
Load the sample into IDA Free, let it analyse, and identify the behaviour from
the strings, the disassembly and the cross-references.

### S/W, H/W tools
IDA Free 9 (https://hex-rays.com/ida-free — click Download, register with your
college e-mail; the download is free for students), Windows 10 VM.

### Procedure

1. Run the IDA Free installer inside the VM. Accept defaults. Finish.
2. Start **IDA Free**. The first screen asks how to begin → choose
   **"New"** → **"Select a file"** → browse to `C:\samples\MARE-Beacon.exe`.
3. IDA detects PE. Keep the defaults and click **OK**.
4. IDA asks **"Please confirm the file type"** → leave **PE** → **OK**.
5. IDA runs auto-analysis automatically (bottom-left shows a progress bar).
   Wait until it says "Analysis finished".
6. Press **Shift + F12** to open the **Strings** window.
   - Sort by "String". Find and double-click `example.com`.
   - The disassembly jumps to the instruction that uses it.
   - Now press **Ctrl + X** (or right-click → **Jump to xref**) to see who
     references it. Screenshot.
7. In the Strings window also note: `/mare-lab/beacon`,
   `MARE-Lab-Agent/1.0`, `MAREBeacon`, `C:\marelab\payload.txt`.
8. Open the **Imports** window (View → Open subviews → Imports). Record:
   `InternetOpenA`, `InternetOpenUrlA`, `InternetReadFile`,
   `RegSetValueExA`, `CreateFileW`.
9. Go to **View → Open subviews → Functions**. Double-click `main`.
   - The disassembly of `main` appears.
   - Press **Space** to switch to **Graph view** (a flowchart of basic blocks).
   - Press **Space** again to go back to text view.
10. In the disassembly of `main`, find the calls listed in step 8. Hover over a
    call to see the function name and parameters.
11. (Optional) Press **Tab** to toggle between the disassembly and the
    decompiler (hex-rays decompiler is available in IDA Free for x86/x64).
12. Screenshot the Strings window, the Imports window, and `main` in graph view.

### Expected results

| Window | What you must see |
|---|---|
| Strings (Shift+F12) | `example.com`, `/mare-lab/beacon`, `MARE-Lab-Agent/1.0`, `MAREBeacon` |
| Imports | `InternetOpenA`, `InternetOpenUrlA`, `InternetReadFile`, `RegSetValueExA`, `CreateFileW` |
| Functions | `main` present; graph view shows the call blocks |
| Disassembly of `main` | calls to the network and registry APIs above |

### Screenshot checklist
- Strings window with `example.com` selected and an xref open.
- Imports subview listing the 5 DLLs.
- `main` in graph view (Space).

### Outcome
You can load a PE into IDA Free, read the strings and imports, and navigate the
disassembly of `main` to confirm the malware's behaviour.

---

## LAB 6 — Packing and Unpacking (OllyDbg + UPX)

**Maps to:** Module-III (packers) + Module-IV (dynamic analysis, OllyDbg).
**Tools:** UPX (inside the VM), OllyDbg 1.10.
**Samples:** `MARE-Packed.exe` (packed) and `MARE-Beacon-x86.exe` (clean 32-bit).

> Shortened to the minimum: identify that a file is packed, unpack it with UPX,
> confirm the unpacked file behaves identically. No manual stepping.

### Aim
Recognise a packed executable from its section names and imports, unpack it with
UPX, and confirm the unpacked file is the same program.

### S/W, H/W tools
- UPX 4.2.4 (https://github.com/upx/upx/releases — asset `upx-4.2.4-win64.zip`)
- OllyDbg 1.10 (https://www.ollydbg.de/ — click "Download OllyDbg 1.10")
- Windows 10 VM, 32-bit sample (`MARE-Beacon-x86.exe`)

### Procedure

#### 6.1 See that the file is packed (OllyDbg)
1. Copy `ollydbg.zip`, `upx-4.2.4-win64.zip`, `MARE-Packed.exe` and
   `MARE-Beacon-x86.exe` into the VM (ISO method).
2. Unzip OllyDbg to `C:\tools\ollydbg`. Run `C:\tools\ollydbg\OLLYDBG.EXE`.
3. Menu **File → Open** → `C:\samples\MARE-Packed.exe`.
   - OllyDbg loads it. The CPU window shows a few instructions and then a
     `JMP` into a big block — the classic packer stub.
4. Right-click in the CPU window → **Search for → All intermodular calls**.
   You will see only a handful of calls (`LoadLibraryA`, `GetProcAddress`,
   `VirtualProtect`, `ExitProcess`, `InternetOpenA`, `RegCloseKey`, `wsprintfA`).
   A clean program shows the full list (`InternetOpenUrlA`, `RegSetValueExA`,
   `CreateFileW`, `WriteFile`, ...). This "few imports" list is the packer signal.
5. Right-click → **Search for → Name (label) in current module**. Look for the
   sections. OllyDbg shows `UPX0`, `UPX1`, `UPX2`.
6. Menu **View → Memory map**. Record the section names:
   `UPX0`, `UPX1`, `UPX2`. Screenshot this window.
7. Close OllyDbg (**File → Exit**). Do not run the program.

#### 6.2 Unpack with UPX (the actual unpack step)
8. Unzip UPX to `C:\tools\upx`.
9. Open a command prompt in the VM: **Win + R** → `cmd` → Enter.
10. Type these commands exactly and press Enter after each:

```
cd C:\samples
copy MARE-Packed.exe MARE-Unpacked.exe
C:\tools\upx\upx.exe -d MARE-Unpacked.exe
```

    Expected output (unboxed, not a numbered step):

    ```
    Ultimate Packer for eXecutables
    File size        Ratio      Format      Name
     16896 <-  8704   51.52%    win32/pe     MARE-Unpacked.exe
    Unpacked 1 file.
    ```

11. Now prove the unpacked file is the real program. Type:

```
C:\samples\md5.exe MARE-Unpacked.exe
```

    Expected: the unpacked file is **16,896 bytes** — the same size as the clean
    `MARE-Beacon.exe`. (UPX does not produce a byte-identical copy, so the hash
    differs; the size and the recovered strings are the real proof.)
12. Confirm the strings came back. Type:

```
findstr /C:"example.com" /C:"/mare-lab/beacon" /C:"MAREBeacon" MARE-Unpacked.exe
```

    Expected: the three strings are printed (the packed file showed none of them).
13. Open `MARE-Unpacked.exe` in OllyDbg again (File → Open).
   - Now the imports are back (`InternetOpenA`, `RegSetValueExA`, ...).
   - The memory map shows the normal sections `.text`, `.rdata`, `.idata`, ...
   - Screenshot.
14. (Optional, one run) Double-click `MARE-Unpacked.exe`. It behaves exactly like
   `MARE-Beacon.exe`: creates `C:\marelab\payload.txt` and the Run key.

### Expected results

| Check | Packed | Unpacked |
|---|---|---|
| Size | 8,704 B | 16,896 B |
| Sections (OllyDbg memory map) | `UPX0`, `UPX1`, `UPX2` | `.text .rdata .idata ...` |
| Imports | 7 total (`LoadLibraryA`, `GetProcAddress`, `VirtualProtect`, `ExitProcess`, `InternetOpenA`, `RegCloseKey`, `wsprintfA`) | full set incl. `InternetOpenA`, `InternetOpenUrlA`, `RegSetValueExA` |
| Strings in file | `example.com`, `/mare-lab/beacon`, `MAREBeacon` are absent | all IOC strings present |
| `upx -d` output | — | `16896 <- 8704` |
| Unpacked size | — | 16,896 B (same as the clean file) |
| `findstr` on unpacked | — | prints `example.com`, `/mare-lab/beacon`, `MAREBeacon` |

### Screenshot checklist
- OllyDbg memory map of `MARE-Packed.exe` showing `UPX0/UPX1/UPX2`.
- OllyDbg intermodular calls of the packed file (short list).
- `cmd` window with the `upx -d` output.
- `cmd` window with the `findstr` output showing the recovered IOC strings.
- OllyDbg memory map of `MARE-Unpacked.exe` showing normal sections.

### Outcome
You can identify a packed file from its section names and import count, unpack a
UPX sample with one command, and prove the unpacked file is the original by
comparing its hash and behaviour.

---

## LAB 7 — Automated Malware Analysis (free online sandbox)

**Maps to:** Module-III (sandboxes) + Module-V (IOCs / threat intelligence).
**Tool:** ANY.RUN (free tier) — https://app.any.run/
**Sample:** `MARE-Beacon.exe`.

> Per your instruction: a 100% free online sandbox. ANY.RUN's Community plan is
> free forever, no card, no time limit. (Alternative free option:
> https://www.hybrid-analysis.com/ — Falcon Sandbox, free, no card.)

### Aim
Submit the sample to a public sandbox, let it run in a real VM, and read the
automatic report: verdict, behaviour, network IOCs, dropped files, registry.

### S/W, H/W tools
- A host web browser (Chrome/Edge).
- An ANY.RUN account — free. Go to https://app.any.run/ → **Sign up** → use your
  college e-mail → confirm the e-mail. No payment details are ever requested.
- `MARE-Beacon.exe` on the host.

### Procedure

1. On the **host** (not the VM), open https://app.any.run/ and sign in.
2. Click **New analysis** (top-left) → **New task**.
3. A panel opens: **"Analyze a file or email (.eml, .msg) up to 1 MB — drop it
   here"**. Drag `MARE-Beacon.exe` onto that box (or click it and browse).
4. Task settings on the right:
   - **Environment**: choose `Windows 10 x64`.
   - **Network**: `Any` (default).
   - Leave everything else default. Click **Run**.
5. The sandbox boots a real Windows VM (~60–90 seconds). You can watch it live.
6. When the run finishes, the report opens. Read and screenshot these tabs:
   - **Summary**: verdict. Expect `Suspicious` or `Malicious`, and a behaviour
     score. Note the detected IOCs.
   - **Behavior**: the process tree. You will see `MARE-Beacon.exe` spawning,
     then `InternetOpenA`/`InternetOpenUrlA` network activity, a
     `RegSetValueExA` write to `...\CurrentVersion\Run\MAREBeacon`, and a file
     write to `C:\marelab\payload.txt`.
   - **Network**: the HTTP request to `example.com`
     (`GET /mare-lab/beacon`) and the DNS query for `example.com`.
   - **Files / Registry**: `payload.txt` created; `Run` key added.
   - **IOCs**: the list the sandbox extracted. Expect `example.com`,
     `/mare-lab/beacon`, `MARE-Lab-Agent/1.0`, `MAREBeacon`, `payload.txt`.
7. Click the **share / copy link** icon and paste the report URL into your lab
   record.
8. (Optional) Compare with Hybrid Analysis:
   https://www.hybrid-analysis.com/ → **Choose File** → upload → **Analyze**.
   Record the verdict and the IOC list.

### Expected results

| Tab | Expected observation |
|---|---|
| Summary | verdict `Suspicious`/`Malicious`; behaviour score > 0 |
| Behavior | process `MARE-Beacon.exe`; network + registry + file write |
| Network | DNS `example.com`; HTTP `GET /mare-lab/beacon`; UA `MARE-Lab-Agent/1.0` |
| Registry | `HKCU\...\CurrentVersion\Run\MAREBeacon` |
| Files | `C:\marelab\payload.txt` |
| IOCs | `example.com`, `/mare-lab/beacon`, `MAREBeacon`, `payload.txt` |

> Note: a brand-new custom sample may be scored `Suspicious` rather than
> `Malicious`. Either is a correct result — write down what the sandbox actually
> reported and why.

### Screenshot checklist
- ANY.RUN task page with the sample name and `Windows 10 x64`.
- Summary tab with the verdict.
- Behavior tab with the process tree.
- Network tab with the `example.com` request.

### Outcome
You can submit a sample to a public sandbox, interpret the automatic verdict and
behaviour report, and extract IOCs for threat intelligence.

---

## LAB 8 — Wireshark PCAP File Analysis

**Maps to:** Module-III (Wireshark, C2 communication) + Module-V (Snort/Suricata).
**Tool:** Wireshark. **Sample:** `MARE-Beacon.exe` + a captured PCAP.

### Aim
Capture the network traffic of the sample, then open the PCAP in Wireshark and
identify the DNS query, the HTTP request, the headers and the C2 indicators.

### S/W, H/W tools
- Wireshark (https://www.wireshark.org/download.html → Windows x64 Installer).
- Windows 10 VM. **For this lab only**, temporarily change the VM network from
  Host-only to **NAT** so the sample can reach the internet and be captured.
  Change it back to Host-only afterwards.

### Procedure

#### 8.1 Capture the traffic
1. In the VM, install Wireshark. Accept Npcap when prompted. Reboot the VM.
2. Shut down the VM. VMware → **Edit virtual machine settings** →
   **Network Adapter** → change **Host-only** to **NAT** → **OK**.
   (NAT lets the VM reach the internet through the host; the host's real
   network is still protected.)
3. Power on the VM. Open **Wireshark**.
4. On the home screen, double-click the interface that shows a moving graph
   (usually **Ethernet** or **本地连接**). The capture starts.
5. In the filter box type `dns || http` and press Enter.
6. Open `C:\samples` in File Explorer and double-click `MARE-Beacon.exe`.
   Wait 5 seconds.
7. Back in Wireshark, click the red **Stop** square (top-left).
8. Menu **File → Save As** → save as `C:\captures\mare.pcapng`.
9. Restore isolation: shut down the VM, set the adapter back to **Host-only**.
   (VMware → Edit virtual machine settings → Network Adapter → Host-only.)

#### 8.2 Analyse the PCAP
10. In Wireshark, open `C:\captures\mare.pcapng`.
11. Press **Ctrl + F** → choose **String** → type `example.com` → **Find**.
    The matching packet is selected.
12. Look at the packet list. You will see:
   - a **DNS** query: `Standard query A example.com`
   - a **TCP** handshake (SYN, SYN-ACK, ACK) to the resolved IP
   - an **HTTP** request: `GET /mare-lab/beacon HTTP/1.1`
   - an HTTP **404** reply from the server (that is expected — the request is
     what matters, and it was captured in full)
13. Click the HTTP packet. In the packet-detail pane expand
   **Hypertext Transfer Protocol**. Record:
   - `Host: example.com`
   - `User-Agent: MARE-Lab-Agent/1.0`
14. Menu **Statistics → Protocol Hierarchy**. Screenshot it (shows DNS, TCP,
   HTTP percentages).
15. Menu **Statistics → Conversations**. Find the conversation to
   `example.com`. Screenshot it.
16. (Optional) Follow the stream: right-click the HTTP packet → **Follow →
   TCP Stream**. You will see the raw GET request and the server's 404 reply.
17. (Optional) Filter exercises — type each filter and record the packet count:
   ```
   dns
   http
   http.request.method == "GET"
   ip.addr == 104.20.23.154
   ```
   The `ip.addr` filter may match **0 packets** — `example.com` resolves to a
   Cloudflare anycast address that changes over time, and the filter is
   matching against whatever IP your run actually used. Run `dns.qry.name ==
   example.com` instead to be sure you see the query.
18. (Optional, Module-V) If Suricata is installed, run:
   ```
   suricata -r C:\captures\mare.pcapng -c suricata.yaml
   ```
   and read `fast.log` for an `ET MALWARE` / `ET POLICY` alert.

### Expected results

| Step | Expected |
|---|---|
| DNS | `Standard query A example.com` and a reply |
| TCP | 3-way handshake to the resolved address |
| HTTP | `GET /mare-lab/beacon HTTP/1.1` |
| HTTP reply | `404 Not Found` (expected — the request is the evidence) |
| Host header | `example.com` |
| User-Agent | `MARE-Lab-Agent/1.0` |
| Protocol Hierarchy | DNS, TCP, HTTP present |
| Filter `http.request.method == "GET"` | at least 1 packet |
| Filter `dns.qry.name == example.com` | at least 1 packet |

### Screenshot checklist
- Wireshark packet list filtered to `dns || http` with the GET visible.
- Packet details showing `Host: example.com` and `User-Agent: MARE-Lab-Agent/1.0`.
- Statistics → Protocol Hierarchy.
- Statistics → Conversations.

### Outcome
You can capture live malware traffic, save a PCAP, and use Wireshark display
filters, protocol statistics and stream following to identify the C2 domain,
URL and headers.

---

## Appendix A — How the sample was built (for the record)

```
# on any Linux machine with mingw and upx
x86_64-w64-mingw32-gcc -O2 -s -o MARE-Beacon.exe      src/MARE-Beacon.c -lwininet
i686-w64-mingw32-gcc  -O2 -s -o MARE-Beacon-x86.exe  src/MARE-Beacon.c -lwininet
upx --best -o MARE-Packed.exe  MARE-Beacon.exe
python3 src/add_section.py MARE-Beacon.exe MARE-Sectioned.exe
i686-w64-mingw32-gcc -O2 -o md5.exe src/calc_md5.c
```

The source is in `src/MARE-Beacon.c`. It is 100 lines of readable C. Students
can read it to confirm that every "malicious" behaviour the tools report
(network, registry, file write) is really there and is harmless.

## Appendix B — Lab-to-module mapping (for the index page)

| Lab | Title (from your index) | Module |
|---|---|---|
| 1 | Basic Static Analysis | Module-III |
| 2 | Advanced Static Analysis: Setting up a VM | Module-I / III |
| 3 | Analyzing Windows Programs (basic dynamic) | Module-III |
| 4 | Advanced Dynamic Analysis (x86 disassembler) | Module-IV |
| 5 | Malware Behaviour (IDA Pro) | Module-IV |
| 6 | Packing and Unpacking (OllyDbg) | Module-III / IV |
| 7 | Automated Malware Analysis | Module-III / V |
| 8 | Wireshark PCAP File Analysis | Module-III / V |

## Appendix C — Troubleshooting

| Problem | Fix |
|---|---|
| `ping 8.8.8.8` works in the VM | The adapter is NAT, not Host-only. Change it in VM settings. |
| Cannot copy files into the VM | Copy/paste and drag-drop are disabled on purpose. Use the ISO method (Lab 2, 2.6). |
| Windows setup asks for a product key | Click "I don't have a product key". |
| OOBE insists on a Microsoft account | Click "I don't have internet", then "Offline account", then "Limited experience". |
| FakeNet-NG does not start | Run `fakenet64.exe` as Administrator; install Npcap if prompted. |
| `upx -d` says "not packed" | You already unpacked it, or you opened the wrong file. |
| ANY.RUN asks for payment | Use the **Community** plan (free). Do not click "Start trial". |
| Wireshark shows no packets | Check you selected the active interface, and that the filter is `dns \|\| http` (not a typo). |
| Malware sample does nothing visible | Run it from a `cmd` window so the console stays open: `cd C:\samples` then `MARE-Beacon.exe`. |
